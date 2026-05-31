# 钛媒体早报（tmtpost-news-daily）技术方案

---

## 1. 项目概述

本技能为 OpenClaw Skill，运行于 Python 环境。通过 Playwright 浏览器自动化抓取钛媒体「金融」和「AGI」两个分类下的热门文章，生成 Markdown 早报文档，并通过飞书机器人 Webhook 推送交互式卡片通知。每日 08:00 由 OpenClaw Cron 定时触发。

---

## 2. 文件结构

```
tmtpost-news-daily/
├── SKILL.md                          # Skill 元数据与入口说明
├── requirements.txt                   # Python 依赖声明
├── config.yaml                       # 技能配置文件
├── main.py                           # 入口脚本（流程编排）
│
├── docs/
│   ├── tmtpost-news-daily-requirements.md   # 需求文档
│   └── tmtpost-news-daily-technical-design.md # 本文档
│
├── scripts/
│   ├── run.py                        # 供 Cron 调用的启动脚本（兼容 Windows）
│   └── setup.bat                     # Windows 环境初始化脚本
│
├── src/
│   ├── __init__.py
│   │
│   ├── config.py                     # 配置加载模块
│   │       └── load_config()        # 读取 config.yaml
│   │
│   ├── crawler/
│   │   ├── __init__.py
│   │   ├── base.py                   # 爬虫基类
│   │   ├── playwright_crawler.py     # Playwright 模式爬虫
│   │   └── requests_crawler.py       # requests 降级模式爬虫
│   │
│   ├── generator/
│   │   ├── __init__.py
│   │   └── markdown_builder.py       # Markdown 文档生成器
│   │
│   └── notifier/
│       ├── __init__.py
│       └── feishu_card.py            # 飞书卡片消息构建与推送
│
└── output/                           # 早报输出目录（由脚本自动创建）
    └── tmtpost-daily-YYYY-MM-DD.md
```

---

## 3. 核心模块概述

### 3.1 配置模块（src/config.py）

负责从 `config.yaml` 加载所有运行时参数，包括：

- 分类列表与对应 URL
- 每分类文章抓取数量上限
- 早报输出目录
- 飞书 Webhook 地址
- 重试次数等

**对外接口：**
- `load_config() -> dict`：返回完整配置字典

---

### 3.2 爬虫模块（src/crawler/）

#### 3.2.1 基类（base.py）

定义爬虫抽象接口，统一数据输出格式：

- `Crawler.fetch(category: str, url: str, limit: int) -> List[Article]`

#### 3.2.2 Playwright 爬虫（playwright_crawler.py）

**主要职责：**
- 启动无头 Chromium 浏览器
- 访问钛媒体分类页面
- 等待动态内容渲染完成后提取文章列表
- 解析每篇文章的标题、URL、简介

**Article 数据结构：**
```python
@dataclass
class Article:
    title: str       # 文章标题
    url: str         # 文章链接
    intro: str       # 简介（前100字）
    category: str    # 所属分类
```

#### 3.2.3 Requests 降级爬虫（requests_crawler.py）

**触发条件：** Playwright 模式失败时自动降级

**职责：** 使用 `requests` + `BeautifulSoup` 抓取静态 HTML，解析逻辑与 Playwright 模式保持一致。

---

### 3.3 文档生成模块（src/generator/markdown_builder.py）

**主要职责：**
- 接收爬虫返回的文章列表
- 按分类组织内容，渲染为 Markdown 格式
- 将文件写入 `output/tmtpost-daily-{date}.md`

**输出格式参考：**
```markdown
# 钛媒体早报 | 2026年04月29日

## 金融

- [文章标题](URL)
  文章简介（正文前100字）

## AGI

...
```

---

### 3.4 通知模块（src/notifier/feishu_card.py）

**主要职责：**
- 构建飞书交互式卡片 JSON 结构（Header + Elements）
- 调用飞书 Webhook API 发送卡片
- 实现重试逻辑（默认最多 3 次）

**卡片内容规则：**
- 标题：`钛媒体早报 | {日期}`
- 副标题：`今日共 N 篇`
- 展示前 3 篇文章（标题带链接 + 简介）
- 底部附完整早报本地路径

---

### 3.5 入口脚本（main.py）

流程编排核心，按顺序调用各模块：

```
main.py
  │
  ├── load_config()          加载配置
  │
  ├── fetch_all_categories() 遍历各分类抓取文章
  │     └── Crawler.fetch()  Playwright 或 requests
  │
  ├── build_markdown()       生成 Markdown 早报文件
  │     └── MarkdownBuilder.build()
  │
  └── send_feishu_card()     推送飞书卡片
        └── FeishuCardNotifier.notify()
```

---

## 4. 定时任务配置

通过 OpenClaw Cron 工具注册定时任务：

| 配置项 | 值 |
| ------ | --- |
| 任务名称 | `tmtpost-news-daily` |
| 执行时间 | `0 8 * * *`（每天 08:00） |
| 时区 | `Asia/Shanghai` |
| 执行命令 | `python {skill_path}/scripts/run.py` |
| sessionTarget | `isolated` |

---

## 5. 配置项说明（config.yaml）

```yaml
# 分类配置
categories:
  - name: "金融"
    url: "https://www.tmtpost.com/column/3882486"
  - name: "AGI"
    url: "https://www.tmtpost.com/tag/topic/299106"

# 抓取配置
crawler:
  max_articles_per_category: 20    # 每分类最多文章数
  playwright_timeout: 30000        # Playwright 超时（毫秒）

# 输出配置
output:
  directory: "./output"
  filename_template: "tmtpost-daily-{date}.md"

# 飞书通知配置
feishu:
  webhook_url: ""                   # 必填，Webhook 地址
  retry_count: 3                   # 推送重试次数
  top_articles_in_card: 3         # 卡片内展示文章数量

# 定时配置
schedule:
  cron: "0 8 * * *"
  timezone: "Asia/Shanghai"
```

---

## 6. 依赖说明（requirements.txt）

```
playwright>=1.40.0          # 浏览器自动化
beautifulsoup4>=4.12.0     # HTML 解析（降级模式）
requests>=2.31.0            # HTTP 请求（降级模式）
pyyaml>=6.0                # 配置文件解析
lark-oapi>=1.0.0           # 飞书卡片消息构建（可选，纯 HTTP 也可）
```

> **注意**：首次部署需运行 `playwright install chromium` 安装浏览器内核。

---

## 7. 错误处理策略

| 场景 | 处理方式 |
|------|----------|
| Playwright 启动失败 | 自动降级到 requests 模式 |
| requests 模式也失败 | 该分类返回空列表，不阻塞其他分类 |
| 单篇文章解析异常 | 跳过该条，记录日志，继续处理 |
| Markdown 文件写入失败 | 记录日志，终止推送流程 |
| 飞书 Webhook 推送失败 | 最多重试 3 次，失败则记录日志后正常退出 |

---

## 8. 部署检查清单

- [ ] Python 3.10+ 环境
- [ ] 安装依赖：`pip install -r requirements.txt`
- [ ] 安装 Playwright 浏览器：`playwright install chromium`
- [ ] 配置 `config.yaml` 中的 Webhook 地址
- [ ] 确认 `config.yaml` 中分类 URL 正确
- [ ] 通过 OpenClaw Cron 注册每日 08:00 定时任务
- [ ] 本地手动运行一次 `python scripts/run.py` 验证流程
