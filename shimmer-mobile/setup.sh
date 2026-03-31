#!/bin/bash
# ================================================
# 食光 (Shimmer) 移动端一键启动脚本
# ================================================

set -e

echo "🍳 食光 Shimmer - 移动端环境准备"
echo "=================================="

# 1. 检查 Node.js
if ! command -v node &> /dev/null; then
    echo "❌ 未检测到 Node.js，请先安装："
    echo "   macOS:   brew install node"
    echo "   Windows: https://nodejs.org 下载 LTS 版本"
    exit 1
fi

NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
echo "✅ Node.js $(node -v)"

if [ "$NODE_VERSION" -lt 18 ]; then
    echo "⚠️  建议使用 Node.js 18+，当前版本可能不兼容"
fi

# 2. 安装依赖
echo ""
echo "📦 安装项目依赖..."
npm install

# 3. 检查 Expo CLI
if ! npx expo --version &> /dev/null; then
    echo "📦 安装 Expo CLI..."
    npm install -g expo-cli
fi

echo ""
echo "✅ 依赖安装完成！"
echo ""
echo "=================================="
echo "🚀 启动方式："
echo ""
echo "  npx expo start          # 默认模式 (需同 WiFi)"
echo "  npx expo start --tunnel  # 隧道模式 (跨网络)"
echo "  npx expo start --web     # 浏览器预览"
echo ""
echo "📱 手机预览："
echo "  1. App Store / Play Store 搜索安装 'Expo Go'"
echo "  2. 启动后扫描终端中的二维码"
echo "  3. iOS 用系统相机扫码，Android 用 Expo Go 扫码"
echo "=================================="
echo ""

# 4. 启动
read -p "现在启动开发服务器？(y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    npx expo start
fi
