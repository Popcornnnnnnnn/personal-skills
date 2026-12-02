# Linkget command options

## Articles

Linkget detects X Articles, WeChat, Toutiao, Zhihu, Raspberry Pi, and public web articles. `--as article` or `--article` forces article mode for an X `/status/ID` link.

```sh
linkget 'https://example.com/post' --as article --folder ./articles --non-interactive --json
linkget 'https://x.com/USER/article/ID' --photos --non-interactive --json
linkget 'https://x.com/USER/status/ID' --as article --photos --date-now --non-interactive --json
```

- Use `--folder`, `--article-folder`, or an existing folder default for non-X articles. These articles reject `--photos`, `--date-now`, `--live-photos`, `--audio`, `--clip`, `--max-duration`, and `--max-size`.
- For X Articles, an explicit folder or `--no-assets` selects folder archiving. `--no-assets` skips embedded media. Full X Article content requires an authorized X session. Guest access may return a preview or `login_required`.
- The offline bundle includes `article.md`, standalone `article.html`, `content.txt`, `content.json`, `assets/`, and `source/`. For folder archives, check `article_folder`, `assets_downloaded`, and `assets_failed`. For Photos, check `article_photo` and `article_png`.
- Existing defaults can be managed with `linkget config --article-folder DIR`, `--clear-article-folder`, and `--x-article-photos` or `--no-x-article-photos`.

## Media and audio

```sh
linkget 'URL' --as video --folder ./downloads --non-interactive --json
linkget 'URL' --audio --audio-format mp3 --folder ./music --non-interactive --json
linkget 'URL' --clip 0:30-2:00 --max-duration 10m --max-size 100MB --folder ./clips --non-interactive --json
linkget batch 'URL1' 'URL2' --folder ./downloads --article-folder ./articles --jobs 3 --non-interactive --json
```

Use `--as auto|photo|video|article` to select a mode. Audio and music-only URLs require a folder route. Keep `--photos`, `--date-now`, and `--live-photos` off that route.

## Reads

```sh
linkget read 'VIDEO_URL_OR_PATH' --frames --max-frames 12 --frame-ocr --foreground --non-interactive --json
linkget read 'https://x.com/USER/status/ID' --folder ./x-read --foreground --non-interactive --json
linkget read 'URL_OR_PATH' --non-interactive --json
linkget read wait TASK --timeout 300 --json
linkget read show TASK --format md
```

Use `--foreground` or `--stdout` for a synchronous read. `--stdout-format` accepts `md`, `json`, and `txt`. `--subtitles only` requires available complete captions. Article reads retain their source and assets unless `--no-assets` is set. Use `--frames` for representative keyframes and `--frame-ocr` for text in frames.

## Inspection and MCP

Use `inspect --as auto|photo|video|article` to preview a specific save mode. Omit `--no-network` to probe remote metadata on a yt-dlp route. Check `canonical_url`, `tools_missing`, and `login_required` when diagnosing routing or setup.

`linkget mcp` exposes the CLI over stdio JSON-RPC, including `inspect_url`, `download`, `batch_download`, `list_tasks`, `task_status`, `retry_task`, `clean_stages`, and `get_config`.

Exit codes include `0` for success, `1` for failure, `2` for invalid syntax, `124` for a read wait timeout, and `130` for cancellation.
