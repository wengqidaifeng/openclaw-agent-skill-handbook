"""
飞书通知模块初始化（src/notifier/__init__.py）

导出：
    - FeishuCardNotifier: 飞书交互式卡片通知器
"""

from src.notifier.feishu_card import FeishuCardNotifier


__all__ = ["FeishuCardNotifier"]