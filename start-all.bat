@echo off
chcp 65001 >nul
echo ============================================
echo   食光 Shimmer - 前后端一键启动
echo ============================================
echo.

:: 启动后端 (Docker)
echo [1/2] 启动后端服务...
cd /d "%~dp0backend"
docker compose up -d --build
echo ✅ 后端启动中 (等待数据库就绪)

:: 等待后端就绪
echo.
echo 等待后端服务就绪...
timeout /t 20 /nobreak >nul

:: 测试后端是否可用
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 后端 API 已就绪: http://localhost:8000/docs
) else (
    echo ⏳ 后端还在启动中，请稍候查看 http://localhost:8000/docs
)

:: 导入测试数据
docker compose exec -T api python scripts/seed_data.py 2>nul

echo.
echo [2/2] 启动移动端...
cd /d "%~dp0shimmer-mobile"

if not exist "node_modules" (
    echo 首次运行，安装依赖...
    npm install
)

echo.
echo ============================================
echo ✅ 全部服务已启动！
echo.
echo    后端 API:     http://localhost:8000/docs
echo    移动端:       即将启动 Expo...
echo.
echo    📱 手机装 Expo Go，扫二维码即可
echo ============================================
echo.

npx expo start

pause
