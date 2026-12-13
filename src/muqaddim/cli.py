"""Command-line interface for muqaddim.

Example:
    muqaddim "صدور سمك فيليه بلدي وصلت" --business "البحيرى ماركت" \
        --niche market --address "بداية شارع السعودية، إسنا" -o video.mp4
"""

from __future__ import annotations

import argparse
import sys

from .scenes import THEMES
from .script import LANGUAGES, NICHES
from .video import VideoError, make_video
from .voice import ENGINES, VOICES, VoiceError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="muqaddim",
        description="Turn a small business's offer into a ready-to-post "
                    "vertical marketing video with Arabic voiceover — "
                    "no camera, no filming crew, no API key.",
    )
    parser.add_argument(
        "offer", nargs="?", default=None,
        help="the offer to advertise (not needed with --script)")
    parser.add_argument(
        "--business", required=True,
        help="business name, e.g. \"البحيرى ماركت\"")
    parser.add_argument(
        "-o", "--output", default="video.mp4",
        help="output MP4 path (default: video.mp4)")
    parser.add_argument(
        "--niche", default="generic",
        help=f"business niche: {', '.join(NICHES)} "
             "(aliases: shop, coach, cafe...) (default: generic)")
    parser.add_argument(
        "--language", default="ar", choices=list(LANGUAGES),
        help="script/voice language (default: ar)")
    parser.add_argument(
        "--theme", default="teal", choices=sorted(THEMES),
        help="colour theme (default: teal)")
    parser.add_argument("--address", default=None,
                        help="address shown/spoken in the final scene")
    parser.add_argument("--phone", default=None,
                        help="phone number shown/spoken in the final scene")
    parser.add_argument("--details", default=None,
                        help="custom 'details' scene line")
    parser.add_argument(
        "--script", default=None,
        help="custom script: one scene per line or separated by |, "
             "optionally 'headline :: narration'")
    parser.add_argument(
        "--script-file", default=None,
        help="read the custom script from a UTF-8 text file")
    parser.add_argument(
        "--voice", default=None,
        help=f"voice name ({', '.join(sorted(VOICES))}) or an edge-tts "
             "voice id (default: Egyptian Arabic 'salma')")
    parser.add_argument(
        "--engine", default="auto", choices=list(ENGINES),
        help="TTS engine: auto (edge-tts, gTTS fallback), edge, gtts")
    parser.add_argument(
        "--no-voice", action="store_true",
        help="make a silent video (captions only)")
    parser.add_argument(
        "--scenes-dir", default=None,
        help="also save the scene PNG frames to this directory")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    script = args.script
    if args.script_file:
        try:
            with open(args.script_file, encoding="utf-8") as fh:
                script = fh.read()
        except OSError as exc:
            print(f"muqaddim: error: {exc}", file=sys.stderr)
            return 1
    if script is None and not args.offer:
        parser.error("an offer is required unless --script is given")

    try:
        output = make_video(
            args.offer, args.business, args.output,
            niche=args.niche, language=args.language, theme=args.theme,
            address=args.address, phone=args.phone, details=args.details,
            script=script, voice=args.voice, engine=args.engine,
            no_voice=args.no_voice, scenes_dir=args.scenes_dir,
        )
    except (ValueError, VoiceError, VideoError, OSError) as exc:
        print(f"muqaddim: error: {exc}", file=sys.stderr)
        return 1
    print(f"Saved {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
