@echo off
chcp 65001 >nul
echo ============================================
echo   食光 Shimmer - 后端启动 (Docker)
echo ============================================
echo.

cd /d "%~dp0backend"

echo [1/3] 检查 Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未检测到 Docker，请先安装 Docker Desktop
    echo    下载地址: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

echo ✅ Docker 已就绪
echo.

echo [2/3] 启动 MySQL + Redis + API 服务...
echo    (首次启动需要下载镜像，可能需要几分钟)
echo.
docker compose up -d --build

echo.
echo [3/3] 等待数据库就绪...
timeout /t 15 /nobreak >nul

echo.
echo ============================================
echo ✅ 后端服务已启动！
echo.
echo    API 地址:     http://localhost:8000
echo    API 文档:     http://localhost:8000/docs
echo    MySQL:        localhost:3306
echo    Redis:        localhost:6379
echo.
echo    查看日志:     docker compose logs -f api
echo    停止服务:     docker compose down
echo ============================================
echo.

echo 正在导入测试数据...
docker compose exec api python scripts/seed_data.py 2>nul
if %errorlevel% neq 0 (
    echo    (测试数据导入跳过，可稍后手动执行)
) else (
    echo ✅ 测试数据已导入
)

echo.
echo 正在打开 API 文档...
start http://localhost:8000/docs

pause
