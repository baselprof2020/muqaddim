"""Voiceover synthesis for muqaddim — free, no API key required.

Primary engine: ``edge-tts`` (Microsoft Edge neural voices, including
Egyptian Arabic ``ar-EG-SalmaNeural`` / ``ar-EG-ShakirNeural``).
Fallback engine: ``gTTS`` (Google Translate TTS, plain HTTPS — useful on
networks where the edge-tts WebSocket connection is blocked).

With ``engine="auto"`` (the default) edge-tts is tried first and gTTS is
used if it fails; the fallback is announced on stderr, never silent.
"""

from __future__ import annotations

import asyncio
import os
import sys

__all__ = ["VOICES", "ENGINES", "VoiceError", "synthesize", "default_voice"]

ENGINES = ("auto", "edge", "gtts")

#: Friendly voice names -> edge-tts voice ids.
VOICES = {
    "salma": "ar-EG-SalmaNeural",     # Egyptian Arabic, female
    "shakir": "ar-EG-ShakirNeural",   # Egyptian Arabic, male
    "amina": "ar-SA-ZariyahNeural",   # Saudi Arabic, female
    "hamed": "ar-SA-HamedNeural",     # Saudi Arabic, male
    "emma": "en-US-EmmaMultilingualNeural",
    "andrew": "en-US-AndrewMultilingualNeural",
}

_DEFAULTS = {"ar": "salma", "en": "emma"}


class VoiceError(RuntimeError):
    """Raised when voiceover synthesis fails on every available engine."""


def default_voice(language: str) -> str:
    return _DEFAULTS.get(language, "salma")


def _resolve_voice(voice: str) -> str:
    return VOICES.get((voice or "").strip().lower(), voice)


async def _edge_synthesize(text: str, voice_id: str, out_path: str):
    import edge_tts

    # Respect a custom CA bundle (corporate/sandbox proxies) the same way
    # curl/requests honour SSL_CERT_FILE; edge-tts otherwise only trusts
    # certifi's bundle.
    ca_bundle = os.environ.get("SSL_CERT_FILE")
    if ca_bundle and os.path.exists(ca_bundle):
        try:
            from edge_tts import communicate as _communicate

            _communicate.SSL_CTX.load_verify_locations(cafile=ca_bundle)
        except Exception:
            pass

    proxy = (os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
             or os.environ.get("http_proxy") or os.environ.get("HTTP_PROXY"))
    communicate = edge_tts.Communicate(
        text, voice_id, proxy=proxy, boundary="WordBoundary")
    audio = bytearray()
    duration = None
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])
        elif chunk["type"] == "WordBoundary":
            # offset/duration are in 100-nanosecond units.
            duration = (chunk["offset"] + chunk["duration"]) / 10_000_000
    if not audio:
        raise VoiceError("edge-tts returned no audio")
    with open(out_path, "wb") as fh:
        fh.write(audio)
    return duration


def _gtts_synthesize(text: str, voice_id: str, out_path: str):
    from gtts import gTTS

    lang = "ar" if voice_id.lower().startswith("ar") else "en"
    gTTS(text, lang=lang).save(out_path)
    return None  # duration is probed from the file by the caller


_EDGE_FAILED = False  # remember within a run; don't retry per scene


def synthesize(text: str, out_path: str, *, voice: str = "salma",
               engine: str = "auto"):
    """Synthesize ``text`` to an MP3 at ``out_path``.

    Returns the audio duration in seconds when the engine reports it
    (edge-tts word boundaries), otherwise ``None``.

    Raises:
        VoiceError: if synthesis fails (with ``engine="auto"``, only when
            both engines fail). The error message explains what happened;
            muqaddim never silently produces a mute video.
    """
    if engine not in ENGINES:
        raise VoiceError(
            f"unknown TTS engine {engine!r}; choose from {list(ENGINES)}")
    voice_id = _resolve_voice(voice)

    global _EDGE_FAILED
    errors = []
    if engine in ("auto", "edge") and not _EDGE_FAILED:
        try:
            return asyncio.run(_edge_synthesize(text, voice_id, out_path))
        except Exception as exc:  # network, proxy, service errors...
            _EDGE_FAILED = True
            errors.append(f"edge-tts: {str(exc)[:160]}")
            if engine == "edge":
                raise VoiceError(
                    "voiceover failed (" + errors[-1] + "). Check your "
                    "internet connection, or retry with --engine gtts, "
                    "or pass --no-voice to make a silent video."
                ) from exc
            print("muqaddim: edge-tts unavailable on this network; "
                  "falling back to gTTS voice.", file=sys.stderr)
    try:
        return _gtts_synthesize(text, voice_id, out_path)
    except Exception as exc:
        errors.append(f"gTTS: {exc}")
        raise VoiceError(
            "voiceover failed (" + "; ".join(errors) + "). Check your "
            "internet connection, or pass --no-voice to make a silent video."
        ) from exc
