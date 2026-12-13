# Working agreements

Public repository of reusable personal methods (never private account configuration). User instructions and project rules always take priority.

## Executable checks (run before finishing)

- `python3 tools/check_release.py --strict-hygiene` — enforces frontmatter, invocation locks (`mac-app`, `learn`), `README.md`/`README.zh-CN.md` sync, relative links/anchors, orphan references, privacy/secret patterns, and markdown byte budgets.
- `python3 tools/check_release.py --run-tests` — runs all offline unit test suites across the repo.
- `python3 tools/check_release.py --check-links` — verifies local `~/.local/share/agentctl/skills/<skill>` symlinks point to this checkout without copy drift (local Mac only).

## Irreducible guardrails

- **Public/private boundary:** Keep credentials, Notion IDs/URLs, account identities, local profiles, recordings, caches, and receipts strictly outside Git—store private bindings in `~/.config/personal-skills/profiles/<skill>/` (owner-only permissions) and use fictional data in public examples. Fresh installs without an owner profile must keep missing config missing (never default to the author's account).
- **Authoritative sync:** When creating, revising, renaming, or deleting a personal skill locally, update this repo in the same task, use `agentctl` for authorized personal Skill links (`agy`, `codex`, and `claude` by default; no project or Bot imports), update `README.md` + `README.zh-CN.md`, run the checks above, inspect `git diff` for leaks, and push.
- **Safety & review discipline:** Preserve concurrent edits, host approvals, and existing invocation restrictions. Use English for commits, Issues, and PRs; keep execution receipts out of reader docs. Never broaden permissions, silently switch browsers/accounts, or treat installing a skill as executing it.
