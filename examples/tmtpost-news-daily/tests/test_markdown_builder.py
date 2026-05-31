"""
单元测试 - generator/markdown_builder.py Markdown 文档生成器
"""

import os
import sys
import tempfile
import shutil
import pytest

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, SKILL_ROOT)

from datetime import date
from src.crawler.base import Article
from src.generator.markdown_builder import MarkdownBuilder


class TestMarkdownBuilder:
    """测试 MarkdownBuilder 文档生成器"""

    @pytest.fixture
    def temp_output_dir(self):
        """创建临时输出目录，测试后清理"""
        tmp = tempfile.mkdtemp()
        yield tmp
        shutil.rmtree(tmp, ignore_errors=True)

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

    def test_build_creates_file(self, temp_output_dir, sample_articles):
        """build() 应创建 Markdown 文件"""
        config = {
            "output": {
                "directory": temp_output_dir,
                "filename_template": "tmtpost-daily-{date}.md",
            }
        }
        builder = MarkdownBuilder(config)
        test_date = date(2026, 4, 29)
        filepath = builder.build({"金融": sample_articles[:1], "AGI": sample_articles[1:]}, test_date)

        assert os.path.exists(filepath)
        assert filepath.endswith(".md")

    def test_build_file_naming(self, temp_output_dir):
        """文件名应包含正确日期"""
        config = {
            "output": {
                "directory": temp_output_dir,
                "filename_template": "tmtpost-daily-{date}.md",
            }
        }
        builder = MarkdownBuilder(config)
        test_date = date(2026, 4, 29)
        filepath = builder.build({"金融": []}, test_date)

        assert "2026-04-29" in filepath

    def test_build_document_title(self, temp_output_dir, sample_articles):
        """文档应包含正确的标题行"""
        config = {
            "output": {
                "directory": temp_output_dir,
                "filename_template": "tmtpost-daily-{date}.md",
            }
        }
        builder = MarkdownBuilder(config)
        test_date = date(2026, 4, 29)
        filepath = builder.build({"金融": sample_articles[:1]}, test_date)

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        assert "# 钛媒体早报 | 2026年4月29日" in content

    def test_build_article_with_link(self, temp_output_dir, sample_articles):
        """文章应包含可点击的 Markdown 链接"""
        config = {
            "output": {
                "directory": temp_output_dir,
                "filename_template": "tmtpost-daily-{date}.md",
            }
        }
        builder = MarkdownBuilder(config)
        test_date = date(2026, 4, 29)
        filepath = builder.build({"金融": sample_articles[:1]}, test_date)

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        assert "[AI 如何重塑金融行业](https://www.tmtpost.com/article/1)" in content

    def test_build_article_intro(self, temp_output_dir, sample_articles):
        """文章简介应正确显示"""
        config = {
            "output": {
                "directory": temp_output_dir,
                "filename_template": "tmtpost-daily-{date}.md",
            }
        }
        builder = MarkdownBuilder(config)
        test_date = date(2026, 4, 29)
        filepath = builder.build({"金融": sample_articles[:1]}, test_date)

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        # 简介应出现在链接下方（缩进）
        assert "人工智能技术正在深刻改变金融行业的运作方式..." in content

    def test_build_empty_category(self, temp_output_dir):
        """无文章时分类应显示空状态提示"""
        config = {
            "output": {
                "directory": temp_output_dir,
                "filename_template": "tmtpost-daily-{date}.md",
            }
        }
        builder = MarkdownBuilder(config)
        test_date = date(2026, 4, 29)
        filepath = builder.build({"金融": []}, test_date)

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        assert "今日暂无热门文章" in content

    def test_build_multiple_categories(self, temp_output_dir, sample_articles):
        """应正确处理多个分类"""
        config = {
            "output": {
                "directory": temp_output_dir,
                "filename_template": "tmtpost-daily-{date}.md",
            }
        }
        builder = MarkdownBuilder(config)
        test_date = date(2026, 4, 29)
        filepath = builder.build(
            {"金融": sample_articles[:1], "AGI": sample_articles[1:]},
            test_date,
        )

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        assert "## 金融" in content
        assert "## AGI" in content

    def test_build_article_without_intro(self, temp_output_dir):
        """无简介的文章应只输出标题链接行"""
        config = {
            "output": {
                "directory": temp_output_dir,
                "filename_template": "tmtpost-daily-{date}.md",
            }
        }
        builder = MarkdownBuilder(config)
        article = Article(title="无简介文章", url="https://example.com/1")
        test_date = date(2026, 4, 29)
        filepath = builder.build({"金融": [article]}, test_date)

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        # 无简介时不应输出空行
        lines = content.split("\n")
        article_line = next(l for l in lines if "无简介文章" in l)
        # 下一行应该是空行或分类结束，而不是带空格的空intro行
        idx = lines.index(article_line)
        # 后续行检查：不会有非空的简介行
        following_lines = lines[idx + 1:]
        has_following_intro = any(
            l.strip() and not l.startswith("#") and not l.startswith("-")
            for l in following_lines
        )
        assert not has_following_intro

    def test_build_creates_output_dir(self):
        """输出目录不存在时应自动创建"""
        tmp = tempfile.mkdtemp()
        output_dir = os.path.join(tmp, "nested", "output")
        shutil.rmtree(tmp)

        config = {
            "output": {
                "directory": output_dir,
                "filename_template": "tmtpost-daily-{date}.md",
            }
        }
        builder = MarkdownBuilder(config)
        test_date = date(2026, 4, 29)
        filepath = builder.build({"金融": []}, test_date)

        assert os.path.exists(os.path.dirname(filepath))
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])