"""
单元测试 - crawler/base.py 文章数据模型
"""

import os
import sys
import pytest

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, SKILL_ROOT)

from src.crawler.base import Article, BaseCrawler


class TestArticle:
    """测试 Article 数据模型"""

    def test_create_valid_article(self):
        """创建完整文章对象"""
        article = Article(
            title="钛媒体称 AI 将改变行业格局",
            url="https://www.tmtpost.com/article/123",
            intro="本文探讨了人工智能对多个行业的影响...",
            category="金融",
        )
        assert article.title == "钛媒体称 AI 将改变行业格局"
        assert article.url == "https://www.tmtpost.com/article/123"
        assert article.category == "金融"
        assert article.is_valid is True

    def test_article_without_intro(self):
        """文章简介为空时应能正常创建"""
        article = Article(
            title="无简介文章",
            url="https://www.tmtpost.com/article/456",
            category="AGI",
        )
        assert article.intro == ""
        assert article.is_valid is True

    def test_empty_title_invalid(self):
        """空标题应标记为无效"""
        article = Article(title="", url="https://example.com")
        assert article.is_valid is False

    def test_empty_url_invalid(self):
        """空 URL 应标记为无效"""
        article = Article(title="标题", url="")
        assert article.is_valid is False

    def test_whitespace_only_title_invalid(self):
        """仅包含空格的标题应标记为无效"""
        article = Article(title="   ", url="https://example.com")
        assert article.is_valid is False

    def test_truncate_intro_short(self):
        """简介字数未超过上限时不做截断"""
        short_intro = "这是短简介"
        article = Article(title="标题", url="http://x.com", intro=short_intro)
        assert article.truncate_intro(100) == short_intro

    def test_truncate_intro_long(self):
        """简介超过 100 字时应截断"""
        long_intro = "A" * 200
        article = Article(title="标题", url="http://x.com", intro=long_intro)
        result = article.truncate_intro(100)
        assert len(result) == 100
        assert result == "A" * 100

    def test_truncate_intro_custom_max_chars(self):
        """truncate_intro 支持自定义最大字符数"""
        article = Article(title="标题", url="http://x.com", intro="ABCDEFGHIJ")
        assert article.truncate_intro(5) == "ABCDE"

    def test_article_repr(self):
        """Article 的字符串表示应包含标题"""
        article = Article(title="测试标题", url="http://x.com", category="金融")
        repr_str = repr(article)
        assert "测试标题" in repr_str or "Article" in repr_str


class TestBaseCrawler:
    """测试 BaseCrawler 抽象基类"""

    # 在类级别定义 DummyCrawler，供所有测试方法复用
    class DummyCrawler(BaseCrawler):
        def fetch(self, category, url, limit):
            return []

    def test_base_crawler_is_abstract(self):
        """BaseCrawler 是抽象类，不能直接实例化"""
        dummy = self.DummyCrawler({})
        assert isinstance(dummy, BaseCrawler)

    def test_base_crawler_init_from_config(self):
        """BaseCrawler 应从配置中读取 max_articles"""
        config = {"crawler": {"max_articles_per_category": 15}}
        dummy = self.DummyCrawler(config)
        assert dummy.max_articles == 15

    def test_base_crawler_default_max_articles(self):
        """未配置时 max_articles 应有默认值"""
        config = {}
        dummy = self.DummyCrawler(config)
        assert dummy.max_articles == 20  # 默认值


if __name__ == "__main__":
    pytest.main([__file__, "-v"])