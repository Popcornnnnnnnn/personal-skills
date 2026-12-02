---
name: linkget
description: "Download offline article archives (X Articles, WeChat, Toutiao, Zhihu, and public web pages) with Markdown, standalone HTML, metadata, and local assets, download social media photos/videos/audio, or extract transcripts/keyframes via the local linkget CLI."
---

# Linkget

## Choose the command

| User wants | Start here |
| --- | --- |
| Save several links | `linkget batch 'URL1' 'URL2' --folder DIR` |
| Save one media link | `linkget 'URL' --folder DIR` or `linkget 'URL' --photos` for Apple Photos |
| Archive an article | `linkget 'URL' --as article --folder DIR` or `--photos` for an X Article image |
| Read existing video captions only | `linkget read 'URL' --subtitles only --stdout --stdout-format md` |
| Read or transcribe content | `linkget read 'URL_OR_PATH' --foreground` |
| Read the text of a regular X post | Read the post in BrowserOS neo |
| Check an uncertain route | `linkget inspect 'URL_OR_PATH' --no-network` |

Quote URLs and add `--non-interactive --json` for structured results. For `read --stdout`, use `--non-interactive` and the requested `--stdout-format`. Use one batch for independent links so one failed download cannot skip the others. Captions-only reads use available complete captions and skip media download and local transcription.

`inspect --no-network` creates no job. Check `supported`, `engine`, the matching `supports_*` field, `destination_preview`, `destination_error`, and `session_state`. Use `linkget doctor --non-interactive --json` for setup or tooling failures. See [command options](references/commands.md) for article and media flags, background reads, and MCP.

## Check the result and recover

- Read the JSON result and check the destination before declaring success. For a batch, inspect each item's `status`, including when the command returns a nonzero exit code. Retry only unfinished items with `linkget retry TASK --non-interactive --json`.
- If Photos import ran but the managed-copy check failed, inspect the existing import and keep the staged original. Once access is available, use `linkget recover TASK --verify --non-interactive --json` to check the managed copy without re-downloading or re-importing. The command can remove verified staged files. Use `linkget tasks --json` for read-only task inspection.
- Follow `error.next_step` for login or website checks. Use the documented session flow and leave sign-in and website challenges to the user. Preview staging cleanup with `linkget clean --older-than 7d --json`. Apply cleanup only within the task's scope.

## Report problems after use

File reproducible or recurring friction directly in the owning repo when Issue writes are authorized. Use [personal-skills](https://github.com/Popcornnnnnnnn/personal-skills/issues) for skill guidance and [linkget](https://github.com/Popcornnnnnnnn/linkget/issues) for CLI behavior. Keep an ordinary task blocker with the task. Search before filing, add repeat evidence to an existing issue, and label new reports `skill-feedback`.

Include the Linkget version, skill revision if known, command with a shareable input, expected and observed behavior, any workaround, and verified agent attribution. Continue the original task when a supported workaround exists. To triage on demand, filter open Issues by `skill-feedback`, check the reproduction, and use the repo's delivery workflow for a verified fix.
