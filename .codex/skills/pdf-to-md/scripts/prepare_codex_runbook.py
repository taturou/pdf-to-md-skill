#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Generate a Codex runbook from jobs.jsonl."
    )
    p.add_argument("jobs_jsonl", help="Path to jobs.jsonl")
    return p


def load_prompt(jobs_dir: Path, prompt_name: str) -> str:
    prompt_path = jobs_dir / prompt_name
    if not prompt_path.exists():
        raise FileNotFoundError(f"prompt not found: {prompt_path}")
    return prompt_path.read_text(encoding="utf-8")


def resolve_images(images_dir: Path, images: list) -> list:
    resolved = []
    for img in images:
        img_path = Path(img)
        if img_path.is_absolute():
            resolved.append(img_path)
        else:
            resolved.append(images_dir / img_path)
    return resolved


def main() -> int:
    args = build_parser().parse_args()
    jobs_path = Path(args.jobs_jsonl)
    if not jobs_path.exists():
        print(f"[ERROR] jobs.jsonl not found: {jobs_path}", file=sys.stderr)
        return 2

    jobs_dir = jobs_path.parent
    out_path = jobs_dir / "codex_runbook.md"

    lines = jobs_path.read_text(encoding="utf-8").splitlines()
    if not lines:
        print("[ERROR] jobs.jsonl is empty.", file=sys.stderr)
        return 2

    sections = []
    for idx, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            job = json.loads(line)
        except json.JSONDecodeError as exc:
            print(f"[ERROR] invalid json at line {idx}: {exc}", file=sys.stderr)
            return 2

        chunk_id = job.get("chunk_id")
        prompt_name = job.get("prompt")
        images = job.get("images")
        images_dir = job.get("images_dir")

        if not chunk_id or not prompt_name or not images or not images_dir:
            print(f"[ERROR] missing required fields at line {idx}", file=sys.stderr)
            return 2

        prompt_text = load_prompt(jobs_dir, prompt_name)
        images_dir_path = Path(images_dir)
        resolved_images = resolve_images(images_dir_path, images)

        image_list = "\n".join(f"- {p.resolve()}" for p in resolved_images)
        out_md = jobs_dir / f"{chunk_id}.md"

        sections.append(
            f"# {chunk_id}\n\n"
            f"## Prompt\n\n"
            f"```\n{prompt_text}\n```\n\n"
            f"## Images (in order)\n\n{image_list}\n\n"
            f"## Output\n\n- {out_md.resolve()}\n"
        )

    out_path.write_text("\n\n".join(sections), encoding="utf-8")
    print(f"[OK] Wrote Codex runbook: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
