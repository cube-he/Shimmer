# 食光 (Shimmer) 移动端

基于 Expo (React Native) 的 AI 智能烹饪助手移动应用。

## 技术栈

- **框架**: Expo SDK 52 + React Native 0.76
- **语言**: TypeScript
- **导航**: React Navigation 7
- **状态管理**: Zustand
- **HTTP**: Axios
- **图标**: react-native-svg (手绘 SVG)

## 项目结构

```
shimmer-mobile/
├── App.tsx                  # 应用入口
├── src/
│   ├── navigation/          # 导航配置
│   │   ├── RootNavigator    # 根导航 (Stack)
│   │   └── MainTabNavigator # 底部标签栏 (Tab)
│   ├── screens/             # 页面组件
│   │   ├── LoginScreen      # 登录/注册
│   │   ├── OnboardingScreen # 引导页
│   │   ├── HomeScreen       # 首页 (今日菜单)
│   │   ├── AIRecommendationsScreen # AI 推荐
│   │   ├── RecipeDetailScreen     # 食谱详情
│   │   ├── RecipeLibraryScreen    # 菜谱库
│   │   ├── RecipeInputScreen      # 智能输入
│   │   ├── ShoppingListScreen     # 购物清单
│   │   └── SettingsScreen         # 设置
│   ├── components/          # 通用组件
│   │   ├── Icon.tsx         # SVG 图标库 (27+)
│   │   ├── Button.tsx       # 按钮
│   │   ├── Card.tsx         # 卡片
│   │   ├── Stepper.tsx      # 计数器
│   │   └── FoodImage.tsx    # 食物插图
│   ├── services/            # 服务层
│   │   ├── api.ts           # API 客户端 + 接口
│   │   └── store.ts         # Zustand 状态管理
│   ├── theme/               # 设计系统
│   │   ├── colors.ts        # 色彩
│   │   ├── typography.ts    # 字体
│   │   └── spacing.ts       # 间距
│   └── types.ts             # 全局类型定义
```

## 快速启动

```bash
# 1. 安装依赖
npm install

# 2. 启动开发服务器
npx expo start

# 3. 在手机上运行
# - 安装 Expo Go App (iOS/Android)
# - 扫描终端中的二维码
```

## 页面导航

```
Login → Onboarding → MainTabs
                        ├── Home → AIRecommendations → RecipeDetail
                        ├── Recipes → RecipeDetail
                        ├── Add → RecipeInput
                        ├── ShoppingList
                        └── Settings
```
