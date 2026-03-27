# BBDown Reference

## Tested experience

The notes below reflect a local Windows test performed on **2026-03-27**:

- `BBDown 1.6.3` did **not** directly parse the new `https://space.bilibili.com/<mid>/lists/<sid>?type=...` URL in that test.
- Converting the link to the older `https://www.bilibili.com/medialist/play/...` format worked.
- For subtitle extraction, `--skip-ai false` was necessary to include AI-generated subtitles.
- In one public collection test, some items downloaded subtitles successfully while a few items had no subtitle track at all. Treat that as a legitimate miss rather than a retry problem.

If the user asks for the latest compatibility status, latest release, or recent behavior, verify it against GitHub before relying on these notes.

## URL normalization

### New personal-space collection link

Input:

```text
https://space.bilibili.com/<mid>/lists/<sid>?type=season
```

Convert to:

```text
https://www.bilibili.com/medialist/play/<mid>?business=space_collection&business_id=<sid>
```

### New personal-space series link

Input:

```text
https://space.bilibili.com/<mid>/lists/<sid>?type=series
```

Convert to:

```text
https://www.bilibili.com/medialist/play/<mid>?business=space_series&business_id=<sid>
```

## Common commands

### Subtitle download with AI subtitles included

```bash
BBDown "<url>" --sub-only --skip-ai false --work-dir "<output-dir>"
```

### Subtitle download without AI subtitles

```bash
BBDown "<url>" --sub-only --work-dir "<output-dir>"
```

### Subtitle download and txt conversion through the wrapper

```bash
python scripts/bbdown_batch.py "<url>" --mode subtitle --work-dir "<output-dir>" --to-txt
```

### Video download

```bash
python scripts/bbdown_batch.py "<url>" --mode video --work-dir "<output-dir>"
```

### Audio-only download

```bash
python scripts/bbdown_batch.py "<url>" --mode audio --work-dir "<output-dir>"
```

### Cover-only download

```bash
python scripts/bbdown_batch.py "<url>" --mode cover --work-dir "<output-dir>"
```

### Info-only parse

```bash
python scripts/bbdown_batch.py "<url>" --mode info
```

## Cookie guidance

- Public subtitle downloads often work without a cookie.
- Use a cookie when the user needs member-only content, login-gated subtitles, or more stable access.
- Do not write user cookies into tracked files. Pass them at runtime.

Example:

```bash
python scripts/bbdown_batch.py "<url>" --mode subtitle --cookie "SESSDATA=..."
```

## Troubleshooting

### BBDown not found

- Install `BBDown` first.
- Or download a release binary and pass `--bbdown "<path-to-BBDown.exe>"`.
- Or set `BBDOWN_BIN`.

### ffmpeg missing

- Subtitle, cover, info, and many audio-only tasks are usually still fine.
- Merged media output may fail without `ffmpeg` or another supported muxer.

### Collection parses but some items have no subtitles

- Confirm whether those items actually expose subtitle tracks.
- If AI subtitles are acceptable, make sure `--skip-ai false` is present.
- If nothing exists, report the missing items explicitly instead of retrying forever.
