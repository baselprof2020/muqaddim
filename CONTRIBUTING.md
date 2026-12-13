# Contributing to muqaddim

Thanks for your interest! muqaddim helps small-business owners publish
marketing videos without appearing on camera. Contributions of all sizes
are welcome.

## Development setup

```bash
git clone https://github.com/baselprof2020/muqaddim
cd muqaddim
python -m venv .venv && source .venv/bin/activate
pip install -e .
pip install pytest
python -m pytest -q
```

Python ≥ 3.9. The test suite runs offline (the end-to-end smoke test is
silent and small; it skips itself if no ffmpeg is available).

## Good first contributions

- **New niches** — pharmacy, salon, real estate, bakery… Add Arabic +
  English templates in `src/muqaddim/script.py` (`_TEMPLATES` and
  `_DEFAULT_DETAILS`) plus a test case.
- **New themes** — gradient themes in `src/muqaddim/scenes.py`.
- **Dialects** — script templates in other Arabic dialects.
- **Avatar client** — a real HeyGen/D-ID client behind the documented
  stub in `src/muqaddim/avatar.py` (user's own API key only; the free
  core must keep working with no key).
- **Background music** — royalty-free tracks with ducking under voice.

## Guidelines

- Keep the free core free: no feature may require a paid API key.
- Arabic correctness matters: check shaping/RTL visually with a rendered
  scene (`--scenes-dir`) before submitting rendering changes.
- Add tests for new behaviour; keep `python -m pytest -q` green.
- Honest docs: if something is a stub or a limitation, say so plainly.

## Reporting issues

Open an issue with your command, the full error output, your OS and
Python version. For voiceover failures, mention whether `--engine gtts`
works — it helps separate network/proxy problems from real bugs.
