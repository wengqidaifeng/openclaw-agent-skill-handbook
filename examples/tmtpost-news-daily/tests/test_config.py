"""
单元测试 - config.py 配置加载模块
"""

import os
import sys
import tempfile
import pytest
import yaml

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SKILL_ROOT)

from src.config import load_config, _validate_config, get_skill_root


class TestGetSkillRoot:
    """测试 get_skill_root() 函数"""

    def test_returns_skill_root(self):
        root = get_skill_root()
        assert os.path.isdir(root)
        # 验证返回的是技能根目录（应该包含 config.yaml）
        assert os.path.exists(os.path.join(root, "config.yaml"))

    def test_returns_absolute_path(self):
        root = get_skill_root()
        assert os.path.isabs(root)


class TestLoadConfig:
    """测试 load_config() 函数"""

    def test_load_valid_config(self):
        """测试加载有效的配置文件"""
        config = load_config()
        assert "categories" in config
        assert "crawler" in config
        assert "output" in config

    def test_categories_not_empty(self):
        """测试分类列表不为空"""
        config = load_config()
        assert len(config["categories"]) > 0

    def test_crawler_has_max_articles(self):
        """测试爬虫配置包含每分类文章数"""
        config = load_config()
        assert "max_articles_per_category" in config["crawler"]

    def test_output_has_directory(self):
        """测试输出配置包含目录"""
        config = load_config()
        assert "directory" in config["output"]


class TestValidateConfig:
    """测试 _validate_config() 函数"""

    def test_valid_config_passes(self):
        """有效配置应通过校验"""
        config = {
            "categories": [{"name": "金融", "url": "https://example.com"}],
            "crawler": {"max_articles_per_category": 20},
            "output": {"directory": "./output"},
        }
        # 不应抛出异常
        _validate_config(config)

    def test_empty_categories_raises(self):
        """空分类列表应抛出 ValueError"""
        config = {
            "categories": [],
            "crawler": {"max_articles_per_category": 20},
            "output": {"directory": "./output"},
        }
        with pytest.raises(ValueError, match="categories"):
            _validate_config(config)

    def test_missing_category_url_raises(self):
        """分类缺少 URL 应抛出 ValueError"""
        config = {
            "categories": [{"name": "金融"}],
            "crawler": {"max_articles_per_category": 20},
            "output": {"directory": "./output"},
        }
        with pytest.raises(ValueError, match="name.*url"):
            _validate_config(config)

    def test_invalid_max_articles_raises(self):
        """max_articles_per_category 必须为正整数"""
        config = {
            "categories": [{"name": "金融", "url": "https://example.com"}],
            "crawler": {"max_articles_per_category": -1},
            "output": {"directory": "./output"},
        }
        with pytest.raises(ValueError, match="正整数"):
            _validate_config(config)

    def test_missing_output_directory_raises(self):
        """缺少 output.directory 应抛出 ValueError"""
        config = {
            "categories": [{"name": "金融", "url": "https://example.com"}],
            "crawler": {"max_articles_per_category": 20},
            "output": {},
        }
        with pytest.raises(ValueError, match="output.directory"):
            _validate_config(config)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])