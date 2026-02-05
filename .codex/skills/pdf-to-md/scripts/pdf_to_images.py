#!/usr/bin/env python3
import argparse
import os
import sys
from pathlib import Path

try:
    from utils import (
        codex_home_missing_message,
        install_deps_hint,
        poppler_missing_message,
        require_poppler,
    )
except Exception as exc:
    print(f"[ERROR] failed to import utils: {exc}", file=sys.stderr)
    print("Run this script from the skill directory: .codex/skills/pdf-to-md", file=sys.stderr)
    raise SystemExit(2)

if not os.environ.get("CODEX_HOME"):
    print(codex_home_missing_message(), file=sys.stderr)
    raise SystemExit(2)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Convert PDF pages to image files for AI vision input.")
    p.add_argument("input_pdf", help="Path to input PDF")
    p.add_argument("out_dir", help="Output directory for images")
    p.add_argument("--dpi", type=int, default=180, help="Render DPI (default: 180)")
    p.add_argument("--format", default="jpeg", choices=["jpeg"],
                   help="Image format (default: jpeg)")
    p.add_argument("--first-page", type=int, default=None,
                   help="First page number (1-based)")
    p.add_argument("--last-page", type=int, default=None,
                   help="Last page number (1-based, inclusive)")
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if not require_poppler():
        print(poppler_missing_message(), file=sys.stderr)
        return 2

    try:
        from pdf2image import convert_from_path
    except Exception:
        print("[ERROR] pdf2image is not installed. Install dependencies first.", file=sys.stderr)
        print(install_deps_hint(), file=sys.stderr)
        return 2

    input_pdf = Path(args.input_pdf)
    out_dir = Path(args.out_dir)
    if not input_pdf.exists():
        print(f"[ERROR] input PDF not found: {input_pdf}", file=sys.stderr)
        return 2

    out_dir.mkdir(parents=True, exist_ok=True)

    images = convert_from_path(
        str(input_pdf),
        dpi=args.dpi,
        first_page=args.first_page,
        last_page=args.last_page,
    )

    ext = args.format.lower()
    for i, image in enumerate(images, start=args.first_page or 1):
        name = f"page_{i:03d}.{ext}"
        image.save(out_dir / name, ext.upper())

    print(f"[OK] Wrote {len(images)} images to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
