"""膳食计划模型"""
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, DateTime, Date, Boolean, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class MealTypeEnum(str, enum.Enum):
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK = "snack"


class MealPlan(Base):
    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True, comment="用户ID")

    name = Column(String(100), default="", comment="计划名称")
    week_start = Column(Date, nullable=False, comment="周起始日期")
    week_end = Column(Date, nullable=False, comment="周结束日期")
    servings = Column(Integer, default=2, comment="用餐人数")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="meal_plans")
    items = relationship("MealPlanItem", back_populates="meal_plan", cascade="all, delete-orphan", lazy="selectin")

    def __repr__(self):
        return f"<MealPlan(id={self.id}, week_start={self.week_start})>"


class MealPlanItem(Base):
    __tablename__ = "meal_plan_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    meal_plan_id = Column(Integer, ForeignKey("meal_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id"), nullable=False, index=True)

    plan_date = Column(Date, nullable=False, comment="计划日期")
    meal_type = Column(SAEnum(MealTypeEnum), nullable=False, comment="餐次")
    sort_order = Column(Integer, default=0, comment="排序")
    note = Column(String(200), default="", comment="备注")
    is_completed = Column(Boolean, default=False, comment="是否已完成")

    created_at = Column(DateTime, default=datetime.utcnow)

    meal_plan = relationship("MealPlan", back_populates="items")
    recipe = relationship("Recipe")

    def __repr__(self):
        return f"<MealPlanItem(date={self.plan_date}, meal={self.meal_type})>"
