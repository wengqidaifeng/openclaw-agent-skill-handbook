"""
单元测试 - notifier/feishu_card.py 飞书卡片通知器
"""

import os
import sys
import pytest
from datetime import date
from unittest.mock import patch, MagicMock

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, SKILL_ROOT)

from src.crawler.base import Article
from src.notifier.feishu_card import FeishuCardNotifier


class TestFeishuCardNotifier:
    """测试 FeishuCardNotifier 飞书卡片通知器"""

    @pytest.fixture
    def sample_articles(self):
        """样例文章数据"""
        return [
            Article(
                title="AI 如何重塑金融行业",
                url="https://www.tmtpost.com/article/1",
                intro="人工智能技术正在深刻改变金融行业的运作方式...",
                category="金融",
            ),
            Article(
                title="大模型赛道竞争加剧",
                url="https://www.tmtpost.com/article/2",
                intro="随着 GPT-4 等大模型的发布，各大厂商纷纷加码布局...",
                category="AGI",
            ),
            Article(
                title="量子计算突破",
                url="https://www.tmtpost.com/article/3",
                intro="近日某研究团队宣布在量子计算领域取得重大突破...",
                category="金融",
            ),
        ]

    @pytest.fixture
    def valid_config(self):
        """有效的飞书配置"""
        return {
            "feishu": {
                "webhook_url": "https://open.feishu.cn/mock/webhook",
                "retry_count": 3,
                "retry_delay": 0.1,  # 快速重试
                "top_articles_in_card": 3,
            }
        }

    def test_is_configured_true(self, valid_config):
        """配置了 Webhook URL 时 is_configured 应返回 True"""
        notifier = FeishuCardNotifier(valid_config)
        assert notifier.is_configured is True

    def test_is_configured_false_no_url(self):
        """未配置 Webhook URL 时 is_configured 应返回 False"""
        config = {"feishu": {"webhook_url": ""}}
        notifier = FeishuCardNotifier(config)
        assert notifier.is_configured is False

    def test_is_configured_false_missing_key(self):
        """配置中缺少 feishu 键时应返回 False"""
        config = {}
        notifier = FeishuCardNotifier(config)
        assert notifier.is_configured is False

    def test_notify_skips_when_not_configured(self):
        """未配置 Webhook 时 notify() 应返回 False 并跳过推送"""
        config = {"feishu": {"webhook_url": ""}}
        notifier = FeishuCardNotifier(config)
        result = notifier.notify([], date.today())
        assert result is False

    def test_notify_returns_true_on_success(self, valid_config, sample_articles):
        """推送成功时 notify() 应返回 True"""
        notifier = FeishuCardNotifier(valid_config)

        with patch("requests.post") as mock_post:
            mock_response = MagicMock()
            mock_response.json.return_value = {"code": 0, "msg": "success"}
            mock_response.status_code = 200
            mock_post.return_value = mock_response

            result = notifier.notify(sample_articles, date(2026, 4, 29), "/path/to/report.md")
            assert result is True

    def test_notify_returns_false_on_api_error(self, valid_config, sample_articles):
        """API 返回错误码时 notify() 应返回 False"""
        notifier = FeishuCardNotifier(valid_config)

        with patch("requests.post") as mock_post:
            mock_response = MagicMock()
            mock_response.json.return_value = {"code": 999, "msg": "error"}
            mock_response.status_code = 200
            mock_post.return_value = mock_response

            result = notifier.notify(sample_articles, date(2026, 4, 29), "/path/to/report.md")
            assert result is False

    def test_build_card_structure(self, valid_config, sample_articles):
        """构建的卡片 JSON 结构应符合飞书规范"""
        notifier = FeishuCardNotifier(valid_config)
        card = notifier._build_card(sample_articles, date(2026, 4, 29), "/path/to/report.md")

        assert "msg_type" in card
        assert card["msg_type"] == "interactive"
        assert "card" in card

        card_body = card["card"]
        assert "header" in card_body
        assert "elements" in card_body

    def test_build_card_header(self, valid_config, sample_articles):
        """卡片 Header 应包含标题和副标题"""
        notifier = FeishuCardNotifier(valid_config)
        card = notifier._build_card(sample_articles, date(2026, 4, 29), "/path/to/report.md")

        header = card["card"]["header"]
        assert "title" in header
        assert "subtitle" in header
        assert "钛媒体早报 | 2026年4月29日" in header["title"]["content"]
        assert "今日共 3 篇" in header["subtitle"]["content"]

    def test_build_card_shows_top_n_articles(self, valid_config):
        """卡片应只展示前 N 条文章"""
        config = {"feishu": {"webhook_url": "test", "top_articles_in_card": 2, "retry_count": 1, "retry_delay": 0.1}}
        notifier = FeishuCardNotifier(config)

        articles = [
            Article(title=f"文章{i}", url=f"http://example.com/{i}", intro=f"简介{i}", category="金融")
            for i in range(10)
        ]

        card = notifier._build_card(articles, date(2026, 4, 29), "")
        elements = card["card"]["elements"]

        # 计算文字类元素（排除 hr 和末尾路径）
        text_elements = [e for e in elements if e.get("tag") == "div"]
        assert len(text_elements) == 2  # 只展示 2 条

    def test_build_card_empty_articles(self, valid_config):
        """无文章时卡片应显示空状态提示"""
        notifier = FeishuCardNotifier(valid_config)
        card = notifier._build_card([], date(2026, 4, 29), "")

        elements = card["card"]["elements"]
        # 找到文字元素
        text_elements = [e for e in elements if e.get("tag") == "div"]
        first_text = text_elements[0]["text"]["content"]
        assert "暂无热门文章" in first_text

    def test_format_article_element(self, valid_config):
        """单条文章格式化应包含标题和简介"""
        notifier = FeishuCardNotifier(valid_config)
        article = Article(
            title="测试文章",
            url="https://example.com/1",
            intro="这是文章简介内容",
            category="金融",
        )
        formatted = notifier._format_article_element(article)

        assert "测试文章" in formatted
        assert "https://example.com/1" in formatted
        assert "这是文章简介内容" in formatted

    def test_retry_on_failure(self, valid_config, sample_articles):
        """推送失败时应按配置次数重试"""
        notifier = FeishuCardNotifier(valid_config)

        call_count = 0

        def mock_post_side_effect(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            mock_response = MagicMock()
            mock_response.json.return_value = {"code": 999, "msg": "error"}
            mock_response.status_code = 200
            return mock_response

        with patch("requests.post", side_effect=mock_post_side_effect):
            result = notifier.notify(sample_articles, date(2026, 4, 29), "")

        assert result is False
        assert call_count == 3  # 重试 3 次

    def test_retry_succeeds_on_second_attempt(self, valid_config, sample_articles):
        """第二次重试成功时返回 True"""
        notifier = FeishuCardNotifier(valid_config)

        call_count = 0

        def mock_post_side_effect(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            mock_response = MagicMock()
            if call_count == 1:
                mock_response.json.return_value = {"code": 999, "msg": "error"}
            else:
                mock_response.json.return_value = {"code": 0, "msg": "success"}
            mock_response.status_code = 200
            return mock_response

        with patch("requests.post", side_effect=mock_post_side_effect):
            result = notifier.notify(sample_articles, date(2026, 4, 29), "")

        assert result is True
        assert call_count == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])