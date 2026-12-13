# Changelog

All notable changes to this project are documented here.

## [0.1.0] - 2026-12-13

- Initial release.
- `make_video()` API + `muqaddim` CLI: a business offer becomes a
  ready-to-post vertical 1080×1920 MP4 (~30s, H.264/AAC) with a
  generated script, Arabic voiceover, designed animated scenes and
  burned-in captions.
- Script templates per niche (`market`, `restaurant`, `trainer`,
  `generic`), Arabic first with English included; custom scripts via
  `--script` / `--script-file` (`headline :: narration` per scene).
- Free voiceover: Egyptian Arabic neural voices via edge-tts
  (`ar-EG-SalmaNeural`, `ar-EG-ShakirNeural`), automatic announced
  fallback to gTTS when edge-tts is unreachable; `--no-voice` for an
  explicitly silent video.
- Scene rendering with Pillow: correct Arabic shaping/RTL (HarfBuzz via
  libraqm, reshaper+bidi fallback), bundled Cairo font (SIL OFL 1.1),
  four gradient themes, business branding, caption box, progress dots;
  slow zoom + fades via ffmpeg (system binary or imageio-ffmpeg's).
- Documented optional avatar-integration stub (`muqaddim.avatar`) for
  paid HeyGen/D-ID APIs — honest not-yet-implemented, core is fully free.
- Demo video for a real shop in `samples/` (El-Beheiry Market, Esna).
