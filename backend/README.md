# 食光 (Shimmer) 后端服务

AI 智能烹饪助手 - 后端 API 服务

## 技术栈

- **框架**: Python 3.12 + FastAPI
- **数据库**: MySQL 8.0 + Redis 7
- **ORM**: SQLAlchemy 2.0 (async)
- **迁移**: Alembic
- **AI**: OpenAI API (GPT-4o)
- **认证**: JWT (手机号 + 验证码)
- **容器化**: Docker + Docker Compose

## 项目结构

```
backend/
├── app/
│   ├── api/v1/endpoints/    # API 接口层
│   │   ├── auth.py          # 认证 (登录/注册/验证码)
│   │   ├── users.py         # 用户管理
│   │   ├── recipes.py       # 食谱 CRUD
│   │   ├── meal_plans.py    # 膳食计划
│   │   ├── shopping_lists.py # 购物清单
│   │   └── ai.py            # AI 功能
│   ├── core/                # 核心配置
│   │   ├── config.py        # 环境配置
│   │   ├── database.py      # 数据库连接
│   │   ├── redis.py         # Redis 连接
│   │   └── security.py      # JWT 认证
│   ├── models/              # 数据模型
│   │   ├── user.py          # 用户
│   │   ├── recipe.py        # 食谱 + 食材 + 步骤
│   │   ├── meal_plan.py     # 膳食计划
│   │   └── shopping_list.py # 购物清单
│   ├── schemas/             # Pydantic 校验
│   ├── services/            # 业务逻辑
│   │   └── ai_service.py    # OpenAI 集成
│   └── utils/               # 工具类
│       └── sms.py           # 短信验证码
├── alembic/                 # 数据库迁移
├── tests/                   # 单元测试
├── docker-compose.yml       # 容器编排
├── Dockerfile
├── requirements.txt
└── .env.example             # 环境变量模板
```

## 快速启动

### 方式一: Docker Compose (推荐)

```bash
# 1. 复制环境变量
cp .env.example .env
# 编辑 .env 填入 OpenAI API Key 等配置

# 2. 启动所有服务
docker-compose up -d

# 3. 运行数据库迁移
docker-compose exec api alembic upgrade head

# 4. 访问 API 文档
open http://localhost:8000/docs
```

### 方式二: 本地开发

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 确保 MySQL 和 Redis 已运行
# MySQL: localhost:3306, Redis: localhost:6379

# 3. 配置环境变量
cp .env.example .env

# 4. 初始化数据库
alembic upgrade head

# 5. 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API 文档

启动后访问:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API 概览

| 模块 | 路径 | 说明 |
|------|------|------|
| 认证 | POST /api/v1/auth/send-code | 发送验证码 |
| 认证 | POST /api/v1/auth/login | 手机号登录 |
| 用户 | GET /api/v1/users/me | 获取个人信息 |
| 用户 | PUT /api/v1/users/me/preferences | 更新口味偏好 |
| 食谱 | GET /api/v1/recipes | 食谱列表(分页/筛选) |
| 食谱 | POST /api/v1/recipes | 创建食谱 |
| 食谱 | GET /api/v1/recipes/{id} | 食谱详情 |
| 膳食 | GET /api/v1/meal-plans/current | 本周膳食计划 |
| 膳食 | POST /api/v1/meal-plans/{id}/items | 添加菜品到计划 |
| 清单 | GET /api/v1/shopping-lists/active | 当前购物清单 |
| 清单 | POST /api/v1/shopping-lists/generate-from-plan | 从计划生成清单 |
| AI | POST /api/v1/ai/recommend | AI 智能推荐 |
| AI | POST /api/v1/ai/parse-recipe | AI 解析食谱 |
| AI | POST /api/v1/ai/nutrition-analysis | AI 营养分析 |

## 数据库模型

- **User**: 用户信息、口味偏好、过敏原、第三方登录
- **Recipe**: 食谱基本信息、营养数据、AI 标注
- **RecipeIngredient**: 食材(主料/辅料)
- **CookingStep**: 烹饪步骤(含 AI 增强提示)
- **MealPlan / MealPlanItem**: 周膳食计划
- **ShoppingList / ShoppingListItem**: 购物清单(支持从计划自动生成)
