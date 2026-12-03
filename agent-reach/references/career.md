# 职场招聘

## LinkedIn 与职位

先用当前环境的原生 web search 查询公开资料：

```text
site:linkedin.com/in "AI engineer" "Shanghai"
site:linkedin.com/jobs "software engineer" "remote"
site:linkedin.com/company "company name"
```

需要完整个人资料、公司页、职位页或登录态可见内容时，遵守共享浏览器规则和 `browseros-neo`，使用已有授权会话。
OpenCLI 等浏览器驱动工具仅在连接符合当次浏览器选择、真实可用且适合当前任务时使用。

如果当前环境已经配置且近期真实请求健康，可把 LinkedIn MCP 当补充；首次请求最多等 8 秒。失败后在当前
task 中缓存 30 分钟，不因为职业调研而修复 MCP。

只读取公开或当前账号有权查看的内容。连接、申请、私信、关注等写操作需要用户另行明确授权。
