"""
主程序入口（main.py）

功能说明：
    流程编排核心，按顺序调用各模块：
    1. 加载配置
    2. 抓取各分类文章
    3. 生成 Markdown 早报
    4. 推送飞书卡片

使用方式：
    python main.py

日志输出：
    使用 Python 标准 logging 模块，默认输出到标准输出。
    可通过设置 LOG_LEVEL 环境变量调整日志级别（DEBUG/INFO/WARNING/ERROR）。

错误处理：
    - 抓取失败：该分类返回空列表，不阻塞其他分类
    - 文件写入失败：记录错误，终止后续推送流程
    - 飞书推送失败：最多重试 3 次，最终失败记录日志后正常退出
"""

import logging
import sys
import os
from datetime import date
from typing import Dict, List

# 将技能根目录加入 sys.path，确保 src 模块可被导入
SKILL_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SKILL_ROOT)

from src.config import load_config
from src.crawler import create_crawler, Article
from src.generator import MarkdownBuilder
from src.notifier import FeishuCardNotifier


# ============================================================
# 日志配置
# ============================================================
logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("[tmtpost-news-daily]")


def fetch_all_categories(config: dict) -> Dict[str, List[Article]]:
    """
    遍历所有配置的分类，抓取文章。

    优先使用 Playwright 模式；若失败则降级到 requests 模式。
    某分类失败不影响其他分类。

    Args:
        config: 完整配置字典

    Returns:
        Dict[str, List[Article]]: 分类到文章列表的映射
    """
    categories = config.get("categories", [])
    articles_by_category: Dict[str, List[Article]] = {}

    logger.info(f"开始抓取，共 {len(categories)} 个分类")

    # 优先使用 Playwright 模式
    try:
        crawler = create_crawler(config, fallback=False)
        logger.info("使用 Playwright 模式抓取")
    except Exception as e:
        logger.warning(f"Playwright 模式初始化失败，降级到 requests 模式: {e}")
        crawler = create_crawler(config, fallback=True)

    for cat in categories:
        cat_name = cat.get("name", "未知分类")
        cat_url = cat.get("url", "")
        limit = config.get("crawler", {}).get("max_articles_per_category", 20)

        if not cat_url:
            logger.warning(f"分类 '{cat_name}' 未配置 URL，跳过")
            continue

        logger.info(f"正在抓取分类: {cat_name}")
        articles = crawler.fetch(cat_name, cat_url, limit)

        if articles:
            logger.info(f"  -> 抓取到 {len(articles)} 篇文章")
        else:
            logger.warning(f"  -> 未能抓取到文章（分类: {cat_name}）")

        articles_by_category[cat_name] = articles

    return articles_by_category


def build_report(articles_by_category: Dict[str, List[Article]], config: dict, output_date: date = None) -> str:
    """
    生成 Markdown 早报文件。

    Args:
        articles_by_category: 分类文章映射
        config: 配置字典
        output_date: 日期，默认当天

    Returns:
        str: 生成的文件路径
    """
    builder = MarkdownBuilder(config)
    filepath = builder.build(articles_by_category, output_date)
    return filepath


def send_notification(articles: List[Article], output_date: date, report_filepath: str, config: dict) -> bool:
    """
    推送飞书卡片通知。

    Args:
        articles: 文章列表
        output_date: 日期
        report_filepath: 早报文件路径
        config: 配置字典

    Returns:
        bool: 推送是否成功
    """
    notifier = FeishuCardNotifier(config)
    success = notifier.notify(articles, output_date, report_filepath)
    return success


def run(output_date: date = None) -> bool:
    """
    执行完整的早报生成流程。

    Args:
        output_date: 可选，指定早报日期，默认为当天

    Returns:
        bool: 流程是否完全成功（False 仅在致命错误时返回）
    """
    if output_date is None:
        output_date = date.today()

    logger.info(f"========== 钛媒体早报任务启动 | {output_date} ==========")

    try:
        # Step 1: 加载配置
        logger.info("步骤 1/4：加载配置")
        config = load_config()
        logger.info("配置加载完成")

        # Step 2: 抓取文章
        logger.info("步骤 2/4：抓取文章")
        articles_by_category = fetch_all_categories(config)

        # 统计总文章数
        total_articles = sum(len(arts) for arts in articles_by_category.values())
        logger.info(f"抓取完成，共获取 {total_articles} 篇文章")

        if total_articles == 0:
            logger.warning("未抓取到任何文章，取消后续流程")
            return False

        # Step 3: 生成早报文档
        logger.info("步骤 3/4：生成早报文档")
        report_filepath = build_report(articles_by_category, config, output_date)
        logger.info(f"早报文档已生成: {report_filepath}")

        # Step 4: 推送飞书通知
        logger.info("步骤 4/4：推送飞书卡片")
        all_articles = []
        for arts in articles_by_category.values():
            all_articles.extend(arts)

        success = send_notification(all_articles, output_date, report_filepath, config)
        if success:
            logger.info("飞书卡片推送成功")
        else:
            logger.warning("飞书卡片推送失败或已跳过")

        logger.info(f"========== 钛媒体早报任务完成 ==========")
        return True

    except FileNotFoundError as e:
        logger.error(f"配置文件错误: {e}")
        return False
    except Exception as e:
        logger.error(f"任务执行异常: {e}")
        return False


if __name__ == "__main__":
    success = run()
    sys.exit(0 if success else 1)