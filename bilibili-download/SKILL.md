---
name: bilibili-download
description: Use this skill whenever the user mentions Bilibili, B站, 哔哩哔哩, BBDown, Bilibili video links, collections, series, favorites, UP spaces, subtitles, video downloads, audio extraction, cover downloads, danmaku, or metadata from Bilibili. Prefer this skill even when the user mainly wants text for AI analysis, because downloading subtitles and converting them to txt is usually the fastest path.
---

# Bilibili Download

## Overview

This skill uses `BBDown` as the primary downloader for Bilibili content. It covers subtitles, videos, audio, covers, danmaku, and collection/list parsing, with a subtitle-first workflow when the downstream goal is AI reading, search, summarization, or corpus building.

## Default Strategy

- Prefer subtitles first when the user wants summarization, extraction, question answering, search, or any AI-facing text workflow.
- Prefer `.txt` as the final subtitle format for AI workflows. Download `.srt` with `BBDown`, then convert it to `.txt`.
- Use `scripts/bbdown_batch.py` for the common path. Use raw `BBDown` commands when the user explicitly wants fine-grained flags.
- Report missing subtitles cleanly. Do not keep retrying a video that simply has no subtitle track.

## Workflow

1. Confirm the task category: subtitle, video, audio, cover, danmaku, or info.
2. Normalize the URL before calling older `BBDown` releases.
   - If the link is already `www.bilibili.com/video/...` or `www.bilibili.com/medialist/play/...`, use it as-is.
   - If it is a new personal-space list link like `https://space.bilibili.com/<mid>/lists/<sid>?type=season|series`, convert it first:
     - `type=season` -> `https://www.bilibili.com/medialist/play/<mid>?business=space_collection&business_id=<sid>`
     - `type=series` -> `https://www.bilibili.com/medialist/play/<mid>?business=space_series&business_id=<sid>`
3. Choose the right `BBDown` mode.
   - Subtitles: `--sub-only`
   - AI-friendly subtitle capture: `--skip-ai false`
   - Audio only: `--audio-only`
   - Cover only: `--cover-only`
   - Danmaku only: `--danmaku-only`
   - Info only: `--only-show-info --show-all`
4. Add cookie only when needed.
   - Public videos often work without login.
   - Logged-in cookie helps with restricted subtitles, member-only content, or more stable access.
5. If the final consumer is another model or a retrieval pipeline, convert `.srt` to `.txt`.
6. If a collection resolves but some items still have no subtitles, list them explicitly as misses.

## Quick Start

### Preferred wrapper

Use [scripts/bbdown_batch.py](scripts/bbdown_batch.py) for common tasks:

```bash
python scripts/bbdown_batch.py "<url>" --mode subtitle --work-dir "<output-dir>" --to-txt
```

The wrapper:

- normalizes new `space/.../lists/...` links
- uses `BBDown` as the download engine
- includes AI subtitles by default for subtitle tasks
- can convert `.srt` files to `.txt`

### Direct BBDown commands

Use raw `BBDown` when the user wants precise flags or advanced control:

```bash
BBDown "<url>" --sub-only --skip-ai false --work-dir "<output-dir>"
BBDown "<url>" --audio-only --work-dir "<output-dir>"
BBDown "<url>" --cover-only --work-dir "<output-dir>"
BBDown "<url>" --only-show-info --show-all
```

## Task Map

- Download subtitles for AI: `python scripts/bbdown_batch.py "<url>" --mode subtitle --work-dir "<dir>" --to-txt`
- Download subtitles and keep `.srt`: `python scripts/bbdown_batch.py "<url>" --mode subtitle --work-dir "<dir>"`
- Download merged media: `python scripts/bbdown_batch.py "<url>" --mode video --work-dir "<dir>"`
- Download audio only: `python scripts/bbdown_batch.py "<url>" --mode audio --work-dir "<dir>"`
- Download cover only: `python scripts/bbdown_batch.py "<url>" --mode cover --work-dir "<dir>"`
- Inspect a collection/list: `python scripts/bbdown_batch.py "<url>" --mode info`

## BBDown Expectations

- `BBDown` must already be installed or the binary path must be known.
- If `ffmpeg` is missing, pure subtitle, audio, cover, and info tasks are usually fine; media merging may fail.
- Older `BBDown` releases may not directly accept the newest `space/.../lists/...` links. Normalize first.
- If the user asks for the latest `BBDown` behavior, latest release, or current compatibility, verify it online instead of relying on cached notes.

## Cookie Guidance

- Use the user's cookie only when the task actually needs it.
- Accept cookie via command flag or environment variable, but do not persist sensitive cookie values into repo files.
- If the user provides a cookie for one run, keep it scoped to that run.

## Resources

- Read [references/bbdown-reference.md](references/bbdown-reference.md) when you need concrete command examples, URL normalization notes, or troubleshooting guidance.
- Use [scripts/bbdown_batch.py](scripts/bbdown_batch.py) for common downloads.
- Use [scripts/srt_to_txt.py](scripts/srt_to_txt.py) to convert subtitle files for AI consumption.
