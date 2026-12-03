# 视频与播客

## YouTube

元数据、搜索和字幕优先 `yt-dlp`：

```bash
yt-dlp --socket-timeout 8 --dump-json "URL"
yt-dlp --socket-timeout 8 --dump-json "ytsearch5:query"
yt-dlp --socket-timeout 8 --write-sub --write-auto-sub \
  --sub-lang "zh-Hans,zh,en" --skip-download -o "/tmp/%(id)s" "URL"
```

需要评论或已登录内容时使用 BrowserOS neo。无可用字幕且任务要求转写时使用 Linkget。

## B站

若本机的 `bili` 可用，先匿名查搜索结果或视频信息。评论、登录后可见内容和页面字幕走 BrowserOS neo：

```bash
bili search "query" --type video -n 5
bili video BVxxx
```

不要用 yt-dlp 作为 B站默认读取器。无字幕时可从合法可访问的音频来源转写。

## 小宇宙播客

已有本地工具且近期可用时：

```bash
~/.agent-reach/tools/xiaoyuzhou/transcribe.sh --polish \
  "https://www.xiaoyuzhoufm.com/episode/EPISODE_ID"
```

工具不存在或 8 秒内没有开始有效工作时，改用 BrowserOS neo 获取单集信息；不要在调研任务里安装整套转写环境。

## 停止规则

视频检索先看标题、简介、发布时间、作者和互动，再只转写真正关键且无字幕的内容。连续 2 个视频没有增加
新信息时停止，避免把“收集更多视频”误当成“获得更多证据”。
