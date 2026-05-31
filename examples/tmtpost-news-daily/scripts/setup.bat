@echo off
REM 初始化脚本（setup.bat）
REM 使用方式：双击运行，或在命令行执行 setup.bat
REM 功能：安装 Python 依赖和 Playwright 浏览器

echo [tmtpost-news-daily] 开始初始化...

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.10 或更高版本
    pause
    exit /b 1
)

echo [OK] Python 已安装

REM 安装 Python 依赖
echo.
echo [1/2] 安装 Python 依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)

echo [OK] 依赖安装完成

REM 安装 Playwright 浏览器
echo.
echo [2/2] 安装 Playwright Chromium 浏览器...
python -m playwright install chromium
if errorlevel 1 (
    echo [错误] Playwright 浏览器安装失败
    pause
    exit /b 1
)

echo [OK] Playwright 浏览器安装完成

echo.
echo ========================================
echo [tmtpost-news-daily] 初始化完成！
echo.
echo 后续步骤：
echo   1. 编辑 config.yaml，配置飞书 Webhook 地址
echo   2. 运行 python main.py 测试完整流程
echo ========================================

pause