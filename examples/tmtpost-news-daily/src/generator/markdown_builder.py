"""
Markdown 文档生成器（src/generator/markdown_builder.py）

功能说明：
    接收爬虫返回的文章列表，按分类组织内容，渲染为 Markdown 格式早报文件。
    支持按日期自动命名文件，写入到配置的输出目录。

输出格式：
    # 钛媒体早报 | {年}年{月}月{日}日

    ## {分类名称 1}

    - [{文章标题}]({文章URL})
      {文章简介（正文前100字）}

    - [{文章标题}]({文章URL})
      {文章简介}

    ## {分类名称 2}

    ...

依赖：
    - 无外部依赖，直接使用 Python 内置库

错误处理：
    - 输出目录不存在：自动创建
    - 文件写入失败：抛出 IOError，记录日志
"""

import os
import logging
from datetime import date
from typing import List, Dict

from src.crawler.base import Article


logger = logging.getLogger("[tmtpost-news-daily][MarkdownBuilder]")


class MarkdownBuilder:
    """
    Markdown 早报文档生成器。

    将文章列表渲染为格式化的 Markdown 文档，并写入指定路径。
    """

    # 文档模板：标题部分
    TITLE_TEMPLATE = "# 钛媒体早报 | {year}年{month}月{day}日\n\n"

    # 文档模板：分类章节
    SECTION_TEMPLATE = "## {category}\n\n"

    # 文档模板：单篇文章
    ARTICLE_TEMPLATE = "- [{title}]({url})\n  {intro}\n\n"

    # 文档模板：无文章时显示的空状态
    EMPTY_CATEGORY_TEMPLATE = "## {category}\n\n今日暂无热门文章\n\n"

    def __init__(self, config: dict):
        """
        初始化文档生成器。

        Args:
            config: 完整的配置字典（来自 load_config()）
        """
        self.config = config
        self.output_dir = config.get("output", {}).get("directory", "./output")
        self.filename_template = config.get("output", {}).get(
            "filename_template", "tmtpost-daily-{date}.md"
        )

    def build(self, articles_by_category: Dict[str, List[Article]], output_date: date = None) -> str:
        """
        生成 Markdown 文档。

        将各分类下的文章渲染为 Markdown 格式，并写入文件。

        Args:
            articles_by_category: 分类到文章列表的映射字典，格式：
                {
                    "金融": [Article, Article, ...],
                    "AGI": [Article, Article, ...]
                }
            output_date: 早报日期，默认为当天。用于文件名和文档标题。

        Returns:
            str: 生成的文档文件的完整路径

        Raises:
            IOError: 文件写入失败时抛出
        """
        if output_date is None:
            output_date = date.today()

        # 构建文档内容
        content = self._render_content(articles_by_category, output_date)

        # 确保输出目录存在
        self._ensure_output_dir()

        # 生成文件路径
        filepath = self._generate_filepath(output_date)

        # 写入文件
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            logger.info(f"早报文档已生成: {filepath}")
        except IOError as e:
            logger.error(f"文件写入失败: {e}")
            raise

        return filepath

    def _render_content(self, articles_by_category: Dict[str, List[Article]], output_date: date) -> str:
        """
        渲染 Markdown 文档内容。

        Args:
            articles_by_category: 分类文章映射
            output_date: 日期

        Returns:
            str: 渲染后的 Markdown 文本
        """
        lines = []

        # 写入标题
        lines.append(
            self.TITLE_TEMPLATE.format(
                year=output_date.year,
                month=output_date.month,
                day=output_date.day,
            )
        )

        # 按分类顺序写入章节
        for category, articles in articles_by_category.items():
            lines.append(self._render_category(category, articles))

        return "".join(lines)

    def _render_category(self, category: str, articles: List[Article]) -> str:
        """
        渲染单个分类的章节内容。

        Args:
            category: 分类名称
            articles: 该分类下的文章列表

        Returns:
            str: 渲染后的 Markdown 文本
        """
        if not articles:
            return self.EMPTY_CATEGORY_TEMPLATE.format(category=category)

        lines = []
        lines.append(self.SECTION_TEMPLATE.format(category=category))

        for article in articles:
            lines.append(self._render_article(article))

        return "".join(lines)

    def _render_article(self, article: Article) -> str:
        """
        渲染单篇文章。

        格式：
        - [{标题}]({URL})
          {简介}

        若简介为空，则只输出标题行。

        Args:
            article: 文章对象

        Returns:
            str: 渲染后的 Markdown 文本
        """
        url = article.url or "#"
        title = article.title or "无标题"
        intro = article.truncate_intro(100) if article.intro else ""

        if intro:
            return self.ARTICLE_TEMPLATE.format(
                title=title,
                url=url,
                intro=intro,
            )
        else:
            # 无简介时只输出标题行
            return f"- [{title}]({url})\n\n"

    def _ensure_output_dir(self) -> None:
        """
        确保输出目录存在，若不存在则自动创建（支持多级目录）。
        """
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir, exist_ok=True)
            logger.info(f"创建输出目录: {self.output_dir}")

    def _generate_filepath(self, output_date: date) -> str:
        """
        根据日期和文件名模板生成完整文件路径。

        Args:
            output_date: 日期对象

        Returns:
            str: 完整的文件路径（绝对路径）
        """
        date_str = output_date.strftime("%Y-%m-%d")
        filename = self.filename_template.replace("{date}", date_str)
        return os.path.join(os.path.abspath(self.output_dir), filename)