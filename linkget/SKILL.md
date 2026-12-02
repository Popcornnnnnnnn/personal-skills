---
name: linkget
description: "Use Linkget when asked to download media from a link, save an offline article, or extract captions, transcripts, or keyframes from a link or local file."
---

# Linkget

Use Linkget when asked to download media from a link, save an offline article, or extract captions, transcripts, or keyframes from a link or local file.

## Use Linkget

- Run `linkget --help` for the installed version's commands and flags. For reads or transcription, use `linkget read --help`. Use the user's preferred browser for ordinary X post reading.
- Carry forward the input URLs or paths, requested result, destination, and any format or access constraints. Quote inputs and prefer non-interactive, structured output where supported.
- Check the actual output and every batch item's status. Retry only unfinished items. If Photos import verification is pending, keep the staged originals. Once access is available, `linkget recover TASK --verify` checks the existing import and can remove verified staged files.
- Follow the CLI's next step and leave sign-in or website challenges to the user. Continue the task when a supported workaround is available.

## Report problems

When authorized to write GitHub issues, report reproducible or recurring problems with the skill to [Personal Skills](https://github.com/Popcornnnnnnnn/personal-skills/issues) and CLI bugs to [Linkget](https://github.com/Popcornnnnnnnn/linkget/issues). Keep one-off blockers with the task.

Search for duplicates first. Add new evidence to an existing issue or label a new report `skill-feedback`. Include the CLI version, skill revision if known, shareable steps, expected and actual results, any workaround, and verified agent attribution.
