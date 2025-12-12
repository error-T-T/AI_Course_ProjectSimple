@echo off
echo 🚀 启动数学错题分析系统...
echo 📊 请稍等，正在启动Web服务...
echo.
echo 快速访问: http://localhost:5000
echo 完整模式: http://localhost:5000/?full=1
echo.
echo 按 Ctrl+C 停止服务
echo.
cd /d "%~dp0"

:: 检查是否安装了必要模块
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo ⚠ Flask未安装，正在安装...
    pip install flask
)

:: 启动优化版
python web_app.py
pause