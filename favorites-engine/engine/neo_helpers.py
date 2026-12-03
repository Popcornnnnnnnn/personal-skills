"""Versioned, PII-free BrowserOS neo Saved Helpers for parallel 4-platform favorites probing.

Every helper takes account/scope inputs at runtime — zero personal IDs are embedded
in the saved JS source so helpers are safe to persist inside BrowserOS neo across sessions.
"""
from __future__ import annotations

import json
from typing import Any

# Each helper is an async function expression compatible with BrowserOS neo's page.saveHelper(name, source)
NEO_HELPERS: dict[str, dict[str, str]] = {
    "fav_probe_xhs": {
        "host": "www.xiaohongshu.com",
        "description": "Verify signed-in XHS Favorites -> Notes tab via window.__INITIAL_STATE__ and DOM cards.",
        "source": r"""async (browser, page, inputs = {}) => {
  const expectedAccount = inputs.account || "";
  const url = expectedAccount
    ? `https://www.xiaohongshu.com/user/profile/${expectedAccount}?tab=fav&subTab=note`
    : "https://www.xiaohongshu.com/user/profile/me?tab=fav&subTab=note";
  const target = page || await browser.open(url);
  if (page && inputs.reload) {
    await target.reload();
  }
  const rawEval = await target.evaluateInPage(() => {
    const state = window.__INITIAL_STATE__ || {};
    const userInfo = (state.user && (state.user.userInfo || state.user.loggedInUserInfo || state.user.userPageData)) || {};
    const rawUserId =
      (state.user && state.user.userInfo && (state.user.userInfo.userId || state.user.userInfo.user_id)) ||
      (state.user && state.user.userPageData && state.user.userPageData.basicInfo && state.user.userPageData.basicInfo.redId) ||
      "";
    const bodyText = (document.body && document.body.innerText) || "";
    const links = Array.from(document.querySelectorAll('a[href*="/explore/"], a[href*="/discovery/item/"]'));
    const seen = new Map();
    for (const a of links) {
      const m = (a.getAttribute("href") || "").match(/\/(?:explore|discovery\/item)\/([0-9a-f]{24})/i);
      if (m && !seen.has(m[1])) {
        seen.set(m[1], {
          id: m[1],
          title: (a.innerText || a.getAttribute("title") || "").trim().slice(0, 160),
          url: `https://www.xiaohongshu.com/explore/${m[1]}`
        });
      }
    }
    const emptyMatch = /还没有收藏|暂无收藏|这里空空如也|No collections|Nothing here/i.test(bodyText);
    const countMatch = bodyText.match(/收藏\s*[·•]?\s*(\d+)/);
    const displayedTotal = countMatch ? Number(countMatch[1]) : (emptyMatch && seen.size === 0 ? 0 : null);
    return {
      url: location.href,
      observed_user_id: String(rawUserId || ""),
      items: Array.from(seen.values()),
      displayed_total: displayedTotal,
      positive_empty_dom: emptyMatch && seen.size === 0,
      has_login_gate: /登录后查看|扫码登录|手机号登录/.test(bodyText)
    };
  });
  const data = (rawEval && rawEval.value !== undefined) ? rawEval.value : (rawEval || {});
  const items = data.items || [];
  const accountVerified = expectedAccount
    ? ((data.url || "").includes(expectedAccount) || data.observed_user_id === expectedAccount) && !data.has_login_gate
    : !data.has_login_gate;
  const positiveEmpty = Boolean(data.positive_empty_dom && items.length === 0 && (data.displayed_total === 0 || data.displayed_total === null));
  return {
    platform: "xhs",
    account: expectedAccount || data.observed_user_id,
    account_verified: accountVerified,
    displayed_total: positiveEmpty ? 0 : data.displayed_total,
    accessible_count: items.length,
    unknown_count: (data.displayed_total !== null && data.displayed_total >= items.length) ? (data.displayed_total - items.length) : (positiveEmpty ? 0 : null),
    pagination_complete: positiveEmpty ? true : (data.displayed_total !== null ? items.length >= data.displayed_total : null),
    positive_empty: positiveEmpty,
    has_login_gate: data.has_login_gate,
    url: data.url,
    observed_at: new Date().toISOString(),
    items
  };
}""",
    },
    "fav_probe_douyin": {
        "host": "www.douyin.com",
        "description": "Verify signed-in Douyin Favorites -> Videos tab and extract stable numeric aweme IDs.",
        "source": r"""async (browser, page, inputs = {}) => {
  const expectedAccount = inputs.account || "";
  const url = "https://www.douyin.com/user/self?showTab=favorite_collection";
  const target = page || await browser.open(url);
  if (page && inputs.reload) {
    await target.reload();
  }
  const rawEval = await target.evaluateInPage((expAcc) => {
    const bodyText = (document.body && document.body.innerText) || "";
    // Scope strictly to the Favorites container so recommended/sidebar videos never leak in
    const favRoot = document.querySelector('[data-e2e="user-favorite-list"]');
    const favText = (favRoot && favRoot.innerText) || "";
    const links = favRoot
      ? Array.from(favRoot.querySelectorAll('a[href*="/video/"], a[href*="/note/"]'))
      : [];
    const seen = new Map();
    for (const a of links) {
      const m = (a.getAttribute("href") || "").match(/\/(?:video|note)\/(\d{15,22})/);
      if (m && !seen.has(m[1])) {
        seen.set(m[1], {
          id: m[1],
          title: (a.innerText || a.getAttribute("title") || "").trim().slice(0, 160),
          url: `https://www.douyin.com/video/${m[1]}`
        });
      }
    }
    const emptyMatch = /暂无收藏的视频|暂无内容|暂无收藏|还没有收藏|空空如也/.test(favText || bodyText);
    const tabMatch = bodyText.match(/视频\s*(\d+)/);
    const displayedTotal = tabMatch ? Number(tabMatch[1]) : (favRoot && emptyMatch && seen.size === 0 ? 0 : null);
    const hasAccount = expAcc ? bodyText.includes(expAcc) : true;
    return {
      url: location.href,
      has_fav_container: Boolean(favRoot),
      items: Array.from(seen.values()),
      displayed_total: displayedTotal,
      positive_empty_dom: Boolean(favRoot && emptyMatch && seen.size === 0),
      has_account_marker: hasAccount,
      has_login_gate: /登录后即可|扫码登录|验证码登录/.test(bodyText) && !/收藏/.test(bodyText)
    };
  }, expectedAccount);
  const data = (rawEval && rawEval.value !== undefined) ? rawEval.value : (rawEval || {});
  const items = data.items || [];
  const accountVerified = !data.has_login_gate && (!expectedAccount || data.has_account_marker || (data.url || "").includes("favorite_collection"));
  const positiveEmpty = Boolean(data.positive_empty_dom && items.length === 0 && (data.displayed_total === 0 || data.displayed_total === null));
  return {
    platform: "douyin",
    account: expectedAccount,
    account_verified: accountVerified,
    displayed_total: positiveEmpty ? 0 : data.displayed_total,
    accessible_count: items.length,
    unknown_count: (data.displayed_total !== null && data.displayed_total >= items.length) ? (data.displayed_total - items.length) : (positiveEmpty ? 0 : null),
    pagination_complete: positiveEmpty ? true : (data.displayed_total !== null ? items.length >= data.displayed_total : null),
    positive_empty: positiveEmpty,
    has_login_gate: data.has_login_gate,
    url: data.url,
    observed_at: new Date().toISOString(),
    items
  };
}""",
    },
    "fav_probe_tiktok": {
        "host": "www.tiktok.com",
        "description": "Verify signed-in TikTok Favorites -> Posts tab and extract canonical creator post URLs and numeric IDs.",
        "source": r"""async (browser, page, inputs = {}) => {
  const expectedAccount = (inputs.account || "").replace(/^@/, "");
  const url = expectedAccount
    ? `https://www.tiktok.com/@${expectedAccount}`
    : "https://www.tiktok.com/profile";
  const target = page || await browser.open(url);
  if (page && inputs.reload) {
    await target.reload();
  }
  // Wait for and click the real Favorites tab (never read own Uploads)
  await target.waitForSelector('[data-e2e="favorites-tab"]', { timeout: 6000 });
  const clickRes = await target.evaluateInPage(() => {
    const fav = document.querySelector('[data-e2e="favorites-tab"]');
    if (fav) { fav.click(); return true; }
    return false;
  });
  const favClicked = Boolean((clickRes && clickRes.value !== undefined) ? clickRes.value : clickRes);
  if (favClicked) {
    await target.waitForSelector('[data-e2e="favorites-item-list"], [data-e2e="user-empty-desc"], [class*="Empty"]', { timeout: 4000 });
  }
  const rawEval = await target.evaluateInPage((clicked) => {
    const bodyText = (document.body && document.body.innerText) || "";
    const favList = document.querySelector('[data-e2e="favorites-item-list"]');
    // Only extract links inside favorites-item-list (never user-post-item-list uploads!)
    const links = favList
      ? Array.from(favList.querySelectorAll('a[href*="/video/"], a[href*="/photo/"]'))
      : [];
    const seen = new Map();
    for (const a of links) {
      const href = a.href || a.getAttribute("href") || "";
      const m = href.match(/https?:\/\/www\.tiktok\.com\/@([A-Za-z0-9_.]+)\/(video|photo)\/(\d+)/);
      if (m && !seen.has(m[3])) {
        seen.set(m[3], {
          id: m[3],
          title: (a.innerText || a.getAttribute("title") || "").trim().slice(0, 160),
          url: `https://www.tiktok.com/@${m[1]}/${m[2]}/${m[3]}`
        });
      }
    }
    const emptyEl = document.querySelector('[data-e2e="user-empty-desc"]');
    const emptyText = (emptyEl && emptyEl.innerText) || bodyText;
    const emptyMatch = /No favorite|Favorite posts will appear here|Videos you favorited|haven't favorited|还没有收藏|暂无收藏/i.test(emptyText);
    const postsMatch = bodyText.match(/Posts\s*\(?(\d+)\)?/i);
    const displayedTotal = postsMatch ? Number(postsMatch[1]) : (clicked && emptyMatch && seen.size === 0 ? 0 : null);
    return {
      url: location.href,
      favorites_tab_clicked: clicked,
      items: Array.from(seen.values()),
      displayed_total: displayedTotal,
      positive_empty_dom: Boolean(clicked && emptyMatch && seen.size === 0),
      has_login_gate: /Log in to TikTok|Use QR code/i.test(bodyText) && !/Favorites/i.test(bodyText)
    };
  }, favClicked);
  const data = (rawEval && rawEval.value !== undefined) ? rawEval.value : (rawEval || {});
  const items = data.items || [];
  const accountVerified = !data.has_login_gate && (!expectedAccount || (data.url || "").toLowerCase().includes(`/@${expectedAccount.toLowerCase()}`));
  const positiveEmpty = Boolean(data.positive_empty_dom && items.length === 0 && (data.displayed_total === 0 || data.displayed_total === null));
  return {
    platform: "tiktok",
    account: expectedAccount,
    account_verified: accountVerified,
    displayed_total: positiveEmpty ? 0 : data.displayed_total,
    accessible_count: items.length,
    unknown_count: (data.displayed_total !== null && data.displayed_total >= items.length) ? (data.displayed_total - items.length) : (positiveEmpty ? 0 : null),
    pagination_complete: positiveEmpty ? true : (data.displayed_total !== null ? items.length >= data.displayed_total : null),
    positive_empty: positiveEmpty,
    has_login_gate: data.has_login_gate,
    url: data.url,
    observed_at: new Date().toISOString(),
    items
  };
}""",
    },
}


def build_parallel_probe_script(
    *,
    accounts: dict[str, str],
    tiktok_account: str | None = None,
    close_tabs: bool = True,
    save_helpers: bool = False,
) -> str:
    """Emit ONE compact BrowserOS neo `run` script that probes XHS, Douyin, and TikTok in parallel."""
    payload = json.dumps(
        {
            "xhs": accounts.get("xhs", ""),
            "douyin": accounts.get("douyin", ""),
            "tiktok": tiktok_account or "",
            "close_tabs": close_tabs,
            "save_helpers": save_helpers,
        },
        ensure_ascii=False,
    )
    xhs_src = json.dumps(NEO_HELPERS["fav_probe_xhs"]["source"])
    dy_src = json.dumps(NEO_HELPERS["fav_probe_douyin"]["source"])
    tt_src = json.dumps(NEO_HELPERS["fav_probe_tiktok"]["source"])

    return f"""const cfg = {payload};
const xhsSrc = {xhs_src};
const dySrc = {dy_src};
const ttSrc = {tt_src};

const jobs = [];
const openedPages = [];

if (cfg.xhs) {{
  jobs.push((async () => {{
    const p = await browser.open(`https://www.xiaohongshu.com/user/profile/${{cfg.xhs}}?tab=fav&subTab=note`);
    openedPages.push(p);
    if (cfg.save_helpers) {{ try {{ await p.saveHelper("fav_probe_xhs", xhsSrc); }} catch (_) {{}} }}
    const fn = eval("(" + xhsSrc + ")");
    return await fn(browser, p, {{ account: cfg.xhs }});
  }})());
}}
if (cfg.douyin) {{
  jobs.push((async () => {{
    const p = await browser.open("https://www.douyin.com/user/self?showTab=favorite_collection");
    openedPages.push(p);
    if (cfg.save_helpers) {{ try {{ await p.saveHelper("fav_probe_douyin", dySrc); }} catch (_) {{}} }}
    const fn = eval("(" + dySrc + ")");
    return await fn(browser, p, {{ account: cfg.douyin }});
  }})());
}}
if (cfg.tiktok) {{
  jobs.push((async () => {{
    const p = await browser.open(`https://www.tiktok.com/@${{cfg.tiktok}}`);
    openedPages.push(p);
    if (cfg.save_helpers) {{ try {{ await p.saveHelper("fav_probe_tiktok", ttSrc); }} catch (_) {{}} }}
    const fn = eval("(" + ttSrc + ")");
    return await fn(browser, p, {{ account: cfg.tiktok }});
  }})());
}}

const results = await Promise.allSettled(jobs);
const out = {{}};
for (const r of results) {{
  if (r.status === "fulfilled" && r.value && r.value.platform) {{
    out[r.value.platform] = r.value;
  }} else if (r.status === "rejected") {{
    out._errors = out._errors || [];
    out._errors.push(String(r.reason));
  }}
}}

if (cfg.close_tabs) {{
  for (const p of openedPages) {{
    try {{ await p.close(); }} catch (_) {{}}
  }}
}}
return out;
"""
