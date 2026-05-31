# tmtpost-news-daily

每日自动抓取钛媒体「金融」和「AGI」分类下的热门文章，生成 Markdown 早报，并通过飞书机器人 Webhook 推送交互式卡片通知。

## 文件结构

```
tmtpost-news-daily/
├── SKILL.md                # 本文件
├── requirements.txt        # Python 依赖
├── config.yaml             # 运行时配置
├── main.py                 # 入口脚本
├── scripts/
│   ├── run.py              # Cron 启动脚本
│   └── setup.bat           # Windows 初始化脚本
├── src/
│   ├── config.py           # 配置加载
│   ├── crawler/
│   │   ├── base.py         # 文章数据模型
│   │   ├── playwright_crawler.py  # Playwright 爬虫
│   │   └── requests_crawler.py   # requests 降级爬虫
│   ├── generator/
│   │   └── markdown_builder.py   # Markdown 生成器
│   └── notifier/
│       └── feishu_card.py        # 飞书卡片推送
├── tests/                  # 单元测试
└── output/                  # 早报输出目录
```

## 快速开始

### 1. 初始化环境

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

### 2. 配置

编辑 `config.yaml`：

- 设置 `feishu.webhook_url` 为你的飞书机器人 Webhook 地址
- 确认 `categories` 中的分类 URL 正确

### 3. 手动运行

```bash
python main.py
```

## 定时任务

通过 OpenClaw Cron 注册每日 08:00 自动执行：

```bash
openclaw cron add \
  --name tmtpost-news-daily \
  --schedule "0 8 * * *" \
  --tz Asia/Shanghai \
  --payload.kind agentTurn \
  --payload.message "python {skill_path}/scripts/run.py" \
  --sessionTarget isolated
```

## 依赖

- Python 3.10+
- playwright >= 1.40.0
- beautifulsoup4 >= 4.12.0
- requests >= 2.31.0
- pyyaml >= 6.0