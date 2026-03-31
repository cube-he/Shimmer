"""用户收藏模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, DateTime, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from app.core.database import Base


class UserFavorite(Base):
    __tablename__ = "user_favorites"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, comment="收藏时间")

    # Relationships
    user = relationship("User", backref="favorites")
    recipe = relationship("Recipe", backref="favorited_by")

    __table_args__ = (
        UniqueConstraint("user_id", "recipe_id", name="uq_user_recipe_favorite"),
        Index("ix_favorites_user_id", "user_id"),
        Index("ix_favorites_recipe_id", "recipe_id"),
    )

    def __repr__(self):
        return f"<UserFavorite(user_id={self.user_id}, recipe_id={self.recipe_id})>"
