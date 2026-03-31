"""用户模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum as SAEnum
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class GenderEnum(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    phone = Column(String(20), unique=True, nullable=False, index=True, comment="手机号")
    nickname = Column(String(50), default="食光用户", comment="昵称")
    avatar_url = Column(String(500), default="", comment="头像URL")
    gender = Column(SAEnum(GenderEnum), nullable=True, comment="性别")
    bio = Column(String(200), default="", comment="个人简介")

    # 口味偏好
    taste_preferences = Column(Text, default="[]", comment="口味偏好JSON")
    dietary_restrictions = Column(Text, default="[]", comment="饮食限制JSON")
    allergens = Column(Text, default="[]", comment="过敏原JSON")
    cuisine_preferences = Column(Text, default="[]", comment="菜系偏好JSON")
    cooking_skill_level = Column(String(20), default="beginner", comment="烹饪水平")
    default_servings = Column(Integer, default=2, comment="默认用餐人数")

    # 账号状态
    is_active = Column(Boolean, default=True, comment="是否激活")
    is_vip = Column(Boolean, default=False, comment="是否VIP")
    last_login_at = Column(DateTime, nullable=True, comment="最后登录时间")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 第三方登录
    wechat_openid = Column(String(100), unique=True, nullable=True, comment="微信OpenID")
    weibo_uid = Column(String(100), unique=True, nullable=True, comment="微博UID")
    email = Column(String(100), unique=True, nullable=True, comment="邮箱")

    # Relationships
    recipes = relationship("Recipe", back_populates="author", lazy="selectin")
    meal_plans = relationship("MealPlan", back_populates="user", lazy="selectin")
    shopping_lists = relationship("ShoppingList", back_populates="user", lazy="selectin")

    def __repr__(self):
        return f"<User(id={self.id}, phone={self.phone}, nickname={self.nickname})>"
