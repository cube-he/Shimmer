"""购物清单模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class ShoppingList(Base):
    __tablename__ = "shopping_lists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True, comment="用户ID")

    name = Column(String(100), default="本周购物清单", comment="清单名称")
    meal_plan_id = Column(Integer, ForeignKey("meal_plans.id"), nullable=True, comment="关联膳食计划")
    is_active = Column(Boolean, default=True, comment="是否当前清单")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="shopping_lists")
    items = relationship("ShoppingListItem", back_populates="shopping_list", cascade="all, delete-orphan", lazy="selectin")

    def __repr__(self):
        return f"<ShoppingList(id={self.id}, name={self.name})>"


class ShoppingListItem(Base):
    __tablename__ = "shopping_list_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    shopping_list_id = Column(Integer, ForeignKey("shopping_lists.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String(100), nullable=False, comment="食材名称")
    amount = Column(String(50), default="", comment="数量")
    unit = Column(String(20), default="", comment="单位")
    category = Column(String(50), default="其他", comment="分类: 蔬菜类/肉类/调料类/水果类/其他")

    is_purchased = Column(Boolean, default=False, comment="是否已购买")
    price = Column(Float, default=0, comment="预估价格")
    note = Column(String(200), default="", comment="备注")

    # 来源追踪
    source_recipe_id = Column(Integer, ForeignKey("recipes.id"), nullable=True, comment="来源食谱")

    sort_order = Column(Integer, default=0, comment="排序")
    created_at = Column(DateTime, default=datetime.utcnow)

    shopping_list = relationship("ShoppingList", back_populates="items")
    source_recipe = relationship("Recipe")

    def __repr__(self):
        return f"<ShoppingListItem(name={self.name}, purchased={self.is_purchased})>"
