# 网页与 RSS

## 普通网页

首选当前环境的原生 open/fetch 或站点直连。需要执行 JavaScript、登录态、展开全文或绕过静态读取缺失时，
使用 BrowserOS neo。

Jina Reader 只放在最后兜底，因为它可能遇到配额、Cloudflare challenge 或返回拦截页：

```bash
curl -sS --max-time 8 "https://r.jina.ai/URL"
```

返回内容必须检查：HTTP 成功不等于正文成功。若出现 challenge、access denied、登录页或异常短内容，立即
切换 BrowserOS neo/其他来源，并在当前 task 中缓存该后端失败 30 分钟。

## 已知 URL 的读取顺序

1. 原生 open/fetch；
2. 站点直接请求；
3. BrowserOS neo；
4. Jina Reader 最后补救。

同一页面不在多个读取器中反复尝试；第一次取得完整正文后就停止。

## RSS

优先直接请求 feed，再用已有解析工具：

```python
import feedparser

for entry in feedparser.parse("FEED_URL").entries[:5]:
    print(f"{entry.title} — {entry.link}")
```

RSS 是静态公开源，不需要 browser doctor 或登录态检查。
