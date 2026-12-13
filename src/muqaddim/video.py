"""Video assembly for muqaddim — scenes + voiceover -> vertical MP4.

Each scene is rendered as a designed frame (see :mod:`muqaddim.scenes`),
given a slow zoom + fades with ffmpeg, synced to its voiceover segment,
and the segments are concatenated into one H.264/AAC MP4 with the
narration burned in as captions.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile

from .scenes import DEFAULT_SIZE, render_scene
from .script import build_script, script_from_text
from .voice import default_voice, synthesize

__all__ = ["make_video", "find_ffmpeg", "VideoError"]


class VideoError(RuntimeError):
    """Raised when ffmpeg is unavailable or assembly fails."""


def find_ffmpeg() -> str:
    """Locate an ffmpeg binary (system PATH, else imageio-ffmpeg's)."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:
        raise VideoError(
            "ffmpeg not found. Install ffmpeg, or `pip install "
            "imageio-ffmpeg` which bundles a binary."
        ) from exc


def _probe_duration(ffmpeg: str, path: str) -> float:
    proc = subprocess.run(
        [ffmpeg, "-i", path], capture_output=True, text=True)
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)",
                      proc.stderr)
    if not match:
        raise VideoError(f"could not probe audio duration of {path}")
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def _run(cmd) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        tail = "\n".join(proc.stderr.strip().splitlines()[-8:])
        raise VideoError(f"ffmpeg failed:\n{tail}")


def _estimate_duration(text: str) -> float:
    """Rough spoken duration for silent (--no-voice) scenes."""
    words = max(len(text.split()), 1)
    return max(2.5, words * 0.45)


def make_video(offer: str = None, business: str = None, output="video.mp4",
               *, niche: str = "generic", language: str = "ar",
               theme: str = "teal", address: str = None,
               phone: str = None, details: str = None,
               script=None, voice: str = None, engine: str = "auto",
               no_voice: bool = False, size=DEFAULT_SIZE, fps: int = 30,
               scenes_dir: str = None) -> str:
    """Create a ready-to-post marketing video and return its path.

    Args:
        offer: The offer being advertised (ignored when ``script`` given).
        business: Business name (branding + spoken in the script).
        output: Output MP4 path.
        niche: ``market`` / ``restaurant`` / ``trainer`` / ``generic``.
        language: ``ar`` (default) or ``en``.
        theme: ``midnight`` / ``teal`` / ``sunset`` / ``sand``.
        address: Optional address for the final scene.
        phone: Optional phone number for the final scene.
        details: Optional custom "details" scene line.
        script: Custom script — a list of :class:`muqaddim.Scene`, or text
            with one scene per line (``headline :: narration`` supported).
        voice: Voice name (see :data:`muqaddim.VOICES`) or an edge-tts
            voice id. Defaults to an Egyptian Arabic voice for ``ar``.
        engine: ``auto`` (edge-tts, gTTS fallback), ``edge`` or ``gtts``.
        no_voice: Produce a silent video (explicit opt-in only).
        size: Video size, default vertical 1080x1920.
        fps: Frames per second.
        scenes_dir: If given, scene PNGs are also saved there (poster /
            thumbnails); otherwise they live in a temp directory.

    Raises:
        ValueError: on invalid offer/business/niche/language/theme.
        VoiceError: if voiceover synthesis fails and ``no_voice`` is False.
        VideoError: if ffmpeg is missing or assembly fails.
    """
    if not business or not business.strip():
        raise ValueError("business must not be empty")
    if script is None:
        scenes = build_script(offer, business, niche=niche,
                              language=language, address=address,
                              phone=phone, details=details)
    elif isinstance(script, str):
        scenes = script_from_text(script)
    else:
        scenes = list(script)
    if not scenes:
        raise ValueError("script has no scenes")

    ffmpeg = find_ffmpeg()
    voice = voice or default_voice(language)
    width, height = size

    footer_parts = [p for p in (address, phone) if p]
    footer = " • ".join(footer_parts) if footer_parts else None

    with tempfile.TemporaryDirectory(prefix="muqaddim-") as tmp:
        segments = []
        for i, scene in enumerate(scenes):
            frame = render_scene(
                scene, business, theme=theme, size=size,
                footer=footer if i == len(scenes) - 1 else None,
                index=i, total=len(scenes))
            frame_path = os.path.join(tmp, f"scene-{i:02d}.png")
            frame.save(frame_path, format="PNG")
            if scenes_dir:
                os.makedirs(scenes_dir, exist_ok=True)
                frame.save(os.path.join(scenes_dir, f"scene-{i:02d}.png"),
                           format="PNG")

            if no_voice:
                audio_path = None
                duration = _estimate_duration(scene.narration)
            else:
                audio_path = os.path.join(tmp, f"scene-{i:02d}.mp3")
                duration = synthesize(scene.narration, audio_path,
                                      voice=voice, engine=engine)
                if duration is None:
                    duration = _probe_duration(ffmpeg, audio_path)
            duration = round(duration + 0.45, 3)  # breathing room
            frames = max(int(round(duration * fps)), 1)

            zoom = (f"scale={width * 2}:{height * 2},"
                    f"zoompan=z='min(1+0.06*on/{frames},1.06)'"
                    f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                    f":d={frames}:s={width}x{height}:fps={fps},"
                    f"fade=t=in:st=0:d=0.3,"
                    f"fade=t=out:st={max(duration - 0.3, 0):.3f}:d=0.3,"
                    f"format=yuv420p")
            segment = os.path.join(tmp, f"segment-{i:02d}.mp4")
            if audio_path:
                cmd = [ffmpeg, "-y", "-i", frame_path, "-i", audio_path,
                       "-filter_complex",
                       f"[0:v]{zoom}[v];"
                       f"[1:a]apad,atrim=0:{duration:.3f},"
                       f"aresample=44100[a]",
                       "-map", "[v]", "-map", "[a]"]
            else:
                cmd = [ffmpeg, "-y", "-i", frame_path,
                       "-f", "lavfi", "-i",
                       "anullsrc=channel_layout=stereo:sample_rate=44100",
                       "-filter_complex", f"[0:v]{zoom}[v]",
                       "-map", "[v]", "-map", "1:a"]
            cmd += ["-t", f"{duration:.3f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
                    segment]
            _run(cmd)
            segments.append(segment)

        list_path = os.path.join(tmp, "concat.txt")
        with open(list_path, "w", encoding="utf-8") as fh:
            for segment in segments:
                fh.write(f"file '{segment}'\n")
        _run([ffmpeg, "-y", "-f", "concat", "-safe", "0",
              "-i", list_path, "-c", "copy",
              "-movflags", "+faststart", str(output)])
    return str(output)
