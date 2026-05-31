# OpenClaw Agent 与 Skill 开发公开资料集

这个仓库是 5 篇 OpenClaw / AI Agent / Skill 开发博客的配套资料库，面向公开读者独立阅读。

仓库内容包括：

- `blogs/`：5 篇可公开发布的长文
- `examples/`：文中提到的示例 Skill 与早报项目代码
- `docs/`：公开参考资料、学习路线和检查清单
- `covers/`：5 篇博客封面图生成提示词

## 推荐阅读顺序

1. [从“会聊天”到“会干活”：OpenClaw 与 AI Agent 全景入门](blogs/01-从聊天机器人到可执行AI：OpenClaw与AIAgent全景科普.md)
2. [OpenClaw 架构落地指南：部署、渠道集成与安全边界全解](blogs/02-OpenClaw架构、部署、安全与渠道集成全解.md)
3. [OpenClaw Skill 开发方法论：从 weather-bit 到 qrcode-gen](blogs/03-Skill机制与开发方法论：从weather-bit到qrcode-gen.md)
4. [拆解 tmtpost-news-daily：一个 OpenClaw 每日早报 Skill 如何落地](blogs/04-实战拆解tmtpost-news-daily：一个每日早报Skill如何落地.md)
5. [OpenClaw 从学习到落地：企业路线图、个人学习路径与项目复盘](blogs/05-OpenClaw企业落地路线图、学习路线与项目复盘.md)

## 示例项目

- [weather-bit](examples/weather-bit)：最小天气查询 Skill 示例
- [qrcode-gen](examples/qrcode-gen)：文本/网址生成二维码 Skill 示例
- [tmtpost-news-daily](examples/tmtpost-news-daily)：每日早报自动化 Skill 示例，包含配置、爬虫、Markdown 生成、飞书卡片推送和测试

## 安全说明

公开仓库中不包含任何私有文件、视频素材或真实 Webhook/API Key。

`examples/tmtpost-news-daily/config.yaml` 中的 `feishu.webhook_url` 已置空。实际使用时请在本地私有配置中填写自己的 Webhook，避免把密钥提交到 GitHub。

## 参考资料

见 [docs/reference-links.md](docs/reference-links.md)。
