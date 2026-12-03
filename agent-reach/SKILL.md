---
disable-model-invocation: true
name: agent-reach
description: "Route explicit web research, public URL reads, and supported social-platform queries to a suitable read-only source. Prefer dedicated skills for downloads or service-specific workflows."
metadata:
  openclaw:
    homepage: https://github.com/Panniantong/Agent-Reach
---

# Agent Reach

Use native search for general research and original sources for a specific URL. Prefer Linkget for downloads, offline copies, and transcript extraction. Follow the shared browser rules and `browseros-neo` when a page needs interaction or an existing login.

| Source | First route | Fallback |
| --- | --- | --- |
| General web, news, papers | Native search or fetch | `agent-reach web ... --backend public-web` |
| GitHub | `gh` | Native search |
| Bilibili | Anonymous `bili` search or metadata | Public search or Neo if the task needs the signed-in page |
| X, Reddit, Zhihu, Xiaohongshu | Native domain-filtered search | Neo |
| Douyin, Facebook, Instagram, Xueqiu | Neo | Public search index |
| V2EX | Public API | Neo |
| YouTube | `yt-dlp` for metadata or subtitles | Linkget for captions or transcription |
| LinkedIn and jobs | Native public search | Neo |

- Add `--backend public-web` to Agent Reach searches and reads. Keep its own browser and login commands out of the workflow.
- Run independent public lookups in parallel. Give a CLI or API route eight seconds for its initial attempt. Switch routes after a timeout, block, or unusable response. Reuse the failure result for 30 minutes within the task.
- Read original sources where available. Cite direct links, flag gaps when a result is limited to a search snippet or login-gated preview, and stop when the evidence answers the question.
- Use `agent-reach doctor` for explicit diagnostics or when the configured route itself is the problem. Maintain the CLI separately through the pinned `uv` install and preserve the custom skill after upstream updates.

## References

- [Search](references/search.md), [social platforms](references/social.md), [jobs](references/career.md), [web reading](references/web.md), and [video](references/video.md)
- Run `agent-reach channels` for the installed CLI’s supported actions and arguments.
