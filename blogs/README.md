# OpenClaw Agent 与 Skill 开发公开资料集

这组博客基于公开资料、官方文档、配套示例工程和实践复盘整理而成：

- OpenClaw 官方文档与能力说明
- Agent Skills、MCP、OWASP LLM Top 10、NIST AI RMF 等公开参考资料
- 本仓库整理的示例 Skill 与 `tmtpost-news-daily` 源码、配置、测试

推荐阅读顺序：

1. `01-从聊天机器人到可执行AI：OpenClaw与AIAgent全景科普.md`
   发布标题：从“会聊天”到“会干活”：OpenClaw 与 AI Agent 全景入门
2. `02-OpenClaw架构、部署、安全与渠道集成全解.md`
   发布标题：OpenClaw 架构落地指南：部署、渠道集成与安全边界全解
3. `03-Skill机制与开发方法论：从weather-bit到qrcode-gen.md`
   发布标题：OpenClaw Skill 开发方法论：从 weather-bit 到 qrcode-gen
4. `04-实战拆解tmtpost-news-daily：一个每日早报Skill如何落地.md`
   发布标题：拆解 tmtpost-news-daily：一个 OpenClaw 每日早报 Skill 如何落地
5. `05-OpenClaw企业落地路线图、学习路线与项目复盘.md`
   发布标题：OpenClaw 从学习到落地：企业路线图、个人学习路径与项目复盘

这五篇文章分别对应：

- 科普认知：什么是 OpenClaw，什么是 AI Agent，它和普通大模型聊天工具有什么本质差异
- 系统理解：OpenClaw 的架构、部署路径、安全边界，以及飞书/钉钉等渠道集成思路
- 开发方法：Skill 的目录规范、`SKILL.md` 写法、说明型 Skill 与脚本型 Skill 的协同方式
- 实战落地：以配套示例 `tmtpost-news-daily` 为例，完整拆解需求、设计、代码结构、调度和测试
- 路线复盘：从企业落地、个人学习路线和项目复盘三个角度，总结如何把 OpenClaw 从示例带到真实工作流

发布前增强：

- 每篇均补充了贴合主题的 Mermaid 图示或思维导图
- 每篇均整理了参考资料，便于公开发布时保留引用来源
- 标题已按公开博客风格优化，但文件名保留原始顺序，方便系列管理
