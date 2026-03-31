@echo off
chcp 65001 >nul
echo ============================================
echo   食光 Shimmer - 移动端启动 (Expo)
echo ============================================
echo.

cd /d "%~dp0shimmer-mobile"

echo [1/3] 检查 Node.js...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未检测到 Node.js，请先安装
    echo    下载地址: https://nodejs.org (选 LTS 版本)
    pause
    exit /b 1
)
echo ✅ Node.js 已就绪

echo.
echo [2/3] 安装项目依赖...
if not exist "node_modules" (
    echo    首次运行，正在安装依赖 (约1-2分钟)...
    npm install
) else (
    echo    依赖已安装，跳过
)

echo.
echo [3/3] 启动 Expo 开发服务器...
echo ============================================
echo.
echo 📱 手机预览步骤:
echo    1. 手机安装 "Expo Go" App
echo    2. 启动后扫描终端中的二维码
echo    3. iOS 用系统相机扫码
echo    4. Android 用 Expo Go 内扫码
echo.
echo 💡 如果扫码连不上，试试:
echo    npx expo start --tunnel
echo ============================================
echo.

npx expo start

pause
