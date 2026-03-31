"""initial tables

Revision ID: 001
Revises:
Create Date: 2026-03-31 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import text


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=False, comment='手机号'),
        sa.Column('nickname', sa.String(length=50), nullable=True, server_default='食光用户', comment='昵称'),
        sa.Column('avatar_url', sa.String(length=500), nullable=True, server_default='', comment='头像URL'),
        sa.Column('gender', sa.Enum('male', 'female', 'other', name='genderenum'), nullable=True, comment='性别'),
        sa.Column('bio', sa.String(length=200), nullable=True, server_default='', comment='个人简介'),
        sa.Column('taste_preferences', sa.Text(), nullable=True, server_default='[]', comment='口味偏好JSON'),
        sa.Column('dietary_restrictions', sa.Text(), nullable=True, server_default='[]', comment='饮食限制JSON'),
        sa.Column('allergens', sa.Text(), nullable=True, server_default='[]', comment='过敏原JSON'),
        sa.Column('cuisine_preferences', sa.Text(), nullable=True, server_default='[]', comment='菜系偏好JSON'),
        sa.Column('cooking_skill_level', sa.String(length=20), nullable=True, server_default='beginner', comment='烹饪水平'),
        sa.Column('default_servings', sa.Integer(), nullable=True, server_default='2', comment='默认用餐人数'),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default='1', comment='是否激活'),
        sa.Column('is_vip', sa.Boolean(), nullable=True, server_default='0', comment='是否VIP'),
        sa.Column('last_login_at', sa.DateTime(), nullable=True, comment='最后登录时间'),
        sa.Column('created_at', sa.DateTime(), nullable=True, comment='创建时间'),
        sa.Column('updated_at', sa.DateTime(), nullable=True, comment='更新时间'),
        sa.Column('wechat_openid', sa.String(length=100), nullable=True, comment='微信OpenID'),
        sa.Column('weibo_uid', sa.String(length=100), nullable=True, comment='微博UID'),
        sa.Column('email', sa.String(length=100), nullable=True, comment='邮箱'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('phone'),
        sa.UniqueConstraint('wechat_openid'),
        sa.UniqueConstraint('weibo_uid'),
        sa.UniqueConstraint('email'),
        sa.Index('ix_users_phone', 'phone'),
    )

    # Create recipes table
    op.create_table(
        'recipes',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('author_id', sa.Integer(), nullable=False, comment='作者ID'),
        sa.Column('title', sa.String(length=200), nullable=False, comment='食谱名称'),
        sa.Column('description', sa.Text(), nullable=True, server_default='', comment='食谱简介'),
        sa.Column('cover_image_url', sa.String(length=500), nullable=True, server_default='', comment='封面图片URL'),
        sa.Column('category', sa.String(length=50), nullable=True, server_default='', comment='分类: 早餐/午餐/晚餐/甜品/汤品/沙拉'),
        sa.Column('tags', sa.Text(), nullable=True, server_default='[]', comment='标签JSON: LOW CARB, HIGH PROTEIN等'),
        sa.Column('cuisine_type', sa.String(length=50), nullable=True, server_default='', comment='菜系: 中餐/西餐/日料等'),
        sa.Column('prep_time', sa.Integer(), nullable=True, server_default='0', comment='准备时间(分钟)'),
        sa.Column('cook_time', sa.Integer(), nullable=True, server_default='0', comment='烹饪时间(分钟)'),
        sa.Column('total_time', sa.Integer(), nullable=True, server_default='0', comment='总时间(分钟)'),
        sa.Column('servings', sa.Integer(), nullable=True, server_default='2', comment='份量(人数)'),
        sa.Column('difficulty', sa.Enum('easy', 'medium', 'hard', name='difficultyenum'), nullable=True, server_default='medium', comment='难度'),
        sa.Column('calories', sa.Float(), nullable=True, server_default='0', comment='热量(kcal)'),
        sa.Column('protein', sa.Float(), nullable=True, server_default='0', comment='蛋白质(g)'),
        sa.Column('carbs', sa.Float(), nullable=True, server_default='0', comment='碳水化合物(g)'),
        sa.Column('fat', sa.Float(), nullable=True, server_default='0', comment='脂肪(g)'),
        sa.Column('fiber', sa.Float(), nullable=True, server_default='0', comment='膳食纤维(g)'),
        sa.Column('source', sa.Enum('manual', 'ai', 'imported', 'photo', name='recipesourceenum'), nullable=True, server_default='manual', comment='来源'),
        sa.Column('source_url', sa.String(length=500), nullable=True, server_default='', comment='原始链接'),
        sa.Column('ai_recommendation_reason', sa.Text(), nullable=True, server_default='', comment='AI推荐理由'),
        sa.Column('ai_nutrition_analysis', sa.Text(), nullable=True, server_default='', comment='AI营养分析JSON'),
        sa.Column('is_public', sa.Boolean(), nullable=True, server_default='1', comment='是否公开'),
        sa.Column('is_featured', sa.Boolean(), nullable=True, server_default='0', comment='是否精选'),
        sa.Column('view_count', sa.Integer(), nullable=True, server_default='0', comment='浏览次数'),
        sa.Column('cook_count', sa.Integer(), nullable=True, server_default='0', comment='做过次数'),
        sa.Column('favorite_count', sa.Integer(), nullable=True, server_default='0', comment='收藏次数'),
        sa.Column('created_at', sa.DateTime(), nullable=True, comment='创建时间'),
        sa.Column('updated_at', sa.DateTime(), nullable=True, comment='更新时间'),
        sa.ForeignKeyConstraint(['author_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_recipes_author_id', 'author_id'),
    )

    # Create recipe_ingredients table
    op.create_table(
        'recipe_ingredients',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('recipe_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False, comment='食材名称'),
        sa.Column('amount', sa.String(length=50), nullable=True, server_default='', comment='用量'),
        sa.Column('unit', sa.String(length=20), nullable=True, server_default='', comment='单位'),
        sa.Column('category', sa.String(length=20), nullable=True, server_default='main', comment='分类: main主料/seasoning辅料'),
        sa.Column('is_optional', sa.Boolean(), nullable=True, server_default='0', comment='是否可选'),
        sa.Column('substitute', sa.String(length=100), nullable=True, server_default='', comment='替代品建议'),
        sa.Column('sort_order', sa.Integer(), nullable=True, server_default='0', comment='排序'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['recipe_id'], ['recipes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_recipe_ingredients_recipe_id', 'recipe_id'),
    )

    # Create cooking_steps table
    op.create_table(
        'cooking_steps',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('recipe_id', sa.Integer(), nullable=False),
        sa.Column('step_number', sa.Integer(), nullable=False, comment='步骤编号'),
        sa.Column('instruction', sa.Text(), nullable=False, comment='步骤说明'),
        sa.Column('image_url', sa.String(length=500), nullable=True, server_default='', comment='步骤图片'),
        sa.Column('duration', sa.Integer(), nullable=True, server_default='0', comment='预计时间(分钟)'),
        sa.Column('tip', sa.Text(), nullable=True, server_default='', comment='食光小贴士'),
        sa.Column('ai_enhanced', sa.Boolean(), nullable=True, server_default='0', comment='是否AI增强'),
        sa.Column('ai_tip', sa.Text(), nullable=True, server_default='', comment='AI智能提示'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['recipe_id'], ['recipes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_cooking_steps_recipe_id', 'recipe_id'),
    )

    # Create meal_plans table
    op.create_table(
        'meal_plans',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False, comment='用户ID'),
        sa.Column('name', sa.String(length=100), nullable=True, server_default='', comment='计划名称'),
        sa.Column('week_start', sa.Date(), nullable=False, comment='周起始日期'),
        sa.Column('week_end', sa.Date(), nullable=False, comment='周结束日期'),
        sa.Column('servings', sa.Integer(), nullable=True, server_default='2', comment='用餐人数'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_meal_plans_user_id', 'user_id'),
    )

    # Create meal_plan_items table
    op.create_table(
        'meal_plan_items',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('meal_plan_id', sa.Integer(), nullable=False),
        sa.Column('recipe_id', sa.Integer(), nullable=False),
        sa.Column('plan_date', sa.Date(), nullable=False, comment='计划日期'),
        sa.Column('meal_type', sa.Enum('breakfast', 'lunch', 'dinner', 'snack', name='mealtypeenum'), nullable=False, comment='餐次'),
        sa.Column('sort_order', sa.Integer(), nullable=True, server_default='0', comment='排序'),
        sa.Column('note', sa.String(length=200), nullable=True, server_default='', comment='备注'),
        sa.Column('is_completed', sa.Boolean(), nullable=True, server_default='0', comment='是否已完成'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['meal_plan_id'], ['meal_plans.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['recipe_id'], ['recipes.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_meal_plan_items_meal_plan_id', 'meal_plan_id'),
        sa.Index('ix_meal_plan_items_recipe_id', 'recipe_id'),
    )

    # Create shopping_lists table
    op.create_table(
        'shopping_lists',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False, comment='用户ID'),
        sa.Column('name', sa.String(length=100), nullable=True, server_default='本周购物清单', comment='清单名称'),
        sa.Column('meal_plan_id', sa.Integer(), nullable=True, comment='关联膳食计划'),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default='1', comment='是否当前清单'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['meal_plan_id'], ['meal_plans.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_shopping_lists_user_id', 'user_id'),
    )

    # Create shopping_list_items table
    op.create_table(
        'shopping_list_items',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('shopping_list_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False, comment='食材名称'),
        sa.Column('amount', sa.String(length=50), nullable=True, server_default='', comment='数量'),
        sa.Column('unit', sa.String(length=20), nullable=True, server_default='', comment='单位'),
        sa.Column('category', sa.String(length=50), nullable=True, server_default='其他', comment='分类: 蔬菜类/肉类/调料类/水果类/其他'),
        sa.Column('is_purchased', sa.Boolean(), nullable=True, server_default='0', comment='是否已购买'),
        sa.Column('price', sa.Float(), nullable=True, server_default='0', comment='预估价格'),
        sa.Column('note', sa.String(length=200), nullable=True, server_default='', comment='备注'),
        sa.Column('source_recipe_id', sa.Integer(), nullable=True, comment='来源食谱'),
        sa.Column('sort_order', sa.Integer(), nullable=True, server_default='0', comment='排序'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['shopping_list_id'], ['shopping_lists.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['source_recipe_id'], ['recipes.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_shopping_list_items_shopping_list_id', 'shopping_list_id'),
    )


def downgrade() -> None:
    # Drop all tables in reverse order of creation
    op.drop_table('shopping_list_items')
    op.drop_table('shopping_lists')
    op.drop_table('meal_plan_items')
    op.drop_table('meal_plans')
    op.drop_table('cooking_steps')
    op.drop_table('recipe_ingredients')
    op.drop_table('recipes')
    op.drop_table('users')
