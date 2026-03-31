# CaiDan (菜单) — Stitch Design Brief

## 1. Product Context

CaiDan is an AI-powered recipe management app. Users paste a cooking video link, AI extracts a structured recipe (ingredients, quantities, steps), and the app helps with daily meal planning and grocery shopping. Target: personal use first, then commercialize.

**Core user flow:**
Video Link → AI Parses Recipe → Save to Recipe Library → Select Daily Meals → Generate Shopping List

**Tech:** Vue 3 PWA (mobile-first responsive web app, installable to phone home screen)

---

## 2. Visual Style Guide

**Style: Vibrant & Playful (年轻化活泼多彩)**

- **Primary Color:** Coral/Tomato Red `#FF6B6B` — warm, appetizing, food-associated
- **Secondary Color:** Fresh Green `#51CF66` — freshness, healthy, vegetables
- **Accent Color:** Sunny Yellow `#FFD43B` — playful, highlights, call-to-action
- **Background:** Warm White `#FFFBF5` — soft, warm, not clinical
- **Card Background:** Pure White `#FFFFFF` with subtle shadow
- **Text Primary:** Warm Dark `#2D3436`
- **Text Secondary:** `#636E72`
- **Gradient:** Coral to Orange `#FF6B6B → #FF9A76` for hero areas and CTAs

**Typography:**
- Headings: Rounded sans-serif (e.g., Nunito, Quicksand), bold, friendly
- Body: Clean sans-serif (e.g., Inter, Noto Sans SC for Chinese), regular weight
- Numbers/Data: Slightly bolder for emphasis

**Design Characteristics:**
- Large rounded corners (16-20px on cards, 12px on buttons)
- Playful food-related illustrations/icons (not stock photos)
- Subtle micro-animations (card hover, loading states, progress indicators)
- Emoji-style status indicators where appropriate
- Card-based layout with generous white space
- Bottom navigation bar for mobile (5 tabs max)
- Floating action button (FAB) for "Add Recipe" action

---

## 3. Information Architecture & Navigation

### Bottom Navigation (Mobile)
```
[🏠 Home] [📖 Recipes] [➕ Add] [🛒 Shopping] [⚙️ Settings]
```

### Page Hierarchy
```
App
├── Home (Today's Menu)
│   ├── Today's selected meals overview
│   ├── Quick actions (random pick, AI recommend)
│   └── Weekly calendar strip
├── Recipe Library
│   ├── Recipe List (grid/list toggle)
│   ├── Recipe Detail
│   │   ├── Ingredients tab
│   │   ├── Steps tab
│   │   └── My Version (user adjustments)
│   ├── Search & Filter
│   └── Category browsing
├── Add Recipe (FAB / Tab)
│   ├── Parse Video Link
│   ├── Manual Entry
│   └── Parse Result Preview & Edit
├── Shopping List
│   ├── Today's list
│   ├── Weekly list
│   └── History
├── Meal Planning
│   ├── Daily menu selection
│   ├── Weekly plan view
│   └── AI recommendation
└── Settings
    ├── AI Model configuration
    ├── Taste profile / preferences
    ├── Dietary restrictions
    └── Account
```

---

## 4. Page-by-Page Design Specifications

### PAGE 1: Home — Today's Menu (首页/今日菜单)

**Purpose:** Daily dashboard showing what to cook today, with quick access to key actions.

**Layout (top to bottom):**

1. **Top Bar**
   - Greeting: "Good morning! 今天想吃什么？" (dynamic by time of day)
   - User avatar (top right)
   - Date display

2. **Weekly Calendar Strip**
   - Horizontal scrollable 7-day strip
   - Current day highlighted with accent color
   - Days with planned meals show a small dot indicator
   - Tap a day to see/edit that day's menu

3. **Today's Meals Section**
   - If meals selected: Show meal cards (2-3 cards)
     - Each card: recipe cover image, name, cooking time, difficulty dots
     - Swipe left to remove
   - If no meals: Empty state illustration
     - "还没选今天的菜哦!" with playful illustration of an empty plate
     - Two CTA buttons:
       - 🎲 "随机来一个" (Random Pick) — outlined button
       - 🤖 "AI帮我选" (AI Recommend) — filled gradient button

4. **Quick Stats Card**
   - Total cooking time estimate
   - Number of dishes
   - People count (adjustable stepper: - 2 +)

5. **Shopping Shortcut**
   - If meals selected: "需要买 12 样食材" → tap to go to shopping list
   - Compact card with grocery bag icon

**Interactions:**
- Pull-to-refresh updates recommendations
- Long-press a meal card for quick actions (swap, remove, view detail)

---

### PAGE 2: Recipe Library (菜谱库)

**Purpose:** Browse, search, and manage all saved recipes.

**Layout:**

1. **Top Search Bar**
   - Persistent search with placeholder "搜索菜谱..."
   - Search icon left, filter icon right
   - On focus: expand to show recent searches

2. **Category Chips**
   - Horizontal scrollable chips: 全部 / 家常 / 川菜 / 粤菜 / 快手菜 / 汤类 / ...
   - Active chip uses primary color fill
   - Last chip: "+ 自定义" to add custom categories

3. **View Toggle**
   - Grid view (2 columns, image-forward) / List view (compact, text-forward)
   - Small toggle icon in top right of section

4. **Recipe Cards (Grid View)**
   - Recipe cover image (top 60% of card)
   - Recipe name (bold, 1-2 lines, truncate with ellipsis)
   - Bottom row: 🕐 30min | ⭐ Easy | 👥 2人份
   - Small badge if AI-parsed (🤖 icon) or manual entry (✏️ icon)
   - If has AI-inferred quantities: subtle "AI推断" tag

5. **Recipe Cards (List View)**
   - Left: small square thumbnail
   - Right: name, category tag, cooking time, last-cooked date
   - Swipe left: edit / delete actions

6. **Empty State**
   - If no recipes: illustration of empty cookbook
   - "还没有菜谱，去添加第一道菜吧!"
   - CTA: "解析视频" / "手动录入"

7. **Floating Action Button**
   - Bottom right, primary gradient color
   - "+" icon, tap expands to two options:
     - 🔗 "解析视频链接"
     - ✏️ "手动录入"

**Sorting Options:** 最近添加 / 最近烹饪 / 难度 / 烹饪时长

---

### PAGE 3: Video Parse — Add Recipe (视频解析页)

**Purpose:** Core feature page where users paste a video link and AI extracts the recipe.

**Layout:**

1. **Header:** "添加新菜谱" with back arrow

2. **Input Section**
   - Large text input field with placeholder "粘贴视频链接..."
   - Paste button (📋) on right side of input
   - Supported platforms shown below: B站 / YouTube / 小红书 / 抖音 icons
   - Or divider: "—— 或者 ——"
   - "手动录入" text link

3. **AI Model Selector** (collapsible, advanced)
   - Default: "智能选择 (推荐)" — auto-routes based on content
   - Expandable dropdown to manually pick: GPT-4o / Claude / 通义千问 / etc.
   - Small cost estimate next to each option

4. **Parse Button**
   - Full-width gradient button: "🔍 开始解析"
   - Disabled state until valid URL entered

5. **Parsing Progress** (replaces input section after submit)
   - Multi-step progress indicator (vertical timeline style):
     - ✅ Step 1: 识别平台 — "B站视频"
     - ✅ Step 2: 抓取信息 — "已获取字幕和描述"
     - 🔄 Step 3: AI分析中 — animated spinner + "正在提取食材和步骤..."
     - ⏳ Step 4: 推断模糊用量
     - ⏳ Step 5: 生成菜谱
   - Cost tracker in corner: "本次预估 ¥0.05"
   - Cancel button available

6. **Parse Result Preview** (after completion)
   - Success celebration: subtle confetti animation or ✨ icon
   - Recipe name (large, editable)
   - Source link (clickable, shows platform icon + "查看原视频")
   - Confidence score: "AI置信度 92%" with progress ring

   **Ingredients Section (editable table):**
   | 食材 | 用量 | 单位 | 类型 | AI推断 |
   | 猪肉 | 300 | 克 | 主料 | — |
   | 葱花 | 15 | 克 | 辅料 | 🤖 (原文: "适量") |

   - Each row editable inline
   - "🤖" badge on AI-inferred values, tap to see original text
   - "+ 添加食材" row at bottom
   - Swipe row to delete

   **Steps Section (editable list):**
   - Numbered steps with description
   - Each step shows: fire level tag (大火/中火/小火), duration badge (5分钟)
   - Video timestamp link if available: "📹 02:35" — jumps to source video
   - Drag handle to reorder steps

   **Action Buttons:**
   - "保存菜谱" — primary gradient button (full width)
   - "重新解析" — text link below

---

### PAGE 4: Recipe Detail (菜谱详情页)

**Purpose:** Full recipe view with cooking mode entry point.

**Layout:**

1. **Hero Section**
   - Full-width cover image (or gradient placeholder if no image)
   - Overlay at bottom: recipe name, category tag
   - Back button (top left), share button, edit button (top right)
   - Source video link button: "📹 观看原视频"

2. **Info Bar**
   - Horizontal row of metrics:
     - 🕐 30分钟 | ⭐⭐ 中等 | 👥 2人份 | 🤖 AI解析
   - People count adjuster (stepper) — adjusts all quantities in real-time

3. **Tab Bar** (sticky when scrolling)
   - [食材] [步骤] [我的版本]

4. **Ingredients Tab**
   - Grouped by type: 主料 / 辅料 / 调料
   - Each item: name, quantity (scaled by people count), unit
   - AI-inferred items have subtle highlight + tooltip
   - "一键加入购物清单" button at bottom

5. **Steps Tab**
   - Vertical numbered list
   - Each step: step number circle, description text, duration badge, fire level
   - Video timestamp link if available
   - Tips highlighted in colored callout box

6. **My Version Tab**
   - Shows user's adjustments (e.g., "我觉得盐放200克就够了")
   - Edit mode for personal notes and quantity tweaks
   - If no adjustments: "烹饪后记录你的调整，打造专属版本"

7. **Bottom Fixed Bar**
   - "🍳 开始烹饪" button (enters cooking mode — future feature)
   - "🛒 加入购物清单" secondary button

---

### PAGE 5: Shopping List (购物清单)

**Purpose:** Consolidated, checkable grocery list generated from selected meals.

**Layout:**

1. **Header**
   - "购物清单" title
   - Date selector: "今天" / "本周" toggle
   - Share button (export as text)

2. **Summary Card**
   - "今天 3 道菜, 共需 15 样食材"
   - Related meals shown as small chips: [红烧肉] [西红柿炒蛋] [紫菜汤]
   - Tap chip to see which items belong to which dish

3. **Shopping Items** (grouped by category)
   - **蔬菜类**
     - ☐ 西红柿 — 3个 (来自: 西红柿炒蛋)
     - ☐ 小葱 — 4根 (来自: 红烧肉, 紫菜汤) ← merged indicator
   - **肉类**
     - ☐ 五花肉 — 500g (来自: 红烧肉)
   - **调料类**
     - ☐ 生抽 — 30ml (来自: 红烧肉)
     - ☐ 老抽 — 15ml (来自: 红烧肉)

   - Tap checkbox to mark as purchased (strikethrough + move to bottom)
   - AI-merged items show merge indicator: "已合并2道菜的用量"
   - Quantity adjustable inline

4. **Progress Indicator**
   - "已买 5/15" with progress bar at top of list
   - Satisfying animation when all items checked

5. **Bottom Bar**
   - "清空已买" — secondary action
   - "导出清单" — share as text / copy to clipboard

---

### PAGE 6: Meal Planning (选菜/菜单规划)

**Purpose:** Select what to cook, with random and AI-powered suggestions.

**Layout:**

1. **Header**: "选菜" + calendar icon

2. **Date & People**
   - Date picker (default: today)
   - People count stepper

3. **Selection Methods** (3 cards in a row)
   - 📖 "从菜谱库选" — browse library
   - 🎲 "随机推荐" — random pick
   - 🤖 "AI智能推荐" — AI powered

4. **Random Pick Mode**
   - Slot machine / roulette animation
   - Shows one recipe card spinning, landing on result
   - "换一个" / "就它了!" buttons
   - Filter chips: category, difficulty, max cooking time

5. **AI Recommendation Mode**
   - Input area: optional context ("今天想吃清淡的" / "冰箱有鸡胸肉和西兰花")
   - AI generates 3-5 recommendations with reasons:
     - 🥗 "清炒时蔬" — "应季蔬菜，清淡健康，烹饪简单"
     - 🍲 "番茄牛腩" — "蛋白质丰富，近2周没吃过"
   - Each recommendation has: Accept / Reject / Swap buttons
   - "AI觉得这样搭配营养均衡 💪" — overall assessment

6. **Selected Meals Preview**
   - Bottom sheet showing today's selected meals
   - Drag to reorder (lunch vs dinner)
   - "确认菜单 → 生成购物清单" CTA

---

### PAGE 7: Settings (设置页)

**Purpose:** AI configuration, taste preferences, and account settings.

**Layout:**

1. **AI Model Settings**
   - Default model selector (dropdown)
   - API Key configuration per provider
     - Each provider: name, key input (masked), test connection button
   - Custom endpoint: URL + API Key + model name
   - Cost tracking summary: "本月AI消耗 ¥12.50"

2. **Taste Profile (口味档案)**
   - Slider scales for:
     - 辣度偏好: 不辣 ←→ 超辣
     - 甜度偏好: 不甜 ←→ 很甜
     - 咸度偏好: 清淡 ←→ 重口
     - 油腻偏好: 清爽 ←→ 浓郁
   - Visual flavor radar chart showing profile shape

3. **Dietary Settings**
   - 忌口/过敏: multi-select chips (海鲜 / 花生 / 乳制品 / 麸质 / ...)
   - 饮食目标: radio (均衡 / 减脂 / 增肌 / 低碳水)
   - Custom restrictions text input

4. **App Settings**
   - Theme (follow system / light / dark)
   - Language
   - Cache management
   - About / Version

---

## 5. Key User Flows (Interaction Diagrams)

### Flow 1: Video to Recipe
```
[Paste Link] → [Select AI Model (optional)] → [Start Parse]
    → [Progress: Extract → Analyze → Infer] → [Preview Result]
    → [Edit/Confirm] → [Save to Library] → [Done! 🎉]
```

### Flow 2: Daily Meal Planning
```
[Home: Select Date] → [Choose Method: Browse/Random/AI]
    → [Pick Meals] → [Set People Count]
    → [Confirm Menu] → [Auto-Generate Shopping List]
    → [Go Shopping with Checklist] → [Mark Items Bought]
```

### Flow 3: AI Recommendation
```
[Tap "AI帮我选"] → [Optional: Add Context/Constraints]
    → [AI Generates 3-5 Suggestions with Reasons]
    → [Accept/Reject/Swap Each] → [Confirm Selection]
    → [Add to Today's Menu]
```

---

## 6. Component Library Hints

These reusable components should be designed as a system:

- **RecipeCard** — used in library, home, recommendation results
- **IngredientRow** — used in recipe detail, parse preview, shopping list
- **StepCard** — used in recipe detail, parse preview
- **PeopleCounter** — stepper widget, used in home, detail, planning
- **CategoryChip** — used in library, planning, filter
- **AIStatusBadge** — "🤖 AI推断" badge, used across multiple pages
- **ProgressTimeline** — vertical step indicator for parse progress
- **MealCard** — compact horizontal card for today's menu
- **EmptyState** — illustration + message + CTA pattern

---

## 7. Responsive Breakpoints

- **Mobile (primary):** 375px - 428px width (iPhone-centric)
- **Tablet:** 768px - 1024px (2-column layout adaptation)
- **Desktop:** 1280px+ (3-column layout, sidebar navigation replaces bottom nav)

Mobile-first design. All pages should be designed for mobile first, then indicate how they adapt for larger screens.

---

## 8. Accessibility & Special States

- **Loading states:** Skeleton screens (not spinners) for content loading
- **Error states:** Friendly illustration + retry button + explanation
- **Empty states:** Custom illustration + encouraging message + primary CTA
- **Offline state:** Banner "离线模式 — 菜谱数据仍可查看" with sync indicator
- **AI processing:** Animated dots or pulse effect, never just a static spinner

---

## 9. Design Deliverables Checklist

For Stitch, please generate:
- [ ] All 7 pages in mobile (375px width) layout
- [ ] Key components in isolation (for Figma component library)
- [ ] Color palette and typography scale
- [ ] Icon style reference (rounded, filled, playful)
- [ ] At least 2 illustration style frames (empty states, onboarding)
- [ ] Light theme (primary) + Dark theme variant for Home page
