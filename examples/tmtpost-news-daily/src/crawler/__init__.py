"""
爬虫模块初始化（src/crawler/__init__.py）

导出：
    - Article: 文章数据模型
    - BaseCrawler: 爬虫抽象基类
    - PlaywrightCrawler: Playwright 模式爬虫
    - RequestsCrawler: requests 降级模式爬虫
    - create_crawler: 工厂函数，根据配置自动选择爬虫类型
"""

from src.crawler.base import BaseCrawler, Article
from src.crawler.playwright_crawler import PlaywrightCrawler
from src.crawler.requests_crawler import RequestsCrawler


def create_crawler(config: dict, fallback: bool = False) -> BaseCrawler:
    """
    爬虫工厂函数。

    根据配置和 fallback 参数自动选择合适的爬虫实现。
    默认优先使用 PlaywrightCrawler；若 fallback=True，则使用 RequestsCrawler。

    Args:
        config: load_config() 返回的完整配置字典
        fallback: 若为 True，强制使用 requests 降级模式（用于 Playwright 失败后的重试）

    Returns:
        BaseCrawler: 爬虫实例
    """
    if fallback:
        return RequestsCrawler(config)

    # 优先使用 Playwright
    return PlaywrightCrawler(config)


__all__ = [
    "Article",
    "BaseCrawler",
    "PlaywrightCrawler",
    "RequestsCrawler",
    "create_crawler",
]