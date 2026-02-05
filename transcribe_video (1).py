#!/usr/bin/env python3
"""
transcribe_video.py — Download any video and transcribe its audio to text.

Output formats:
  - Markdown (default)
  - PDF (--pdf)
  - Both (--pdf flag alongside default Markdown)

Usage examples:
    python transcribe_video.py https://www.youtube.com/watch?v=XXXX
    python transcribe_video.py https://vimeo.com/123456 --pdf
    python transcribe_video.py https://example.com/video.mp4 -o my_notes --model medium
    python transcribe_video.py URL --lang en --model large-v3 --pdf
"""

import argparse
import os
import sys

from downloader import download_video, extract_audio
from transcriber import transcribe
from formatter import to_markdown, to_pdf


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Download a video from any URL, transcribe its audio, "
                    "and save the result as Markdown and/or PDF.",
    )
    p.add_argument(
        "url",
        help="URL of the video or webpage containing a video.",
    )
    p.add_argument(
        "-o", "--output",
        default="transcription",
        help="Base name for output files (without extension). "
             "Default: 'transcription'.",
    )
    p.add_argument(
        "--pdf",
        action="store_true",
        default=False,
        help="Also generate a PDF version of the transcription.",
    )
    p.add_argument(
        "--pdf-only",
        action="store_true",
        default=False,
        help="Generate ONLY a PDF (skip Markdown).",
    )
    p.add_argument(
        "-m", "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large", "large-v2", "large-v3"],
        help="Whisper model size. Larger = more accurate but slower. "
             "Default: 'base'.",
    )
    p.add_argument(
        "--lang",
        default=None,
        help="Force a language (ISO-639-1 code, e.g. 'en'). "
             "Default: auto-detect.",
    )
    p.add_argument(
        "-d", "--download-dir",
        default=None,
        help="Directory to store the downloaded video. Default: temp dir.",
    )
    p.add_argument(
        "--keep-video",
        action="store_true",
        default=False,
        help="Keep the downloaded video & audio files after transcription.",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)

    # ── 1. Download ─────────────────────────────────────────────────
    print("\n═══ Step 1/3: Downloading video ═══\n")
    video_path = download_video(args.url, output_dir=args.download_dir)

    # ── 2. Extract audio ────────────────────────────────────────────
    print("\n═══ Step 2/3: Extracting & transcribing audio ═══\n")
    audio_path = extract_audio(video_path)
    result = transcribe(audio_path, model_name=args.model, language=args.lang)

    # ── 3. Format & save ────────────────────────────────────────────
    print("\n═══ Step 3/3: Saving transcription ═══\n")

    md_path = None
    pdf_path = None

    if not args.pdf_only:
        md_path = to_markdown(result, args.url, out_path=f"{args.output}.md")

    if args.pdf or args.pdf_only:
        pdf_path = to_pdf(result, args.url, out_path=f"{args.output}.pdf")

    # ── Cleanup ─────────────────────────────────────────────────────
    if not args.keep_video:
        for path in (video_path, audio_path):
            if path and os.path.exists(path):
                os.remove(path)
                print(f"[cleanup] Removed {path}")

    # ── Summary ─────────────────────────────────────────────────────
    print("\n═══ Done! ═══\n")
    if md_path:
        print(f"  Markdown : {md_path}")
    if pdf_path:
        print(f"  PDF      : {pdf_path}")
    print()


if __name__ == "__main__":
    main()
