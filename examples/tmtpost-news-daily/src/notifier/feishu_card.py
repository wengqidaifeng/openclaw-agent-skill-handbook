"""
飞书卡片消息构建与推送（src/notifier/feishu_card.py）

功能说明：
    构建飞书交互式卡片（Interactive Card）JSON 结构，
    通过 Webhook URL 发送卡片消息。支持重试机制。

卡片内容规则：
    - Header 标题：钛媒体早报 | {日期}
    - Header 副标题：今日共 N 篇
    - Elements：展示前 N 篇文章（标题带链接 + 简介）
    - 底部：附完整早报本地路径

飞书卡片文档：
    https://open.feishu.cn/document/ukTMukTMukTM/ucTM5YGL0QjL2QDN

依赖：
    - requests>=2.31.0（直接使用，不依赖 lark-oapi）

错误处理：
    - Webhook URL 未配置：静默跳过，不推送
    - 推送失败：最多重试 N 次，失败后记录日志，正常退出
"""

import logging
import time
from typing import List, Optional
from datetime import date

import requests

from src.crawler.base import Article


logger = logging.getLogger("[tmtpost-news-daily][FeishuCardNotifier]")


class FeishuCardNotifier:
    """
    飞书交互式卡片通知器。

    负责构建卡片 JSON 结构并通过 Webhook 发送。
    """

    def __init__(self, config: dict):
        """
        初始化飞书通知器。

        Args:
            config: 完整的配置字典（来自 load_config()）
        """
        self.config = config
        feishu_config = config.get("feishu", {})

        # Webhook 地址（必填，否则跳过推送）
        self.webhook_url = feishu_config.get("webhook_url", "")
        # 最大重试次数
        self.retry_count = feishu_config.get("retry_count", 3)
        # 重试间隔（秒）
        self.retry_delay = feishu_config.get("retry_delay", 2)
        # 卡片内展示的前 N 篇文章
        self.top_articles_count = feishu_config.get("top_articles_in_card", 3)

    @property
    def is_configured(self) -> bool:
        """判断 Webhook URL 是否已配置。"""
        return bool(self.webhook_url and self.webhook_url.strip())

    def notify(
        self,
        articles: List[Article],
        output_date: Optional[date] = None,
        report_filepath: str = "",
    ) -> bool:
        """
        发送飞书卡片通知。

        若 Webhook URL 未配置，则跳过推送并返回 False。
        推送失败时按配置次数重试，最终失败返回 False。

        Args:
            articles: 文章列表（全部文章，用于统计总数）
            output_date: 早报日期，默认为当天
            report_filepath: 完整早报文件的本地路径

        Returns:
            bool: 推送成功返回 True，失败或跳过返回 False
        """
        if not self.is_configured:
            logger.warning("Webhook URL 未配置，跳过飞书卡片推送")
            return False

        if output_date is None:
            output_date = date.today()

        # 构建卡片 JSON
        card = self._build_card(articles, output_date, report_filepath)

        # 发送请求（带重试）
        return self._send_with_retry(card)

    def _build_card(
        self,
        articles: List[Article],
        output_date: date,
        report_filepath: str,
    ) -> dict:
        """
        构建飞书交互式卡片 JSON 结构。

        卡片结构：
        {
            msg_type: "interactive",
            card: {
                header: { title: { tag: "plain_text", ... }, subtitle: { tag: "plain_text", ... } },
                elements: [ { tag: "div", ... }, ... ]
            }
        }

        Args:
            articles: 全部文章列表
            output_date: 早报日期
            report_filepath: 早报文件路径

        Returns:
            dict: 卡片消息 JSON 对象
        """
        date_str = f"{output_date.year}年{output_date.month}月{output_date.day}日"
        total_count = len(articles)

        # 取前 N 条展示
        top_articles = articles[: self.top_articles_count] if articles else []

        # 构建 Header
        header = {
            "title": {
                "tag": "plain_text",
                "content": f"钛媒体早报 | {date_str}",
            },
            "subtitle": {
                "tag": "plain_text",
                "content": f"今日共 {total_count} 篇",
            },
        }

        # 构建 Elements
        elements = []

        if not top_articles:
            # 无文章时显示提示
            elements.append(
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": "今日暂无热门文章",
                    },
                }
            )
        else:
            for article in top_articles:
                # 单条文章：标题（可点击）+ 简介
                article_content = self._format_article_element(article)
                elements.append(
                    {
                        "tag": "div",
                        "text": {
                            "tag": "lark_md",
                            "content": article_content,
                        },
                    }
                )

        # 分割线
        elements.append({"tag": "hr"})

        # 底部：完整早报路径
        if report_filepath:
            elements.append(
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": f"📄 完整早报：{report_filepath}",
                    },
                }
            )

        card = {
            "msg_type": "interactive",
            "card": {
                "header": {
                    "title": {
                        "tag": "plain_text",
                        "content": f"钛媒体早报 | {date_str}",
                        "text_align": "center",
                    },
                    "subtitle": {
                        "tag": "plain_text",
                        "content": f"今日共 {total_count} 篇",
                        "text_align": "center",
                    },
                    "template": "blue",
                },
                "elements": elements,
            },
        }

        return card

    def _format_article_element(self, article: Article) -> str:
        """
        格式化单条文章为 lark_md 文本。

        格式：「文章标题」+ 简介（换行）

        Args:
            article: 文章对象

        Returns:
            str: 格式化后的 lark_md 文本
        """
        title = article.title or "无标题"
        url = article.url or "#"
        intro = article.truncate_intro(100) if article.intro else ""

        # 构建可点击的标题链接
        content = f"• [{title}]({url})"
        if intro:
            content += f"\n  {intro}"

        return content

    def _send_with_retry(self, card: dict) -> bool:
        """
        通过 Webhook 发送卡片消息，带重试机制。

        Args:
            card: 卡片 JSON 对象

        Returns:
            bool: 成功返回 True，失败返回 False
        """
        if not self.webhook_url:
            return False

        for attempt in range(1, self.retry_count + 1):
            try:
                response = requests.post(
                    self.webhook_url,
                    json=card,
                    timeout=10,
                    headers={"Content-Type": "application/json"},
                )

                result = response.json()

                if response.status_code == 200 and result.get("code") == 0:
                    logger.info(f"飞书卡片推送成功")
                    return True
                else:
                    logger.warning(
                        f"飞书卡片推送失败（第 {attempt} 次尝试）: "
                        f"code={result.get('code')}, msg={result.get('msg')}"
                    )

            except requests.exceptions.Timeout:
                logger.warning(f"飞书卡片推送超时（第 {attempt} 次尝试）")
            except requests.exceptions.RequestException as e:
                logger.warning(f"飞书卡片推送请求异常（第 {attempt} 次尝试）: {e}")
            except Exception as e:
                logger.error(f"飞书卡片推送未知异常（第 {attempt} 次尝试）: {e}")

            # 重试前等待
            if attempt < self.retry_count:
                time.sleep(self.retry_delay)

        logger.error(f"飞书卡片推送最终失败，已重试 {self.retry_count} 次")
        return False