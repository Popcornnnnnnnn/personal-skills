# Personal skills

[English](README.md) · **简体中文**

面向编程智能体的个人工作方法与可复用工作流集合（[MIT 许可证](LICENSE)）。
默认行为体现了明确的个人偏好——网页任务优先使用 BrowserOS neo、紧凑的桌面端 UI、显式人工授权以及回读校验确认完成——同时用户当前请求与项目规则始终具有最高优先级。

```mermaid
flowchart LR
    A["公开技能包 (SKILL.md + scripts/)"] --> C["智能体执行 (项目规则优先)"]
    B["本地私有配置 (~/.config/personal-skills/profiles/)"] -->|"按需加载"| C
```

## 技能列表（24 个技能包）

| 技能 | 方法 |
| --- | --- |
| `agent-auth` | 在三级安全护栏下自动处理短信/邮件验证码、桌面端微信快捷登录、钥匙串 TOTP 及 Chrome 到 iPhone 的扫码登录 |
| `agent-browser` | 选择直接读取或使用 Neo；保持登录态与任务标签页边界 |
| `council` | 按需获取独立意见，提供可选评分与可用性指南；评审里有值得调侃的发现时，结尾可附个短笑话 |
| `delivery` | 选择直接推送或通过 PR 交付，并完成验证、处理评审发现与结果核验 |
| `doubao-search` | 查询飞书企业知识并标注来源核验情况 |
| `english-learning` | 讲解关联词汇并将每日英语复习归档到 Notion |
| `favorites-engine` | 面向每日收藏处理的高速确定性插件/CLI/MCP 引擎：SQLite WAL 账本、零 LLM 空列表快通道、BrowserOS neo 持久助手、4fps Apple Vision OCR 与 Notion REST 直写回读 |
| `google-flow` | 通过 BrowserOS neo 驱动 Google Flow 与 Google Flow Music，并校验登录、额度、下载及本地深度图预处理结果 |
| `iphone-wireless` | 通过 `iphone-wireless`、本地 Appium 与 `wdio-mcp` 无线控制真机 iPhone |
| `learn` | 默认通过轻量 diff 提案将经验教训沉淀为规则、技能或笔记，并支持按需开启深度证据复盘 |
| `linkget` | 查看已安装的 Linkget 命令行帮助来选择命令，核验结果并反馈反复出现的问题 |
| `mac-app-replacement` | 替换应用并核验已确认废弃副本的清理情况 |
| `notes` | 保留完整的规范源文章与人工判断 |
| `notion-trash` | 保护选定的移入回收站/恢复操作并核验结果 |
| `notion-writing` | 编写结构清晰的文档，同时保留原页面身份、内容与状态 |
| `project-audit` | 对整个项目进行缺陷审计并提出有证据支撑的修复方案 |
| `saved-content-review` | 记录来源覆盖率和已核验归档，支持配置收集时间及仅归档的 TikTok 收藏处理 |
| `shop-search` | 通过 `shop-research-mcp` 与 BrowserOS neo 并行搜索京东、淘宝/天猫、闲鱼与什么值得买，并支持头部商品 SKU 核验 |
| `social-publish` | 准备如实的各平台发布物料与发布前 Notion 审核门控 |
| `telegram-digest` | 通过 `tdl` 只读导出 Telegram 群组/频道消息与图片截图，用于提炼带引用的要点摘要 |
| `voice-memo-notion` | 保留语音转录证据并核验已保存的录音笔记 |
| `walkthrough-video` | 使用神经网络 TTS、预览校验与单层字幕渲染 1080p 旁白演示视频 |
| `website-study` | 在电脑和手机上从首次打开开始验证完整体验、键盘和触控操作以及音频播放与混音，一次交付经过验证的版本，并按需迭代至指定的 Council 评分 |
| `x-search` | 通过已配置的 SocialData 账号搜索公开 X 帖子 |

## 安装与使用

- **按需安装：** 每个目录都是一个独立的技能包（`SKILL.md` + 可选的 `scripts/` 或资源）。安装技能不会自动安装外部 CLI、登录账号或启用定时任务。
- **共享交付默认规则：** 安装 `delivery`，并在你使用的编程智能体的全局规则中指向它（`AGENTS.md` 或等效文件），避免重复复制规则。
- **保留宿主清单：** 复制技能包时请保留 `SKILL.md` 的 frontmatter（包括 `disable-model-invocation`）以及 `agents/openai.yaml`。
- **将私有数据留在 Git 之外：** 将本地目标路径、Notion ID 与适配器配置保存在 `~/.config/personal-skills/` 中。各技能依赖与 `settings.json` 详见 [docs/SETUP.md](docs/SETUP.md)。

## 维护与校验

```sh
python3 tools/check_release.py
```

- 本地权威技能保持软链接状态（`~/.cc-switch/skills/<skill>` → 本仓库检出目录），在通过发布与隐私检查后直接同步至 GitHub。
- 离线单元测试覆盖 `tests/`、`english-learning/tests/`、`google-flow/scripts/`、`social-publish/tests/` 与 `saved-content-review/scripts/`（这些测试不覆盖需要实时认证的线上服务）。
