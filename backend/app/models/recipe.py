"""食谱模型"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, Text, Float,
    ForeignKey, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class DifficultyEnum(str, enum.Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class RecipeSourceEnum(str, enum.Enum):
    MANUAL = "manual"       # 手动输入
    AI_GENERATED = "ai"     # AI 生成
    IMPORTED = "imported"   # 链接导入
    PHOTO = "photo"         # 拍照识别


class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True, comment="作者ID")

    # 基本信息
    title = Column(String(200), nullable=False, comment="食谱名称")
    description = Column(Text, default="", comment="食谱简介")
    cover_image_url = Column(String(500), default="", comment="封面图片URL")

    # 分类与标签
    category = Column(String(50), default="", comment="分类: 早餐/午餐/晚餐/甜品/汤品/沙拉")
    tags = Column(Text, default="[]", comment="标签JSON: LOW CARB, HIGH PROTEIN等")
    cuisine_type = Column(String(50), default="", comment="菜系: 中餐/西餐/日料等")

    # 烹饪信息
    prep_time = Column(Integer, default=0, comment="准备时间(分钟)")
    cook_time = Column(Integer, default=0, comment="烹饪时间(分钟)")
    total_time = Column(Integer, default=0, comment="总时间(分钟)")
    servings = Column(Integer, default=2, comment="份量(人数)")
    difficulty = Column(SAEnum(DifficultyEnum), default=DifficultyEnum.MEDIUM, comment="难度")

    # 营养信息
    calories = Column(Float, default=0, comment="热量(kcal)")
    protein = Column(Float, default=0, comment="蛋白质(g)")
    carbs = Column(Float, default=0, comment="碳水化合物(g)")
    fat = Column(Float, default=0, comment="脂肪(g)")
    fiber = Column(Float, default=0, comment="膳食纤维(g)")

    # 来源
    source = Column(SAEnum(RecipeSourceEnum), default=RecipeSourceEnum.MANUAL, comment="来源")
    source_url = Column(String(500), default="", comment="原始链接")

    # AI 相关
    ai_recommendation_reason = Column(Text, default="", comment="AI推荐理由")
    ai_nutrition_analysis = Column(Text, default="", comment="AI营养分析JSON")

    # 状态
    is_public = Column(Boolean, default=True, comment="是否公开")
    is_featured = Column(Boolean, default=False, comment="是否精选")
    view_count = Column(Integer, default=0, comment="浏览次数")
    cook_count = Column(Integer, default=0, comment="做过次数")
    favorite_count = Column(Integer, default=0, comment="收藏次数")

    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # Relationships
    author = relationship("User", back_populates="recipes")
    ingredients = relationship("RecipeIngredient", back_populates="recipe", cascade="all, delete-orphan", lazy="selectin")
    steps = relationship("CookingStep", back_populates="recipe", cascade="all, delete-orphan", order_by="CookingStep.step_number", lazy="selectin")

    def __repr__(self):
        return f"<Recipe(id={self.id}, title={self.title})>"


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String(100), nullable=False, comment="食材名称")
    amount = Column(String(50), default="", comment="用量")
    unit = Column(String(20), default="", comment="单位")
    category = Column(String(20), default="main", comment="分类: main主料/seasoning辅料")
    is_optional = Column(Boolean, default=False, comment="是否可选")
    substitute = Column(String(100), default="", comment="替代品建议")

    sort_order = Column(Integer, default=0, comment="排序")
    created_at = Column(DateTime, default=datetime.utcnow)

    recipe = relationship("Recipe", back_populates="ingredients")

    def __repr__(self):
        return f"<RecipeIngredient(name={self.name}, amount={self.amount}{self.unit})>"


class CookingStep(Base):
    __tablename__ = "cooking_steps"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False, index=True)

    step_number = Column(Integer, nullable=False, comment="步骤编号")
    instruction = Column(Text, nullable=False, comment="步骤说明")
    image_url = Column(String(500), default="", comment="步骤图片")
    duration = Column(Integer, default=0, comment="预计时间(分钟)")
    tip = Column(Text, default="", comment="食光小贴士")

    # AI 补充
    ai_enhanced = Column(Boolean, default=False, comment="是否AI增强")
    ai_tip = Column(Text, default="", comment="AI智能提示")

    created_at = Column(DateTime, default=datetime.utcnow)

    recipe = relationship("Recipe", back_populates="steps")

    def __repr__(self):
        return f"<CookingStep(recipe_id={self.recipe_id}, step={self.step_number})>"
