# bilibili-skill

This repository packages a single Codex skill built around [`BBDown`](https://github.com/nilaoda/BBDown):

- Skill directory: `bilibili-download/`
- Skill name: `$bilibili-download`
- Primary engine: `BBDown`

The skill covers the main download tasks people usually want from Bilibili:

- subtitles
- videos
- audio
- covers
- danmaku
- collection or list parsing

Its default recommendation, however, is **subtitle-first**. For AI workflows, downloading subtitles and converting them to `txt` is usually faster and more useful than downloading full video files.

## What the skill is for

Use `$bilibili-download` when the user mentions:

- Bilibili / B站 / 哔哩哔哩
- `BBDown`
- Bilibili video, collection, series, favorite, or space links
- downloading subtitles, video, audio, covers, danmaku, or metadata
- converting subtitles to `txt` for AI reading

## Repository layout

```text
bilibili-skill/
├─ README.md
├─ README.en.md
└─ bilibili-download/
   ├─ SKILL.md
   ├─ agents/
   │  └─ openai.yaml
   ├─ references/
   │  └─ bbdown-reference.md
   └─ scripts/
      ├─ bbdown_batch.py
      └─ srt_to_txt.py
```

## Key ideas captured in the skill

- `BBDown` is the primary tool.
- Subtitle download is the preferred path for AI-facing work.
- Convert `.srt` to `.txt` when the output is meant for another model.
- Older `BBDown` releases may need new `space.bilibili.com/.../lists/...` URLs converted into older `medialist/play/...` URLs first.
- To include AI-generated subtitles, pass `--skip-ai false`.
- Some videos simply do not expose subtitles; treat that as a real miss, not a retry loop.

## Requirements

You need one of the following:

- `BBDown` available in `PATH`
- or a local `BBDown.exe` path

Optional:

- `ffmpeg`

Pure subtitle, cover, and info tasks are often fine without `ffmpeg`, but merged media workflows may require it.

## Installation

Copy `bilibili-download/` into your Codex skills directory:

- `$CODEX_HOME/skills/`
- or `~/.codex/skills/`

The actual skill folder to install is:

```text
bilibili-download/
```

## Quick examples

### Invoke the skill from a prompt

```text
Use $bilibili-download to download subtitles from this Bilibili collection and convert them to txt.
```

```text
Use $bilibili-download to download the cover and audio from this Bilibili video.
```

### Use the included helper scripts directly

Download subtitles and convert them to `txt`:

```bash
python bilibili-download/scripts/bbdown_batch.py "<url>" --mode subtitle --work-dir "<output-dir>" --to-txt
```

Download video:

```bash
python bilibili-download/scripts/bbdown_batch.py "<url>" --mode video --work-dir "<output-dir>"
```

Download audio:

```bash
python bilibili-download/scripts/bbdown_batch.py "<url>" --mode audio --work-dir "<output-dir>"
```

Download cover:

```bash
python bilibili-download/scripts/bbdown_batch.py "<url>" --mode cover --work-dir "<output-dir>"
```

Inspect a collection or list:

```bash
python bilibili-download/scripts/bbdown_batch.py "<url>" --mode info
```

## URL normalization

The wrapper script automatically normalizes newer personal-space list URLs.

For example:

```text
https://space.bilibili.com/<mid>/lists/<sid>?type=season
```

becomes:

```text
https://www.bilibili.com/medialist/play/<mid>?business=space_collection&business_id=<sid>
```

and:

```text
https://space.bilibili.com/<mid>/lists/<sid>?type=series
```

becomes:

```text
https://www.bilibili.com/medialist/play/<mid>?business=space_series&business_id=<sid>
```

## Subtitle-to-text conversion

This repository also includes a standalone converter:

```bash
python bilibili-download/scripts/srt_to_txt.py "<file-or-dir>"
```

It removes:

- subtitle indices
- timestamp lines

and keeps:

- the subtitle body text

## Notes

This repository packages workflow knowledge around `BBDown`; it does not replace `BBDown` itself. If the user asks for the latest release, latest compatibility, or recent behavior changes, re-check the upstream GitHub project instead of relying only on the static notes in this repository.
