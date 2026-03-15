"""CLI entry point for mideos."""

import argparse
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Mideos: Programmable AI Video Generation (9:16 short-form)",
    )
    parser.add_argument(
        "script",
        nargs="?",
        default=None,
        help="Path to script file, or use - for stdin",
    )
    parser.add_argument(
        "-t", "--title",
        default=None,
        help="Video title / topic",
    )
    parser.add_argument(
        "-d", "--description",
        default=None,
        help="Brief description",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=None,
        help="Target duration in seconds (hint)",
    )
    parser.add_argument(
        "-o", "--output-dir",
        type=Path,
        default=None,
        help="Output directory for video and intermediates",
    )
    parser.add_argument(
        "--style",
        default=None,
        help="Style hint for visuals (e.g. minimal, educational)",
    )
    args = parser.parse_args()

    if args.script is None:
        parser.print_help()
        return 0

    if args.script == "-":
        script_text = sys.stdin.read()
    else:
        path = Path(args.script)
        if not path.exists():
            print(f"Error: file not found: {path}", file=sys.stderr)
            return 1
        script_text = path.read_text(encoding="utf-8")

    if not script_text.strip():
        print("Error: empty script", file=sys.stderr)
        return 1

    try:
        from mideos.core.video_generator import VideoGenerator
        gen = VideoGenerator(
            aspect_ratio="9:16",
            resolution=(1080, 1920),
            output_dir=args.output_dir,
        )
        out_path = gen.create(
            script=script_text,
            title=args.title,
            description=args.description,
            duration=args.duration,
            style_hint=args.style,
        )
        print("Video saved to:", out_path)
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
