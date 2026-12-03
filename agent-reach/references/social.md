# 社交媒体与社区

需要浏览器时遵守共享浏览器规则和 `browseros-neo`。先核实站点可达性。顺序操作同一标签页，保留用户原有页面，只关闭本次任务新建且无需保留的标签页。初次导航约 8 秒，正常加载可多等一次。受阻时记录访问限制，并查公开索引。

## 平台路由

| 平台 | 首选 | 兜底与注意事项 |
|---|---|---|
| X / Twitter | BrowserOS neo：`x.com/search`、帖子、用户页 | 原生搜索 `site:x.com QUERY`；`twitter-cli` 仅在已知健康时补充 |
| Reddit | BrowserOS neo：站内搜索、帖子与评论 | 原生搜索 `site:reddit.com QUERY`；匿名 JSON 和 rdt-cli 不作为默认 |
| 知乎 | BrowserOS neo：`zhihu.com/search`、问题/回答 | 原生搜索 `site:zhihu.com QUERY` |
| B站 | BrowserOS neo：`search.bilibili.com`、视频页 | 原生搜索；字幕见 [video.md](video.md) |
| 抖音 | BrowserOS neo：站内搜索/创作者页 | 原生搜索公开索引；不启动 MediaCrawler |
| Facebook | BrowserOS neo 登录态搜索/主页/群组 | 公开索引只能补漏，不保证群组内容 |
| Instagram | BrowserOS neo 登录态搜索/用户页 | 关键词搜索常先定位账号，再读用户帖子 |
| 雪球 | BrowserOS neo：个股/用户/讨论页 | 原生搜索公开索引 |
| V2EX | 公开 API | BrowserOS neo |

### 常用站内搜索 URL

将关键词做 URL 编码后使用：

```text
https://x.com/search?q=QUERY&src=typed_query&f=live
https://www.reddit.com/search/?q=QUERY
https://www.zhihu.com/search?type=content&q=QUERY
https://search.bilibili.com/all?keyword=QUERY
https://www.douyin.com/search/QUERY
```

## 小红书：xhs → BrowserOS neo

小红书先给 `xhs` 一次便宜的真实请求；不要先跑 doctor：

```bash
xhs search "query"
```

- 8 秒内返回有效结果：继续用搜索结果中的完整 URL（包含 `xsec_token`）读取。
- 命令缺失、登录失效、验证码、API error 或超时：30 分钟内不再重试 xhs，立即改用 BrowserOS neo；
  使用 Neo 及其中现有会话。
- BrowserOS neo 仍不可用：原生搜索 `site:xiaohongshu.com QUERY` 只做公开索引补漏。
- 不用裸 note id 深读；先从搜索/feed 取得完整 URL。
- 批量深翻容易触发验证码；拿到足够代表性材料后停止。

本 skill 只读，不发帖、不评论、不点赞、不收藏。

## V2EX 公开 API

```bash
curl -s --max-time 8 \
  "https://www.v2ex.com/api/topics/hot.json" \
  -H "User-Agent: agent-reach/fast-router"

curl -s --max-time 8 \
  "https://www.v2ex.com/api/topics/show.json?node_name=python&page=1" \
  -H "User-Agent: agent-reach/fast-router"

curl -s --max-time 8 \
  "https://www.v2ex.com/api/replies/show.json?topic_id=TOPIC_ID&page=1" \
  -H "User-Agent: agent-reach/fast-router"
```

## 多平台调研

按问题选择社区和原始来源。证据足以回答时停止。某个平台受阻时说明缺口，并继续其他独立来源。
