# Personal skills

[English](README.md) · **简体中文**

面向编程智能体的个人工作方法与可复用工作流集合（[MIT 许可证](LICENSE)）。
默认行为体现了明确的个人偏好——网页任务优先使用 Chrome、紧凑的桌面端 UI、显式人工授权以及回读校验确认完成——同时用户当前请求与项目规则始终具有最高优先级。

```mermaid
flowchart LR
    A["公开技能包 (SKILL.md + scripts/)"] --> C["智能体执行 (项目规则优先)"]
    B["本地私有配置 (~/.config/personal-skills/profiles/)"] -->|"按需加载"| C
```

## 让 AI Agent 帮你安装

不用手动拷贝目录和核对依赖——直接把下面这段话发给 **Claude Code、Codex、Cursor 或任意编程 Agent**，按需挑选并安装技能：

```text
查看 https://github.com/Popcornnnnnnnn/personal-skills 和 docs/SETUP.md。先问我需要安装哪些技能，只把选中的技能安装到我当前 Agent 的技能目录中（不要把 automation-skills 装进通用技能目录，保留 SKILL.md frontmatter），如有需要再帮我配置 ~/.config/personal-skills/ 下的本地私有配置。
```

## 技能列表

| 技能 | 方法 |
| --- | --- |
| `catch-up` | 还原原始目标，核实进展并重命名当前线程（包括手动标题）。确认过时则自动清理并 Settle，仍需推进则检查概念冲突并给出 15 秒简报 |
| `council` | 手动调用多模型独立评审，按本次指定的模型组队，缺少人数或模型信息时再询问。 |
| `delivery` | 选择直接推送或通过 PR 交付，并完成验证、处理评审发现、核验结果，按实际撰写内容的智能体运行环境和模型署名 |
| `full-send` | 说 `full send` 时触发，或由你的常驻规则设为默认；端到端自主完成实现、直接自证、独立评审、静默盯 CI 与安全门禁内交付/合并 |
| `google-flow` | 通过 Chrome 驱动 Google Flow 与 Google Flow Music，并校验登录、额度、下载及本地深度图预处理结果 |
| `iphone-wireless` | 通过 Appium 无线控制真机 iPhone，使用扁平会话参数，保留人工授权 |
| `learn` | 默认通过轻量 diff 提案将经验教训沉淀为规则、技能或笔记，并支持按需开启深度证据复盘 |
| `linkget` | 下载媒体、离线归档文章、处理本地文件 |
| `mac-app` | 替换应用并核验已确认废弃副本的清理情况 |
| `notion-writing` | 编写和归档 Notion 文档，并核验经授权的整页移入回收站或恢复操作 |
| `office-hours` | 动手写代码前的交互式需求与方案拷问（个人/外部产品/重构分流 + 4 档 Scope 开关 + 前提挑战 + 2–3 套备选方案 + 决策简报） |
| `personal-memory` | 在本人授权私聊中按主题查找个人记忆，保留出处和判断的不确定性 |
| `pixel-use` | 在独立副屏操作已配对的 Pixel 真机，核对输入和传输结果，完成后释放会话 |
| `read-sources` | 为网站、招聘平台、Notion 和微信选择读取工具，用 `read-sources doctor` 检查渠道状态 |
| `shop-search` | 通过 Chrome 或兼容的购物连接器搜索京东、淘宝/天猫、闲鱼与什么值得买，并支持头部商品 SKU 核验 |
| `social-publish` | 核实各渠道文案，在 Notion 中审阅后逐渠道确认发布权限 |
| `telegram-digest` | 通过 `tdl` 只读导出 Telegram 群组/频道消息与图片截图，用于提炼带引用的要点摘要 |
| `ui-vault` | 做前端与 UI 设计时按需调用本地 `ui-vault` CLI，检索站点 Design DNA 与零版权可运行交互配方 |
| `voice-memo-notion` | 保留语音转录证据并核验已保存的录音笔记 |
| `walkthrough-video` | 使用神经网络 TTS、预览校验与单层字幕渲染 1080p 旁白演示视频 |
| `whatsapp` | 仅显式调用触发的 WhatsApp 本地检索、摘要与受控发送工作流，基于 `wacli`（默认 `--read-only`） |
| `winlab` | 独占使用共享 Windows 真机运行可信测试，校验回传文件并清理本次目录 |
| `x-search` | 通过已配置的 SocialData 账号搜索公开 X 帖子 |

## 已停用的流程

[每日收藏处理](automation-skills/daily-favorites-processing/REFERENCE.md)仅保留为历史参考，不会自动触发。[Favorites Engine](favorites-engine/README.md) 工具仍可用于已授权的任务。

<details>
<summary><strong>手动安装与维护说明（供 Agent 或手动排查参考）</strong></summary>

## 安装与使用

- **按需安装：** 每个目录都是一个独立的技能包（`SKILL.md` + 可选的 `scripts/` 或资源）。安装技能不会自动安装外部 CLI、登录账号或启用定时任务。
- **共享交付默认规则：** 安装 `delivery`，并在你使用的编程智能体的全局规则中指向它（`AGENTS.md` 或等效文件），避免重复复制规则。
- **保留宿主清单：** 复制技能包时请保留 `SKILL.md` 的 frontmatter（包括 `disable-model-invocation`）以及 `agents/openai.yaml`。
- **将私有数据留在 Git 之外：** 将本地目标路径、Notion ID 与适配器配置保存在 `~/.config/personal-skills/` 中。各技能依赖与 `settings.json` 详见 [docs/SETUP.md](docs/SETUP.md)。

## 维护与校验

```sh
python3 tools/check_release.py
python3 tools/check_release.py --run-tests
```

- 用 `python3 tools/check_release.py --check-links --links-dir <目录>` 检查已安装的技能。每个选中的技能都应直接指向本仓库中的源码目录。
- `--run-tests` 会自动发现并运行仓库内全部离线单元测试套件（不覆盖需要实时认证的线上服务）。

</details>
