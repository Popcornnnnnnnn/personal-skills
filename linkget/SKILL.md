---
name: linkget
description: "Use for media downloads, offline article archives, saved caption or keyframe files, local media processing and explicit LinkGet requests. Excludes routine online reading, search and summaries."
---

# Linkget

## Use Linkget

- Core usage: `--folder DIR` (not `-o`), `--photos`, `--non-interactive --json`, and `linkget batch`. Run `linkget --help` (or `linkget read --help` for reads/transcription) before using any other subcommand or flag.
- Carry forward the input URLs or paths, requested result, destination, and any format or access constraints. Quote inputs and pass `--non-interactive --json` where supported.
- Check the actual output and every batch item's status. Retry only unfinished items. If Photos import verification is pending, keep the staged originals. Once access is available, `linkget recover TASK --verify` checks the existing import and can remove verified staged files.
- Follow the CLI's next step and leave sign-in or website challenges to the user. Continue the task when a supported workaround is available.

## Report problems

When authorized to write GitHub issues, report reproducible or recurring problems with the skill to [Personal Skills](https://github.com/Popcornnnnnnnn/personal-skills/issues) and CLI bugs to [Linkget](https://github.com/Popcornnnnnnnn/linkget/issues). Keep one-off blockers with the task.

Search for duplicates first. Add new evidence to an existing issue or label a new report `skill-feedback`. Include the CLI version, skill revision if known, shareable steps, expected and actual results, any workaround, and verified agent attribution.
