#!/usr/bin/env python3
import argparse
import json
import os
import sys
import re
import textwrap
from pathlib import Path
from typing import List

try:
    from utils import codex_home_missing_message
except Exception as exc:
    print(f"[ERROR] failed to import utils: {exc}", file=sys.stderr)
    print("Run this script from the skill directory: .codex/skills/pdf-to-md", file=sys.stderr)
    raise SystemExit(2)

if not os.environ.get("CODEX_HOME"):
    print(codex_home_missing_message(), file=sys.stderr)
    raise SystemExit(2)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Prepare chunked AI jobs from page images and prompt templates.")
    p.add_argument("images_dir", help="Directory containing page_###.jpeg images")
    p.add_argument("out_dir", help="Output directory for job files")
    p.add_argument("--chunk-size", type=int, default=15,
                   help="Pages per chunk (default: 15). Use 5-10 for dense pages, up to 20 for light pages.")
    p.add_argument("--schema", default=None,
                   help="Path to ai_markdown_schema.md")
    p.add_argument("--prompt-template", default=None,
                   help="Path to ai_prompt_template.md")
    return p


def load_text(path: Path) -> str:
    if not path.exists():
        print(f"[ERROR] file not found: {path}")
        raise SystemExit(2)
    return path.read_text(encoding="utf-8")


def chunk_list(items: List[Path], size: int) -> List[List[Path]]:
    return [items[i:i + size] for i in range(0, len(items), size)]


def page_number(path: Path) -> int:
    match = re.search(r"page_(\d+)\.", path.name)
    if not match:
        return -1
    return int(match.group(1))


def main() -> int:
    args = build_parser().parse_args()

    images_dir = Path(args.images_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    images = sorted(images_dir.glob("page_*.jpeg"), key=page_number)
    if not images:
        print("[ERROR] No page_*.jpeg files found.")
        return 2
    if page_number(images[-1]) >= 10000:
        print("[ERROR] page number exceeds limit (>=10000).")
        print("Split the PDF or adjust the naming scheme.")
        return 2

    schema = load_text(Path(args.schema)) if args.schema else ""
    template = load_text(Path(args.prompt_template)) if args.prompt_template else ""
    if not template:
        template = textwrap.dedent("""
        # 指示
        あなたはPDFページ画像からAI向けMarkdownを作成する。
        - 出力はMarkdownのみ
        - 画像順でページを処理
        - 不明な内容は[UNREADABLE: reason]で明示
        """).strip()

    chunks = chunk_list(images, args.chunk_size)
    manifest = []

    for idx, chunk in enumerate(chunks, start=1):
        chunk_id = f"chunk_{idx:03d}"
        prompt_path = out_dir / f"{chunk_id}.prompt.md"
        images_list = "\n".join(f"- {p.name}" for p in chunk)
        prompt = template
        prompt = prompt.replace("{{SCHEMA}}", schema.strip())
        prompt = prompt.replace("{{IMAGES}}", images_list)
        prompt_path.write_text(prompt, encoding="utf-8")

        manifest.append({
            "chunk_id": chunk_id,
            "images": [p.name for p in chunk],
            "images_dir": str(images_dir.resolve()),
            "prompt": str(prompt_path.name),
        })

    (out_dir / "jobs.jsonl").write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in manifest),
        encoding="utf-8",
    )

    print(f"[OK] Wrote {len(chunks)} prompts and jobs.jsonl to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
