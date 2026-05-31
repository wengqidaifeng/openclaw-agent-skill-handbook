"""
Requests 降级模式爬虫（src/crawler/requests_crawler.py）

功能说明：
    当 Playwright 模式失败时，自动降级到 requests 模式。
    使用 requests + BeautifulSoup 抓取静态 HTML，解析逻辑与 Playwright 模式保持一致。

适用场景：
    - Playwright 浏览器启动失败
    - 目标环境无 Chromium 浏览器支持
    - 网络限制导致 Playwright 无法访问

依赖：
    - requests>=2.31.0
    - beautifulsoup4>=4.12.0

错误处理：
    - 请求超时：记录日志，返回空列表
    - HTTP 错误状态码：返回空列表
    - 解析异常：返回空列表，该分类不影响其他分类
"""

import logging
import re
from typing import List, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from bs4.element import Tag

from src.crawler.base import BaseCrawler, Article


logger = logging.getLogger("[tmtpost-news-daily][RequestsCrawler]")


class RequestsCrawler(BaseCrawler):
    """
    requests 降级模式爬虫。

    通过 HTTP 请求抓取静态页面，使用 BeautifulSoup 解析文章列表。
    适用于无法使用 Playwright 的环境。
    """

    def __init__(self, config: dict):
        """
        初始化 requests 爬虫。

        Args:
            config: 完整的配置字典
        """
        super().__init__(config)
        self.session = requests.Session()
        # 设置默认请求头，模拟浏览器访问
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        })

    def fetch(self, category: str, url: str, limit: int) -> List[Article]:
        """
        抓取指定分类下的文章列表。

        Args:
            category: 分类名称
            url: 分类页面 URL
            limit: 最大文章数量

        Returns:
            List[Article]: 文章列表，失败时返回空列表
        """
        articles: List[Article] = []

        try:
            logger.info(f"正在请求（requests 模式）: {url}")

            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            response.encoding = response.apparent_encoding or "utf-8"

            soup = BeautifulSoup(response.text, "html.parser")

            # 解析文章列表
            articles = self._parse_articles(soup, category, limit)

            logger.info(f"成功抓取 {len(articles)} 篇文章 [{category}]")

        except requests.exceptions.Timeout:
            logger.warning(f"请求超时 [{category}]: {url}")
        except requests.exceptions.HTTPError as e:
            logger.warning(f"HTTP 错误 [{category}]: {e}")
        except requests.exceptions.RequestException as e:
            logger.error(f"请求异常 [{category}]: {e}")
        except Exception as e:
            logger.error(f"解析异常 [{category}]: {e}")

        return articles

    def _parse_articles(self, soup: BeautifulSoup, category: str, limit: int) -> List[Article]:
        """
        解析页面中的文章列表。

        Args:
            soup: BeautifulSoup 对象（已解析的页面）
            category: 分类名称
            limit: 最大文章数量

        Returns:
            List[Article]: 文章列表
        """
        articles: List[Article] = []

        # 钛媒体文章列表使用 div.item 容器
        selectors = [
            "div.item",
            ".item",
        ]

        article_elements = None
        for selector in selectors:
            article_elements = soup.select(selector)
            if article_elements:
                logger.debug(f"使用选择器 '{selector}' 找到 {len(article_elements)} 个元素")
                break

        if not article_elements:
            logger.warning(f"页面中未找到文章元素 [{category}]")
            return []

        for element in article_elements:
            if len(articles) >= limit:
                break

            try:
                article = self._parse_single_article(element, category)
                if article and article.is_valid:
                    articles.append(article)
            except Exception as e:
                logger.debug(f"单条文章解析失败，跳过: {e}")
                continue

        return articles

    def _parse_single_article(self, element: Tag, category: str) -> Optional[Article]:
        """
        解析单个文章元素。

        Args:
            element: BeautifulSoup Tag 对象
            category: 分类名称

        Returns:
            Article: 文章对象，解析失败返回 None
        """
        try:
            # 查找所有 <a> 标签
            link_els = element.find_all("a")
            if not link_els:
                return None

            # 遍历所有链接，找到第一个指向文章详情页的链接
            # 文章 URL 格式: https://www.tmtpost.com/数字.html 或 /数字.html
            article_url = None
            title = None
            for link_el in link_els:
                href = link_el.get("href", "") or ""
                # 跳过用户页、话题页、标签页、栏目页
                if '/user/' in href or '/tag/topic/' in href or '/column/' in href:
                    continue
                # 文章详情页格式
                if re.match(r'^https?://[^/]+/\d+\.html$', href) or re.match(r'^/\d+\.html$', href):
                    article_url = href if href.startswith("http") else urljoin(
                        "https://www.tmtpost.com", href
                    )
                    title = link_el.get_text(strip=True)
                    if not title:
                        title = link_el.get("title") or ""
                    title = title.strip()
                    if title:
                        break

            if not article_url or not title:
                return None

            # 获取简介：从元素文本内容中提取（去掉标题后的部分）
            full_text = element.get_text(strip=True)
            intro = full_text.replace(title, "", 1).strip()
            # 去掉日期等无关内容
            intro = re.sub(r'\d{1,2}月\d{1,2}日[\d.:]*[°C]*\s*$', '', intro).strip()
            intro = re.sub(r'\d{1,2}月\d{1,2}日\s*$', '', intro).strip()
            # 截取前 100 字
            if len(intro) > 100:
                intro = intro[:100]

            return Article(
                title=title,
                url=article_url,
                intro=intro,
                category=category,
            )

        except Exception as e:
            logger.debug(f"文章元素解析异常: {e}")
            return None
