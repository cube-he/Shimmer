"""add favorites and notes tables

Revision ID: 002
Revises: 001
Create Date: 2026-03-31 16:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create user_favorites table
    op.create_table(
        'user_favorites',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('recipe_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True, comment='收藏时间'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['recipe_id'], ['recipes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'recipe_id', name='uq_user_recipe_favorite'),
        sa.Index('ix_favorites_user_id', 'user_id'),
        sa.Index('ix_favorites_recipe_id', 'recipe_id'),
    )

    # Create recipe_notes table
    op.create_table(
        'recipe_notes',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('recipe_id', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False, comment='笔记内容'),
        sa.Column('rating', sa.Float(), nullable=True, comment='评分 1-5'),
        sa.Column('image_urls', sa.Text(), nullable=True, server_default='[]', comment='图片URLs JSON'),
        sa.Column('actual_cook_time', sa.Integer(), nullable=True, comment='实际烹饪时间(分钟)'),
        sa.Column('actual_servings', sa.Integer(), nullable=True, comment='实际份量'),
        sa.Column('difficulty_feedback', sa.String(20), nullable=True, comment='难度反馈: easier/same/harder'),
        sa.Column('is_public', sa.Boolean(), nullable=True, server_default='1', comment='是否公开'),
        sa.Column('created_at', sa.DateTime(), nullable=True, comment='创建时间'),
        sa.Column('updated_at', sa.DateTime(), nullable=True, comment='更新时间'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['recipe_id'], ['recipes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_notes_user_id', 'user_id'),
        sa.Index('ix_notes_recipe_id', 'recipe_id'),
        sa.Index('ix_notes_created_at', 'created_at'),
    )


def downgrade() -> None:
    op.drop_table('recipe_notes')
    op.drop_table('user_favorites')
