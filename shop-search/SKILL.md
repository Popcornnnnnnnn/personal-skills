---
name: shop-search
description: "Fast unified product search and SKU price verification across Chinese domestic platforms (JD, Taobao/Tmall, Xianyu/Goofish, and SMZDM) using Chrome or a supported shopping connector. Use for comparing prices, checking deals/subsidies, and verifying exact SKUs without adding to cart or purchasing."
---

# Domestic Shopping Search (JD, Taobao/Tmall, Xianyu, SMZDM)

Read-only shopping research across Chinese domestic platforms using Chrome for direct inspection. Never add items to a cart, start checkout, or bypass a login/CAPTCHA challenge.

## Entrypoints

Use `chrome-handoff` for direct read-only searches and SKU verification. Only if the separately installed backend supports the authorized browser, use the `shop-research` MCP tools (`search_products`, `get_product_detail`, `get_product_reviews`, `compare_products`, `runtime_status`, `resume_collection`), or run the bundled CLI wrapper `scripts/search.py` (which delegates to the configured `shop-research` binary):

```sh
# 1. Check the optional backend & risk-latch status
python3 scripts/search.py status

# 2. Fast parallel search across all domestic platforms + top-N exact SKU check
python3 scripts/search.py search "WD SN850X 4TB" \
  --platforms jd,taobao,xianyu,smzdm \
  --min-price 1000 \
  --exclude 硬盘盒,散热片,马甲 \
  --limit 8 \
  --verify-top 3 \
  --sku-filter 4TB

# 3. Inspect one product's exact SKU matrix, promo/subsidy notes, and reviews
python3 scripts/search.py detail "https://item.jd.com/100012345678.html" --sku-filter 4TB

# 4. Single-platform shorthand
python3 scripts/search.py jd "SN850X 4TB" --limit 10

# 5. Clear risk latch only after the user resolves login/CAPTCHA in Chrome
python3 scripts/search.py resume

# 6. Gently refresh homepage cookies on Taobao, JD, and Xianyu and report any expired sessions
python3 scripts/search.py keepalive
```

## Recommended 4-Step Research Flow

1. **Choose platforms deliberately:**
   - Default to all four (`jd,taobao,xianyu,smzdm`) when comparing domestic prices broadly, or only the platform(s) the user named.
   - `smzdm` surfaces recent after-coupon deal leads, historical-low context, and Pinduoduo/subsidy pointers without scraping hostile app-only walls.
   - `xianyu` gives the live secondary-market floor.
2. **Search with concrete model queries and anti-noise filters:**
   - Prefer specific candidate model names over vague category terms (for example, `SN850X 4TB` and `NM790 4TB` rather than only `4TB SSD`).
   - Set `--min-price` to filter out bait accessories (cables, empty enclosures, heatsinks) and pass `--exclude` for irrelevant variants.
3. **Verify exact SKUs on top finalists before quoting final prices:**
   - Search-card prices on JD and Taobao/Tmall often show the cheapest SKU in a multi-variant listing and omit checkout subsidies.
   - Use `--verify-top 2..5` with `--sku-filter` (or `detail` on the top 2–5 finalists) to confirm the exact variant price, stock status, and visible subsidy/coupon notes (national subsidy, 10-Billion Subsidy, PLUS/88VIP, store vouchers).
4. **Report a scannable comparison with honest coverage:**
   - Show: **Model / Verified SKU · Platform & Store Tier · Price (+ Promo/Subsidy Note) · Freshness · Direct Link**.
   - Distinguish search-card leads from verified SKU prices.
   - If a platform trips `RiskBlockedError` (login wall or CAPTCHA), stop retrying that platform, report the exact retained task tab/blocker honestly, present any partial results from unaffected platforms, and only run `resume` after the user clears the challenge in Chrome.

## Safety & Credential Boundaries

- Use the authorized Chrome profile. Do not extract cookies, switch profiles or revive retired scraping bridges.
- Never attempt to solve or bypass a CAPTCHA, verification slider, or login gate.
- Keep detail verification bounded (at most 5 finalists per search unless the user asks for deeper comparison).

## Local owner context

If `~/.config/personal-skills/profiles/shop-search/SKILL.md` exists, read it once for this task's private destinations, environment, and local constraints. Keep that profile local and never copy private paths or identifiers into public skill files.
