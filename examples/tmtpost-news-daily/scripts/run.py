"""
Cron 启动脚本（scripts/run.py）

功能说明：
    作为 OpenClaw Cron 定时任务的执行入口。
    负责设置正确的运行时环境（工作目录、Python 路径），然后调用 main.py。

使用方式：
    python scripts/run.py

Windows 兼容性：
    本脚本兼容 Windows 和 Linux/macOS 环境。
    在 Windows 下自动切换到技能根目录执行。
"""

import os
import sys
import subprocess


def main():
    """启动主流程。"""
    # 获取技能根目录（scripts/ -> skill_root/）
    script_dir = os.path.dirname(os.path.abspath(__file__))
    skill_root = os.path.dirname(script_dir)

    # 切换工作目录到技能根目录
    os.chdir(skill_root)

    # 将技能根目录加入 Python 路径（确保 src 模块可被导入）
    if skill_root not in sys.path:
        sys.path.insert(0, skill_root)

    # 调用主程序
    main_py = os.path.join(skill_root, "main.py")
    result = subprocess.run(
        [sys.executable, main_py],
        cwd=skill_root,
    )
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()