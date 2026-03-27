#!/usr/bin/env python3
"""Convert one or more SRT files into plain text files for AI-friendly workflows."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

TIMESTAMP_RE = re.compile(
    r"^\d{2}:\d{2}:\d{2},\d{3}\s+-->\s+\d{2}:\d{2}:\d{2},\d{3}$"
)


def convert_srt_text(raw_text: str) -> str:
    parts: list[str] = []
    for line in raw_text.splitlines():
        stripped = line.strip()
        if not stripped:
            if parts and parts[-1] != "":
                parts.append("")
            continue
        if stripped.isdigit():
            continue
        if TIMESTAMP_RE.match(stripped):
            continue
        parts.append(stripped)

    while parts and parts[-1] == "":
        parts.pop()

    return "\n".join(parts) + ("\n" if parts else "")


def convert_file(path: Path, overwrite: bool = True) -> Path:
    output_path = path.with_suffix(".txt")
    if output_path.exists() and not overwrite:
        raise FileExistsError(f"Refusing to overwrite existing file: {output_path}")

    text = path.read_text(encoding="utf-8-sig")
    output_path.write_text(convert_srt_text(text), encoding="utf-8")
    return output_path


def find_srt_files(paths: list[Path]) -> list[Path]:
    found: list[Path] = []
    for path in paths:
        if path.is_file() and path.suffix.lower() == ".srt":
            found.append(path)
        elif path.is_dir():
            found.extend(sorted(path.rglob("*.srt")))
    return found


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert SRT subtitle files into plain text files."
    )
    parser.add_argument(
        "paths",
        nargs="+",
        type=Path,
        help="One or more .srt files or directories to scan recursively.",
    )
    parser.add_argument(
        "--no-overwrite",
        action="store_true",
        help="Do not overwrite existing .txt files.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    files = find_srt_files(args.paths)
    if not files:
        print("No .srt files found.")
        return 1

    converted = 0
    for file_path in files:
        output_path = convert_file(file_path, overwrite=not args.no_overwrite)
        converted += 1
        print(f"Converted: {file_path} -> {output_path}")

    print(f"Converted {converted} file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
