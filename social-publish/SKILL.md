---
name: social-publish
description: "Prepare platform-specific publishing packages and a Notion pre-publish review page (scripts, uploaded media, and channel readiness) for Reddit, X, Product Hunt, LINUX DO, TikTok, and RedNote/Douyin. Never publish without explicit per-channel authorization or automate manual-only channels."
---

# Social Publish

Create platform-native publishing packages for Reddit, X, Product Hunt, LINUX DO, RedNote (Xiaohongshu), and any requested launch channel, gated by a standardized Notion pre-publish review page. Never recycle one generic announcement across platforms.

## Boundaries & storage

- **Review first:** Prepare local packages and the Notion pre-publish review page first. Never publish, submit, schedule, or automate engagement on any channel without explicit per-channel user approval after review.
- **Manual-only channels:** Never automate logins, uploads, drafts, or posting on RedNote (Xiaohongshu) or Douyin, and leave mobile-app TikTok posting to the user when attaching trending sounds.
- Keep promotional assets outside the product repo by default, organized in the caller's campaign directory (`README.md`, `reddit/<community>/`, `x/`, `product-hunt/`, `linux-do/`, `xiaohongshu/` or `xiaohongshu/<note-slug>/`). Never invent metrics, adoption, pricing, or product behavior.

## Pre-publish Notion review gate

Before any live publish, build or update a Notion pre-publish review page (via `notion-writing`) containing:
1. **Channel readiness matrix:** Separate **agent-publishable** (paused pending per-channel chat approval), **waiting on sign-in/onboarding**, and **manual-only** channels (RedNote, Douyin, mobile TikTok with trending sounds).
2. **Complete copy & notes:** Exact titles, bodies, threads, hashtags, links, pinned comments, and fact-only Product Hunt Maker notes.
3. **Uploaded media:** Native Notion uploads for inline preview (zero local paths or session IDs in reader text).
4. **Compliance gates:** Storefront availability, account eligibility, non-affiliation notices, and anti-automation rules.

## Workflow

1. **Source truth:** Gather verified facts from the repo, release page, or real media; record canonical URL, platform support, pricing, and limits in campaign metadata even when a platform forbids external links in copy.
2. **Platform prep:** Read the target reference below (research the exact Reddit community; pick RedNote pillar + carrier) and verify time-sensitive limits, flairs, and account gates live.
3. **Draft & polish:** Write natively for each audience. Use `humanize-text` when available for editable Chinese copy. Preserve facts, technical IDs, URLs, limits and disclosures. Keep handwritten text verbatim. LINUX DO requires screenshots for AI-written or polished intros.
4. **Validate:** Recheck facts, limits, anti-diversion rules, and asset crops. For RedNote, run `python3 scripts/check_xiaohongshu.py <package-dir>` (add `--ocr` on macOS after rendering slides).
5. **Deliver for review:** Save local packages + Notion review page, explicitly stating nothing was published.

## Platform routing

- **Reddit:** [references/reddit.md](references/reddit.md) — community rules & account eligibility govern readiness.
- **X:** [references/x.md](references/x.md) — default to one concise post; thread only when each post adds distinct value.
- **Product Hunt:** [references/product-hunt.md](references/product-hunt.md) — listing fields + fact-only Maker notes; never generate a ready-to-paste Maker comment.
- **LINUX DO:** [references/linux-do.md](references/linux-do.md) — `#开源推广` (full open source + repo backlink + 5-item template all `是`) or `#公益推广`, primary category tag (`类版块组`) before `#开源推广`, handwritten intro verbatim (or screenshot AI text), save as draft only.
- **RedNote (Xiaohongshu):** [references/xiaohongshu.md](references/xiaohongshu.md) — zero external URLs/CLI commands/QR/contact hooks in copy or slides; record exact `AI创作声明` action; manual upload/scheduling only.
- **Other channels** (Douyin, TikTok, HN, V2EX, Jike): record exact copy, media, storefront limits, and manual-only boundaries on the Notion review page.

## Shared asset rules & local profile

- Prefer real UI screenshots and authentic photos (never fabricate UI). One strong asset beats filler; each added image must explain a distinct point with sparse, feed-legible text inside safe margins. Store assets inside each platform folder for self-containment.
- If `~/.config/personal-skills/profiles/social-publish/SKILL.md` exists, read it once for local destinations and constraints (keep local; never invent an account or destination without a profile).
