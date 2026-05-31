"""
Playwright 模式爬虫（src/crawler/playwright_crawler.py）

功能说明：
    使用 Playwright 启动无头 Chromium 浏览器，访问钛媒体分类页面，
    等待动态内容渲染完成后提取文章列表（标题、URL、简介）。

工作原理：
    1. 启动 Chromium（无头模式，隐藏自动化特征）
    2. 访问分类页面 URL
    3. 等待 JavaScript 渲染完成（固定等待 3 秒）
    4. 滚动页面以触发懒加载，获取更多文章
    5. 解析每篇文章的标题、链接、简介
    6. 关闭浏览器

依赖：
    - playwright>=1.40.0
    - 需要提前运行 playwright install chromium 安装浏览器内核

错误处理：
    - 浏览器启动失败：抛出异常，由调用方决定是否降级到 requests 模式
    - 页面加载超时：记录日志，返回空列表
    - 单篇文章解析失败：跳过该条，继续处理
"""

import logging
import re
from typing import List, Optional
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright, Browser, Page

from src.crawler.base import BaseCrawler, Article


logger = logging.getLogger("[tmtpost-news-daily][PlaywrightCrawler]")


class PlaywrightCrawler(BaseCrawler):
    """
    Playwright 模式爬虫实现。

    通过 Playwright 控制 Chromium 浏览器抓取动态渲染页面。
    默认隐藏自动化控制特征，降低被检测为爬虫的概率。
    """

    def __init__(self, config: dict):
        """
        初始化 Playwright 爬虫。

        Args:
            config: 完整的配置字典
        """
        super().__init__(config)
        # 从配置中获取超时时间（毫秒）
        self.page_timeout = config.get("crawler", {}).get("playwright_timeout", 30000)
        # Playwright 浏览器实例（仅在 fetch 时生命周期管理）
        self._browser: Optional[Browser] = None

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
            with sync_playwright() as p:
                # 启动 Chromium（无头模式，隐藏自动化特征）
                self._browser = p.chromium.launch(
                    headless=True,
                    args=[
                        "--disable-blink-features=AutomationControlled",
                        "--disable-dev-shm-usage",
                        "--no-sandbox",
                        "--disable-setuid-sandbox",
                        "--disable-blink-features=AutomationControlled",
                    ]
                )

                # 创建新页面上下文（隔离 cookie）
                context = self._browser.new_context(
                    viewport={"width": 1280, "height": 800},
                    user_agent=(
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0.0.0 Safari/537.36"
                    ),
                )
                page = context.new_page()

                logger.info(f"正在访问: {url}")

                # 访问目标页面，等待 load 事件
                response = page.goto(url, timeout=self.page_timeout, wait_until="load")

                if response is None or response.status >= 400:
                    logger.warning(f"页面访问失败，状态码: {response.status if response else 'None'}")
                    return []

                # 等待 JavaScript 渲染内容（固定 5 秒，动态页面需要更长时间）
                page.wait_for_timeout(5000)

                # 滚动页面以触发懒加载（钛媒体使用无限滚动）
                self._scroll_to_load_more(page, max_scrolls=5)

                # 提取文章数据
                articles = self._parse_articles(page, category, limit)

                logger.info(f"成功抓取 {len(articles)} 篇文章 [{category}]")

                # 关闭浏览器
                context.close()
                self._browser.close()
                self._browser = None

        except Exception as e:
            logger.error(f"Playwright 抓取出错 [{category}]: {e}")
            if self._browser:
                try:
                    self._browser.close()
                except Exception:
                    pass
                self._browser = None

        return articles

    def _scroll_to_load_more(self, page: Page, max_scrolls: int = 3) -> None:
        """
        滚动页面以触发懒加载。

        钛媒体使用无限滚动机制，需要滚动才会加载更多文章。
        每次滚动后等待一小段时间让新内容渲染。

        Args:
            page: Playwright Page 对象
            max_scrolls: 最大滚动次数
        """
        for i in range(max_scrolls):
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(800)
            logger.debug(f"滚动第 {i+1}/{max_scrolls} 次")

    def _parse_articles(self, page: Page, category: str, limit: int) -> List[Article]:
        """
        解析页面中的文章列表。

        从已加载的页面 DOM 中提取文章数据。
        钛媒体文章容器使用 class="item"。

        Args:
            page: Playwright Page 对象
            category: 当前分类名称（用于 Article.category 字段）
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
            try:
                article_elements = page.query_selector_all(selector)
                if article_elements:
                    logger.debug(f"使用选择器 '{selector}' 找到 {len(article_elements)} 个元素")
                    break
            except Exception:
                continue

        if not article_elements:
            logger.warning(f"页面中未找到文章元素 [{category}]")
            return []

        # 解析每篇文章
        for element in article_elements:
            if len(articles) >= limit:
                break

            try:
                article = self._parse_single_article(element, category)
                if article and article.is_valid:
                    articles.append(article)
            except Exception as e:
                # 单条解析失败不影响整体，跳过该条
                logger.debug(f"单条文章解析失败，跳过: {e}")
                continue

        return articles

    def _parse_single_article(self, element, category: str) -> Optional[Article]:
        """
        解析单个文章元素。

        提取标题、URL、简介三个字段。
        钛媒体文章结构: div.item 内包含多个 <a>，第一个是文章主链接。

        Args:
            element: Playwright 元素对象
            category: 分类名称

        Returns:
            Article: 文章对象，若解析失败返回 None
        """
        try:
            # 查找所有链接
            link_els = element.query_selector_all("a")
            if not link_els:
                return None

            # 遍历所有链接，找到第一个指向文章详情页的链接
            # 文章 URL 格式: https://www.tmtpost.com/数字.html 或 /数字.html
            article_url = None
            title = None
            for link_el in link_els:
                href = link_el.get_attribute("href") or ""
                # 跳过用户页、话题页、标签页、栏目页
                if '/user/' in href or '/tag/topic/' in href or '/column/' in href:
                    continue
                # 文章详情页格式: https://www.tmtpost.com/数字.html 或 /数字.html
                if re.match(r'^https?://[^/]+/\d+\.html$', href) or re.match(r'^/\d+\.html$', href):
                    article_url = href if href.startswith("http") else urljoin(
                        "https://www.tmtpost.com", href
                    )
                    title = link_el.text_content() or ""
                    if not title.strip():
                        title = link_el.get_attribute("title") or ""
                    title = title.strip()
                    if title:
                        break

            if not article_url or not title:
                return None

            # 获取简介：从元素文本内容中提取（去掉标题后的部分）
            full_text = element.text_content() or ""
            intro = full_text.replace(title, "", 1).strip()
            # 去掉日期等无关内容（格式如 "4月28日 35.7°C" 或 "4月28日"）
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
