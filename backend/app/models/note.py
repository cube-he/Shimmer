"""食谱笔记/评论模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, Float, ForeignKey, Boolean, Index
from sqlalchemy.orm import relationship
from app.core.database import Base


class RecipeNote(Base):
    __tablename__ = "recipe_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)

    # 笔记内容
    content = Column(Text, nullable=False, comment="笔记内容")
    rating = Column(Float, nullable=True, comment="评分 1-5")
    image_urls = Column(Text, default="[]", comment="图片URLs JSON")

    # 烹饪记录
    actual_cook_time = Column(Integer, nullable=True, comment="实际烹饪时间(分钟)")
    actual_servings = Column(Integer, nullable=True, comment="实际份量")
    difficulty_feedback = Column(String(20), nullable=True, comment="难度反馈: easier/same/harder")

    # 状态
    is_public = Column(Boolean, default=True, comment="是否公开")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # Relationships
    user = relationship("User", backref="notes")
    recipe = relationship("Recipe", backref="notes")

    __table_args__ = (
        Index("ix_notes_user_id", "user_id"),
        Index("ix_notes_recipe_id", "recipe_id"),
        Index("ix_notes_created_at", "created_at"),
    )

    def __repr__(self):
        return f"<RecipeNote(id={self.id}, user_id={self.user_id}, recipe_id={self.recipe_id})>"
