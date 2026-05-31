"""
配置文件加载模块
"""

import os
import yaml
from typing import Dict, Any, Optional


def get_skill_root() -> str:
    """获取技能根目录路径。"""
    current_file = os.path.abspath(__file__)
    skill_root = os.path.dirname(os.path.dirname(current_file))
    return skill_root


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """加载配置文件，默认使用技能根目录下的 config.yaml。"""
    if config_path is None:
        skill_root = get_skill_root()
        config_path = os.path.join(skill_root, "config.yaml")

    config_path = os.path.abspath(config_path)

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"配置文件不存在: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    _validate_config(config)
    return config


def _validate_config(config: Dict[str, Any]) -> None:
    """校验配置必填字段。"""
    import logging

    if "categories" not in config or not config["categories"]:
        raise ValueError("配置文件中缺少 'categories' 字段或为空")

    for cat in config["categories"]:
        if "name" not in cat or "url" not in cat:
            raise ValueError(f"分类配置缺少 'name' 或 'url' 字段: {cat}")

    if "crawler" not in config:
        raise ValueError("配置文件中缺少 'crawler' 字段")

    max_articles = config["crawler"].get("max_articles_per_category", 20)
    if not isinstance(max_articles, int) or max_articles <= 0:
        raise ValueError(
            f"crawler.max_articles_per_category 必须为正整数，当前值: {max_articles}"
        )

    if "output" not in config or "directory" not in config["output"]:
        raise ValueError("配置文件中缺少 'output.directory' 字段")

    feishu_config = config.get("feishu", {})
    if not feishu_config.get("webhook_url"):
        logging.warning(
            "[tmtpost-news-daily] feishu.webhook_url 未配置，"
            "将跳过飞书通知推送步骤"
        )