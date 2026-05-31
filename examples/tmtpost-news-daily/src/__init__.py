"""
tmtpost-news-daily Skill 入口模块

主要功能：
- 数据抓取：使用 Playwright 自动化抓取钛媒体「金融」和「AGI」分类下的热门文章
- 文档生成：将抓取结果渲染为 Markdown 格式早报
- 飞书推送：通过 Webhook 发送交互式卡片通知

使用方法：
    python main.py

作者：OpenClaw Agent
"""

__version__ = "1.0.0"