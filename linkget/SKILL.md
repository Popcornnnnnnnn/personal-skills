---
name: linkget
description: "Use the local Linkget CLI to save social media photos, videos, and audio, archive articles from X, WeChat, Toutiao, Zhihu, and public web pages, or extract captions, transcripts, and keyframes."
---

# Linkget

## Choose a command

| User wants | Start here |
| --- | --- |
| Save several independent links | `linkget batch 'URL1' 'URL2' --folder DIR` |
| Save one media link | `linkget 'URL' --folder DIR` or `linkget 'URL' --photos` |
| Archive an article | `linkget 'URL' --as article --folder DIR`. Use `--photos` for an X Article image. |
| Read existing video captions only | `linkget read 'URL' --subtitles only --stdout --stdout-format md` |
| Read or transcribe content | `linkget read 'URL_OR_PATH' --foreground` |
| Read the text of a regular X post | Read the post in BrowserOS neo |
| Check an uncertain route | `linkget inspect 'URL_OR_PATH' --no-network` |

- Quote URLs and use `--non-interactive --json` for structured results. With `read --stdout`, use `--non-interactive` and select the output with `--stdout-format`. Captions-only reads require complete captions and skip media downloads and transcription.
- `inspect --no-network` creates no job. Check `supported`, `engine`, the relevant `supports_*` field, `destination_preview`, `destination_error`, and `session_state`. For setup failures, run `linkget doctor --non-interactive --json`.
- See [command options](references/commands.md) for article and media flags, background reads, and MCP.

## Check the result and recover

- Check the JSON result and the destination before declaring success. Check every batch item's `status` even if the batch exits nonzero. Retry only unfinished items with `linkget retry TASK --non-interactive --json`.
- If Photos imported a file but verification failed, keep the staged original and inspect the existing import. Once access is available, run `linkget recover TASK --verify --non-interactive --json` to verify the managed copy without downloading or importing again. Recovery can remove verified staged files. Use `linkget tasks --json` for read-only inspection.
- Follow `error.next_step` for login or website checks. Leave sign-in and website challenges to the user. Preview staging cleanup with `linkget clean --older-than 7d --json` and apply it only within the task's scope.

## Report problems

When authorized to write GitHub issues, report problems you can reproduce or that keep happening.

- Problems with this skill's instructions go to [Personal Skills](https://github.com/Popcornnnnnnnn/personal-skills/issues). CLI bugs go to [Linkget](https://github.com/Popcornnnnnnnn/linkget/issues). One-off blockers, such as needing to sign in, stay with the current task.
- Search for duplicates. Add new evidence to an existing issue or label a new report `skill-feedback`.
- Include the Linkget version, skill revision if known, command with shareable input, expected and actual results, any workaround, and verified agent attribution. Continue the task if a supported workaround works.
