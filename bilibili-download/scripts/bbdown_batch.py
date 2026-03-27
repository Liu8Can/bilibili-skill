#!/usr/bin/env python3
"""Normalize common Bilibili URLs and call BBDown for the most common tasks."""

from __future__ import annotations

import argparse
import os
import re
import shlex
import shutil
import subprocess
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from srt_to_txt import find_srt_files, convert_file

SPACE_LIST_RE = re.compile(r"^/(\d+)/lists/(\d+)/?$")


def normalize_bilibili_url(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    if host == "space.bilibili.com":
        match = SPACE_LIST_RE.match(parsed.path)
        if match:
            mid, sid = match.groups()
            list_type = parse_qs(parsed.query).get("type", ["season"])[0].lower()
            business = "space_series" if list_type == "series" else "space_collection"
            return (
                f"https://www.bilibili.com/medialist/play/{mid}"
                f"?business={business}&business_id={sid}"
            )
    return url


def resolve_bbdown(explicit_path: str | None) -> str:
    candidates = []
    if explicit_path:
        candidates.append(explicit_path)
    env_candidate = os.environ.get("BBDOWN_BIN")
    if env_candidate:
        candidates.append(env_candidate)
    candidates.extend(["BBDown", "BBDown.exe"])

    for candidate in candidates:
        if not candidate:
            continue
        path = Path(candidate)
        if path.exists():
            return str(path)
        resolved = shutil.which(candidate)
        if resolved:
            return resolved

    raise FileNotFoundError(
        "BBDown was not found. Install it first, add it to PATH, set BBDOWN_BIN, "
        "or pass --bbdown."
    )


def parse_extra_args(extra_args: str | None) -> list[str]:
    if not extra_args:
        return []
    return shlex.split(extra_args, posix=os.name != "nt")


def build_bbdown_command(args: argparse.Namespace, url: str, bbdown_bin: str) -> list[str]:
    command = [bbdown_bin, url]

    if args.mode == "subtitle":
        command.extend(["--sub-only"])
        if args.include_ai:
            command.extend(["--skip-ai", "false"])
    elif args.mode == "video":
        command.extend(["--skip-subtitle", "--skip-cover"])
    elif args.mode == "audio":
        command.extend(["--audio-only", "--skip-subtitle", "--skip-cover"])
    elif args.mode == "cover":
        command.extend(["--cover-only"])
    elif args.mode == "danmaku":
        command.extend(["--danmaku-only"])
    elif args.mode == "info":
        command.extend(["--only-show-info", "--show-all"])

    if args.work_dir:
        command.extend(["--work-dir", str(args.work_dir)])
    if args.select_page:
        command.extend(["--select-page", args.select_page])
    if args.cookie:
        command.extend(["--cookie", args.cookie])
    if args.delay_per_page is not None:
        command.extend(["--delay-per-page", str(args.delay_per_page)])

    command.extend(parse_extra_args(args.extra_args))
    return command


def convert_downloaded_srt_to_txt(root: Path) -> int:
    files = find_srt_files([root])
    converted = 0
    for file_path in files:
        convert_file(file_path, overwrite=True)
        converted += 1
    return converted


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run BBDown against a Bilibili link with common defaults."
    )
    parser.add_argument("url", help="Bilibili video, collection, series, or space link.")
    parser.add_argument(
        "--mode",
        choices=["subtitle", "video", "audio", "cover", "danmaku", "info"],
        default="subtitle",
        help="Download mode. 'subtitle' is the default because it is most AI-friendly.",
    )
    parser.add_argument(
        "--bbdown",
        help="Explicit path to BBDown or BBDown.exe. Falls back to BBDOWN_BIN or PATH.",
    )
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=Path.cwd() / "bbdown-output",
        help="Directory where BBDown will place outputs.",
    )
    parser.add_argument(
        "--select-page",
        help="Optional BBDown page selector, such as 1, 1-3, ALL, LAST, or LATEST.",
    )
    parser.add_argument(
        "--cookie",
        default=os.environ.get("BILIBILI_COOKIE"),
        help="Optional Bilibili cookie string. Defaults to BILIBILI_COOKIE if set.",
    )
    parser.add_argument(
        "--delay-per-page",
        type=int,
        help="Optional delay between collection items, in seconds.",
    )
    parser.add_argument(
        "--extra-args",
        help="Raw extra BBDown args as a single string, for advanced control.",
    )
    parser.add_argument(
        "--to-txt",
        action="store_true",
        help="After subtitle downloads, convert every .srt in work-dir into .txt.",
    )
    parser.add_argument(
        "--no-ai",
        dest="include_ai",
        action="store_false",
        help="Exclude AI subtitles and let BBDown keep its default filtering behavior.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the normalized URL and final BBDown command without running it.",
    )
    parser.set_defaults(include_ai=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    normalized_url = normalize_bilibili_url(args.url)
    try:
        bbdown_bin = resolve_bbdown(args.bbdown)
    except FileNotFoundError:
        if args.dry_run:
            bbdown_bin = args.bbdown or os.environ.get("BBDOWN_BIN") or "BBDown"
        else:
            raise
    args.work_dir.mkdir(parents=True, exist_ok=True)

    command = build_bbdown_command(args, normalized_url, bbdown_bin)

    if normalized_url != args.url:
        print(f"Normalized URL:\n  {args.url}\n  -> {normalized_url}")
    else:
        print(f"URL: {normalized_url}")

    print("BBDown command:")
    print("  " + subprocess.list2cmdline(command))

    if args.dry_run:
        return 0

    result = subprocess.run(command, check=False)
    if result.returncode != 0:
        return result.returncode

    if args.mode == "subtitle" and args.to_txt:
        converted = convert_downloaded_srt_to_txt(args.work_dir)
        print(f"Converted {converted} subtitle file(s) to .txt.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
