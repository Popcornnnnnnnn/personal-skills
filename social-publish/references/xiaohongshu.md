# RedNote (Xiaohongshu / 小红书)

Visual-first, search-driven, and strictly policed against browser automation and off-platform diversion. Automate locally up to the self-contained folder; keep upload, scheduling, replies, and account actions strictly manual.

## Account & automation boundaries

- **Zero auto-posting or bots:** No individual publishing API exists (`write_notes` on `open.xiaohongshu.com` is enterprise-only). Browser clickers (`Event.isTrusted === false`), synthetic `.fill()`, third-party MCP uploaders, and reverse-engineered `x-s`/`x-t` signers trigger error `300012`, shadow throttling (`限流`), or bans—jeopardizing the one real-name (`实名认证`) Pugongying (`蒲公英`) slot.
- **Offline-first research:** Pull ideas from local code, changelogs, reading notes, and real photos. Only with explicit user authorization, keep live `xiaohongshu.com` checks passive and bounded (1 tab, `<=2` searches/run, `<=3` pages, `>=15 min` gap; stop immediately on login modal, slider CAPTCHA, or `300012`). Never replay cookies in scripts, strip `xsec_token` from `/explore/<id>`, or monkey-patch `fetch`/`XHR`.
- **Network region (`IP属地`):** Route `xiaohongshu.com` and `xhscdn.com` directly (`Rule` mode, never overseas `Global` proxy) for Mainland accounts; use `xiaohongshu.com`/`creator.xiaohongshu.com` instead of `rednote.com`.

## Pillars & conversion model (one pillar per note)

1. **`indie-build`:** One concrete pain point, constraint, or before/after build lesson. Convert via **"Name, Don't Link"** (clear searchable product name + real UI on screen, or official profile-mounted Fan Group `群聊`).
2. **`tech-explainer`:** Pure visual breakdown of an AI workflow/architecture with zero product pitch, price, or download—the only safe pillar for standard Shutiao (`薯条`) heating.
3. **`personal-life`:** Authentic running/cycling/daily moments from real photos or Live Photos (`实况图`), zero synthetic imagery or sales angle.

## Off-platform diversion (`导流违规`) — prose + slide OCR

Both prose and rendered slide/video frames are OCR-scanned. Ban from every title, body, hashtag, and visual:
- External URLs (`http://`, `https://`, `www.`), repo paths (`github.com/...`), and domains (`.com`, `.io`, `.ai`, `.app`, `.dev`)—write plain brand names (`GitHub`, `Claude`).
- CLI install/download strings (`brew install`, `npm i`, `pip install`, `git clone`, `curl ... | sh`), including inside terminal screenshots or browser URL bars.
- QR codes, barcodes, third-party watermarks, emails, contact IDs, or WeChat/DM hooks (`加V`, `私v`, `vx`, `绿泡泡`, `地球号`, `私信发链接`, `评论区扣1领`).
- Platform-scraping/evasion pairs (`小红书` + `无水印下载`/`爬虫`/`自动发帖`/`绕过审核`/`去除AI标识`).

## Mandatory AIGC disclosure (`自主声明`)

Under `《人工智能生成合成内容标识办法》` and Xiaohongshu's `AI创作声明`:
- **Not required:** Real UI screenshots, clean terminal captures, code-rendered HTML/CSS cards, real camera/iPhone photos, Live Photos, and human-edited prose.
- **Required:** Any AI-generated image/illustration, AI avatar, synthetic TTS voiceover, or heavily AI-synthesized scene **must** check `AI创作声明` (`内容含AI合成元素`).
- Record exact basis in `POST.md` & `CHECKLIST.md`; never strip C2PA/EXIF metadata or hide synthetic media (undeclared AI triggers forced labeling + `限制分发`).

## Writing limits & style

- **Title (`标题`):** `<=20` UTF-16 chars (JS `.length`: CJK=1, ASCII=1, surrogate emoji=2+); front-load hook in first 10–15 chars (mobile cards truncate ~16).
- **Body (`正文`):** `<=1,000` UTF-16 chars including 3–5 trailing `#话题` tags (leave headroom for interactive topic pills). Plain text only—no Markdown `**bold**` or `[text](https://...)`; break lines every 1–3 sentences.
- Use `humanize-text` when available on editable Chinese prose. Preserve facts and handwritten copy. Ban clichés (`在当今时代`, `众所周知`, `底层逻辑`, `赋能`, `抓手`, `闭环`, `"不是X，而是Y"`, `"不仅…更是…"`, emoji-per-line bullet walls). Write concrete first-person prose.

## Media, scheduling & monetization guardrails

- **Carousel (`carousel`):** `3:4` vertical (`1242x1660` or `1080x1440`, min `900x1200`), 1–18 slides (typically 4–9; `01-cover` with 1 focal visual and `<=10–12` large words inside safe margins). Frame desktop shots onto `3:4` with URL bars cropped/masked.
- **Video (`video`):** `9:16` vertical (`1080x1920`), ~35–60s, captions inside safe margins, plus `3:4` cover crop. Never upload raw `16:9` desktop walkthroughs with undeclared synthetic TTS.
- **Live Photos (`live-photo`):** Upload via **Xiaohongshu mobile app** (desktop `creator.xiaohongshu.com` flattens Live Photos).
- **Manual last mile & Shutiao/Pugongying:** Use `creator.xiaohongshu.com` official **Scheduled Publishing (`定时发布`, 1h–14d ahead)** ~15–20 min before `07:30`/`12:00`/`20:00`. Never use `互赞群` or `秒赞` (risks Pugongying `>=1,000` followers + clean 30-day record). Mark `Shutiao eligible: No` on commercial/`indie-build` notes (`营销属性无法推广`); test Shutiao only on pure non-commercial `tech-explainer` notes.

## Package & preflight check

Folder: `xiaohongshu/` (or `xiaohongshu/<note-slug>/`):
- `POST.md`: `# Metadata` (`Pillar`, `Carrier`, `Publish channel`, `AIGC disclosure`, `Shutiao eligible`, `Suggested schedule`, `Conversion path`), `## Title` (single line `<=20` UTF-16), `## Title options`, `## Body` (prose + 3–5 `#话题`, `<=1,000` UTF-16), `## Assets`.
- `CHECKLIST.md`: UTF-16 counts, OCR anti-diversion pass, anti-AI-slop check, `AI创作声明` action, aspect/cover/Live-Photo check, Shutiao note, manual upload steps.
- `assets/`: ordered media (`01-cover.png`, `02-...`, or `video.mp4` + `cover.png`).

Run `python3 scripts/check_xiaohongshu.py <package-dir>` (`--ocr` on macOS after rendering slides; `--copy-only` on draft text) and resolve all errors before reporting readiness.

## First-party references (verify limits live)

- Creator Platform (`定时发布`): https://creator.xiaohongshu.com/
- Pugongying (`蒲公英`): https://pgy.xiaohongshu.com/
- Open Platform: https://open.xiaohongshu.com/
- Community Guidelines: https://agree.xiaohongshu.com/
