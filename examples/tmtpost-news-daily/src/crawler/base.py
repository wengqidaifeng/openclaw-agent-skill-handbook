"""
爬虫基类模块（src/crawler/base.py）

功能说明：
    定义文章数据模型 Article 和爬虫抽象接口 BaseCrawler。
    所有具体爬虫实现（PlaywrightCrawler、RequestsCrawler）必须继承 BaseCrawler，
    并实现 fetch() 方法，保证数据输出格式一致性。

数据模型：
    Article: 文章数据容器，包含 title、url、intro、category 四个字段。

抽象接口：
    BaseCrawler.fetch(category: str, url: str, limit: int) -> List[Article]
        抓取指定分类下的文章列表，返回 Article 列表。
        若抓取失败，应返回空列表（而非抛出异常），以保证其他分类不受影响。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List


@dataclass
class Article:
    """
    文章数据模型。

    Attributes:
        title: 文章标题，不允许为空
        url: 文章详情页 URL，必须是有效 URL 格式
        intro: 文章简介，固定截取正文前 100 字（不足则不截断）
        category: 所属分类名称（如"金融"、"AGI"）
    """
    title: str
    url: str
    intro: str = ""
    category: str = ""

    def __post_init__(self):
        """
        数据校验：标题和 URL 不允许为空。
        空值情况下该条文章标记为无效，跳过处理。
        """
        if not self.title or not self.title.strip():
            self.title = ""
        if not self.url or not self.url.strip():
            self.url = ""

    @property
    def is_valid(self) -> bool:
        """判断这条文章数据是否完整有效（标题和 URL 均不为空）。"""
        return bool(self.title and self.url)

    def truncate_intro(self, max_chars: int = 100) -> str:
        """
        将简介截断至指定最大字符数。

        Args:
            max_chars: 最大字符数，默认 100

        Returns:
            str: 截断后的简介，若不足则返回原文本
        """
        if len(self.intro) <= max_chars:
            return self.intro
        return self.intro[:max_chars]


class BaseCrawler(ABC):
    """
    爬虫抽象基类。

    所有具体爬虫必须实现 fetch() 方法，接收分类名称、URL 和数量上限，
    返回 Article 列表。抓取失败时应返回空列表，不抛出异常。

    Example:
        >>> crawler = PlaywrightCrawler(config)
        >>> articles = crawler.fetch("金融", "https://www.tmtpost.com/column/3882486", limit=20)
        >>> for article in articles:
        ...     print(article.title, article.url)
    """

    def __init__(self, config: dict):
        """
        初始化爬虫实例。

        Args:
            config: 完整的配置字典（来自 load_config()）
        """
        self.config = config
        # 从配置中获取每分类文章上限
        self.max_articles = config.get("crawler", {}).get(
            "max_articles_per_category", 20
        )

    @abstractmethod
    def fetch(self, category: str, url: str, limit: int) -> List[Article]:
        """
        抓取指定分类下的文章列表。

        Args:
            category: 分类名称（如"金融"、"AGI"），用于填充 Article.category 字段
            url: 分类页面的完整 URL
            limit: 每分类最多返回的文章数量上限

        Returns:
            List[Article]: 文章列表，若抓取失败则返回空列表 []
        """
        ...