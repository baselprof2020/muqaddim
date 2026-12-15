# muqaddim (مقدّم) — marketing videos for small businesses, no camera needed

[![PyPI version](https://img.shields.io/pypi/v/muqaddim.svg)](https://pypi.org/project/muqaddim/)
[![PyPI downloads](https://img.shields.io/pypi/dm/muqaddim.svg)](https://pypi.org/project/muqaddim/)
[![tests](https://github.com/baselprof2020/muqaddim/actions/workflows/tests.yml/badge.svg)](https://github.com/baselprof2020/muqaddim/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[العربية](README.ar.md)

Many small-business owners want to publish marketing videos, but they
don't want to appear on camera — and they can't pay for a filming crew.
**muqaddim** ("presenter") turns a written offer into a ready-to-post
vertical video: it writes a short marketing script from niche templates,
adds an Arabic voiceover, renders designed animated scenes, and burns in
captions. Free, open source, no API key.

![Demo poster — El-Beheiry Market fish fillet offer](samples/demo-poster.png)

▶️ Demo video: [`samples/demo-elbeheiry-market.mp4`](samples/demo-elbeheiry-market.mp4)
(37s, 1080×1920) — generated with the exact command below for a real
grocery market in Esna, Egypt.

## Quickstart

```bash
pip install muqaddim
```

```bash
muqaddim "صدور سمك فيليه بلدي وصلت" \
  --business "البحيرى ماركت" \
  --niche market \
  --address "بداية شارع السعودية، إسنا" \
  -o video.mp4
```

You get a vertical 1080×1920 MP4 (~30 seconds, H.264/AAC) with four
scenes — hook → offer → details → call to action — ready for Facebook
Reels, TikTok, or WhatsApp.

If muqaddim saves you time, consider giving it a ⭐ on GitHub.

As a library:

```python
from muqaddim import make_video

make_video(
    "صدور سمك فيليه بلدي وصلت",
    "البحيرى ماركت",
    "video.mp4",
    niche="market",
    address="بداية شارع السعودية، إسنا",
)
```

## Features

- **Script templates per niche** — `market` (متجر), `restaurant` (مطعم),
  `trainer` (مدرب), `generic`; Arabic first, English included
  (`--language en`). Or bring your own script (`--script` /
  `--script-file`, one scene per line, `headline :: narration` supported).
- **Arabic voiceover, free** — Egyptian Arabic neural voices
  (`ar-EG-SalmaNeural`, `ar-EG-ShakirNeural`) via
  [edge-tts](https://github.com/rany2/edge-tts), no API key. If that
  service is unreachable on your network, muqaddim falls back to gTTS and
  says so — it never silently ships a mute video (`--no-voice` is an
  explicit opt-in).
- **Designed animated scenes** — correct Arabic shaping/RTL (HarfBuzz via
  libraqm, reshaper+bidi fallback), bundled Cairo font, four gradient
  themes (`midnight`, `teal`, `sunset`, `sand`), business branding, big
  headlines, burned-in captions, slow zoom + fades.
- **No ffmpeg setup** — uses your system ffmpeg if present, otherwise the
  binary bundled by `imageio-ffmpeg`.

## CLI reference

```
muqaddim OFFER --business NAME [options]

  -o, --output PATH     output MP4 (default: video.mp4)
  --niche NICHE         market | restaurant | trainer | generic
                        (aliases: shop, coach, cafe, ...)
  --language ar|en      script/voice language (default: ar)
  --theme THEME         midnight | teal | sunset | sand (default: teal)
  --address TEXT        address for the final scene
  --phone TEXT          phone number for the final scene
  --details TEXT        custom "details" scene line
  --script TEXT         custom script (scenes separated by lines or |)
  --script-file PATH    read the custom script from a UTF-8 file
  --voice NAME          salma | shakir | amina | hamed | emma | andrew,
                        or any edge-tts voice id
  --engine auto|edge|gtts
  --no-voice            silent video, captions only
  --scenes-dir DIR      also save scene PNG frames (poster/thumbnails)
```

## How it works

1. **Script** — niche templates turn your offer into 4 short scenes
   (hook, offer, details, call to action with your name/address/phone).
2. **Voice** — each scene's line is synthesized to MP3; scene durations
   sync to the actual voiceover.
3. **Scenes** — each scene is rendered as a 1080×1920 designed frame with
   Pillow (branding, headline, caption box, progress dots).
4. **Assembly** — ffmpeg adds a slow zoom and fades per scene, then
   concatenates everything into one MP4 with faststart for instant
   playback on social platforms.

Sample scene frames: [hook](samples/scenes/scene-00.png) ·
[offer](samples/scenes/scene-01.png) ·
[details](samples/scenes/scene-02.png) ·
[call to action](samples/scenes/scene-03.png)

## Honest limitations

- The **free core is designed animated scenes + neural voiceover** — not
  a photorealistic talking person. Realistic AI avatars (HeyGen, D-ID,
  …) are paid services that need your own API key; muqaddim ships a
  documented configuration stub (`muqaddim.avatar`) for that integration,
  clearly marked as not-yet-implemented rather than faked.
- Voiceover needs internet access (edge-tts / gTTS are online services).
  Offline, use `--no-voice`.
- Templates are a starting point: for a distinctive voice, pass your own
  `--script`.

## Roadmap

- Background music tracks (royalty-free) with ducking under the voice.
- Product-photo scenes (your photo + designed overlay).
- A real HeyGen/D-ID avatar client behind the existing config stub.
- More niches (pharmacy, salon, real estate, …) and dialects.
- Word-by-word caption highlighting using TTS word boundaries.

## Development

```bash
pip install -e .
pip install pytest
python -m pytest -q
```

Python ≥ 3.9. MIT licensed. The bundled Cairo font is under the SIL Open
Font License 1.1 (`src/muqaddim/assets/Cairo-OFL.txt`).

Sister projects by the same author:
[egyptian-national-id](https://github.com/baselprof2020/egyptian-national-id)
(validate/parse Egyptian national ID numbers) and
[bitaqa](https://github.com/baselprof2020/bitaqa)
(Arabic text → designed image cards).
