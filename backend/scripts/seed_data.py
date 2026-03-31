"""种子数据脚本 - 填充示例食谱和测试用户"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.core.database import AsyncSessionLocal, engine, Base
from app.models.user import User
from app.models.recipe import Recipe, RecipeIngredient, CookingStep


async def seed():
    """插入种子数据"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # 检查是否已有数据
        result = await db.execute(text("SELECT COUNT(*) FROM users"))
        count = result.scalar()
        if count > 0:
            print("数据库已有数据，跳过种子数据插入")
            return

        print("开始插入种子数据...")

        # === 创建测试用户 ===
        user = User(
            phone="13800138000",
            nickname="食光体验官",
            bio="热爱烹饪，探索美食的乐趣",
            taste_preferences='["微辣", "清淡", "酸甜"]',
            dietary_restrictions='[]',
            allergens='[]',
            cuisine_preferences='["中餐", "日料", "西餐"]',
            cooking_skill_level="intermediate",
            default_servings=2,
        )
        db.add(user)
        await db.flush()
        print(f"  创建用户: {user.nickname} ({user.phone})")

        # === 食谱 1: 香烤时蔬能量碗 ===
        recipe1 = Recipe(
            author_id=user.id,
            title="香烤时蔬能量碗",
            description="应季蔬菜，清淡健康。富含膳食纤维，平衡周末的油腻感。",
            category="午餐",
            tags='["LOW CARB", "健康轻食"]',
            cuisine_type="西餐",
            prep_time=15,
            cook_time=25,
            total_time=40,
            servings=2,
            difficulty="easy",
            calories=320,
            protein=12,
            carbs=35,
            fat=8,
            fiber=9,
            source="ai",
            ai_recommendation_reason="应季蔬菜，清淡健康。富含膳食纤维，平衡周末的油腻感。",
            is_featured=True,
        )
        db.add(recipe1)
        await db.flush()

        for i, (name, amount, unit, cat) in enumerate([
            ("西兰花", "200", "g", "main"),
            ("彩椒", "1", "个", "main"),
            ("樱桃番茄", "10", "颗", "main"),
            ("鹰嘴豆", "100", "g", "main"),
            ("牛油果", "1", "个", "main"),
            ("橄榄油", "2", "勺", "seasoning"),
            ("柠檬汁", "1", "勺", "seasoning"),
            ("黑胡椒", "", "适量", "seasoning"),
            ("海盐", "", "适量", "seasoning"),
        ]):
            db.add(RecipeIngredient(
                recipe_id=recipe1.id, name=name, amount=amount,
                unit=unit, category=cat, sort_order=i,
            ))

        for step_num, (instruction, duration, tip) in enumerate([
            ("西兰花切小朵，彩椒切条，番茄对半切。所有蔬菜放入大碗，加入橄榄油和调味料拌匀。", 10, "蔬菜大小尽量一致，烤制更均匀"),
            ("烤箱预热200度，将蔬菜均匀铺在烤盘上，烤制20-25分钟至边缘微焦。", 25, "中途翻动一次，避免底部烤焦"),
            ("鹰嘴豆沥干，牛油果切片。将烤好的蔬菜和鹰嘴豆铺入碗中，摆上牛油果片，挤上柠檬汁即可。", 5, ""),
        ], 1):
            db.add(CookingStep(
                recipe_id=recipe1.id, step_number=step_num,
                instruction=instruction, duration=duration, tip=tip,
            ))

        # === 食谱 2: 柠檬香草煎三文鱼 ===
        recipe2 = Recipe(
            author_id=user.id,
            title="柠檬香草煎三文鱼",
            description="补充优质蛋白与Omega-3。柠檬清香开胃，适合作为主菜。",
            category="晚餐",
            tags='["HIGH PROTEIN", "Omega-3"]',
            cuisine_type="西餐",
            prep_time=10,
            cook_time=15,
            total_time=25,
            servings=2,
            difficulty="medium",
            calories=380,
            protein=35,
            carbs=5,
            fat=22,
            fiber=1,
            source="ai",
            ai_recommendation_reason="补充优质蛋白与Omega-3。柠檬清香开胃，适合作为主菜。",
            is_featured=True,
        )
        db.add(recipe2)
        await db.flush()

        for i, (name, amount, unit, cat) in enumerate([
            ("三文鱼", "300", "g", "main"),
            ("柠檬", "1", "个", "main"),
            ("迷迭香", "2", "枝", "main"),
            ("蒜", "3", "瓣", "seasoning"),
            ("橄榄油", "2", "勺", "seasoning"),
            ("黄油", "15", "g", "seasoning"),
            ("盐", "", "适量", "seasoning"),
            ("黑胡椒", "", "适量", "seasoning"),
        ]):
            db.add(RecipeIngredient(
                recipe_id=recipe2.id, name=name, amount=amount,
                unit=unit, category=cat, sort_order=i,
            ))

        for step_num, (instruction, duration, tip) in enumerate([
            ("三文鱼擦干水分，两面撒盐和黑胡椒，腌制5分钟。柠檬切半备用。", 5, "鱼皮面要完全擦干，煎的时候才能酥脆"),
            ("平底锅中火加热橄榄油，鱼皮朝下放入，煎3-4分钟至金黄酥脆。", 4, "下锅后不要急着翻面，等鱼皮自然脱离锅底"),
            ("翻面后加入黄油、蒜片和迷迭香，用勺子将融化的黄油不断浇在鱼身上，再煎2-3分钟。", 3, ""),
            ("出锅装盘，挤上柠檬汁，用迷迭香装饰即可。", 1, "趁热食用口感最佳"),
        ], 1):
            db.add(CookingStep(
                recipe_id=recipe2.id, step_number=step_num,
                instruction=instruction, duration=duration, tip=tip,
            ))

        # === 食谱 3: 黑松露野菇奶油浓汤 ===
        recipe3 = Recipe(
            author_id=user.id,
            title="黑松露野菇奶油浓汤",
            description="口感醇厚，适合微凉的夜晚。增强免疫力，温润肠胃。",
            category="汤品",
            tags='["COMFORT FOOD", "暖汤"]',
            cuisine_type="西餐",
            prep_time=15,
            cook_time=20,
            total_time=35,
            servings=2,
            difficulty="medium",
            calories=280,
            protein=8,
            carbs=18,
            fat=15,
            fiber=4,
            source="ai",
            ai_recommendation_reason="口感醇厚，适合微凉的夜晚。增强免疫力，温润肠胃。",
            is_featured=True,
        )
        db.add(recipe3)
        await db.flush()

        for i, (name, amount, unit, cat) in enumerate([
            ("混合菌菇", "300", "g", "main"),
            ("洋葱", "1", "个", "main"),
            ("土豆", "1", "个", "main"),
            ("淡奶油", "100", "ml", "main"),
            ("鸡汤", "500", "ml", "main"),
            ("黄油", "20", "g", "seasoning"),
            ("蒜", "2", "瓣", "seasoning"),
            ("黑松露酱", "1", "勺", "seasoning"),
            ("盐", "", "适量", "seasoning"),
            ("白胡椒", "", "适量", "seasoning"),
        ]):
            db.add(RecipeIngredient(
                recipe_id=recipe3.id, name=name, amount=amount,
                unit=unit, category=cat, sort_order=i,
            ))

        for step_num, (instruction, duration, tip) in enumerate([
            ("菌菇清洗切片，洋葱和蒜切碎，土豆去皮切小块。", 10, "菌菇不要泡水，用厨房纸擦拭即可"),
            ("锅中少许油，小火炒香洋葱和蒜至透明，加入菌菇翻炒至出水。", 5, ""),
            ("加入土豆块和鸡汤，大火煮开后转小火煮15分钟至土豆软烂。", 15, ""),
            ("用搅拌机打成泥，倒回锅中加入淡奶油和黑松露酱，小火加热2分钟，调味即可。", 5, "不要煮沸，否则奶油会分离"),
        ], 1):
            db.add(CookingStep(
                recipe_id=recipe3.id, step_number=step_num,
                instruction=instruction, duration=duration, tip=tip,
            ))

        # === 食谱 4: 秘制牛油果烤鸡沙拉 ===
        recipe4 = Recipe(
            author_id=user.id,
            title="秘制牛油果烤鸡沙拉",
            description="高蛋白低脂，适合健身餐。牛油果提供优质脂肪，鸡胸肉补充蛋白质。",
            category="午餐",
            tags='["HIGH PROTEIN", "健身餐"]',
            cuisine_type="西餐",
            prep_time=15,
            cook_time=15,
            total_time=30,
            servings=2,
            difficulty="medium",
            calories=420,
            protein=38,
            carbs=12,
            fat=25,
            fiber=7,
            source="ai",
            is_featured=True,
        )
        db.add(recipe4)
        await db.flush()

        for i, (name, amount, unit, cat) in enumerate([
            ("鸡胸胸肉", "300", "g", "main"),
            ("熟成牛油果", "1", "个", "main"),
            ("樱桃番茄", "10", "颗", "main"),
            ("混合生菜", "100", "g", "main"),
            ("特级初榨橄榄油", "2", "勺", "seasoning"),
            ("现磨黑胡椒", "", "适量", "seasoning"),
            ("海盐", "", "适量", "seasoning"),
            ("柠檬", "1", "个", "seasoning"),
        ]):
            db.add(RecipeIngredient(
                recipe_id=recipe4.id, name=name, amount=amount,
                unit=unit, category=cat, sort_order=i,
            ))

        for step_num, (instruction, duration, tip) in enumerate([
            ("鸡胸肉洗净擦干，横向剖开成薄片，均匀撒上许盐、黑胡椒及1/2勺橄榄油，腌制5-10分钟。", 10, ""),
            ("平底锅中火加热，放入鸡胸肉，每面煎约3-4分钟直到表面金黄且中心熟透。取出静置2分钟后切块。", 10, "静置可以让肉汁回流，切开时不会流失水分，保持口感嫩滑"),
            ("牛油果切片，番茄对半切。在大碗中混合生菜底，放上鸡肉和配菜，淋上剩余橄榄油和柠檬汁即可。", 5, ""),
        ], 1):
            db.add(CookingStep(
                recipe_id=recipe4.id, step_number=step_num,
                instruction=instruction, duration=duration, tip=tip,
            ))

        # === 食谱 5: 日式味噌拉面 ===
        recipe5 = Recipe(
            author_id=user.id,
            title="日式味噌拉面",
            description="浓郁味噌汤底配Q弹面条，家庭版经典拉面。",
            category="午餐",
            tags='["日式", "面食"]',
            cuisine_type="日料",
            prep_time=20,
            cook_time=30,
            total_time=50,
            servings=2,
            difficulty="medium",
            calories=550,
            protein=25,
            carbs=65,
            fat=18,
            fiber=5,
            source="manual",
            is_featured=True,
        )
        db.add(recipe5)
        await db.flush()

        for i, (name, amount, unit, cat) in enumerate([
            ("拉面", "200", "g", "main"),
            ("五花肉", "150", "g", "main"),
            ("溏心蛋", "2", "个", "main"),
            ("玉米", "1", "根", "main"),
            ("豆芽", "100", "g", "main"),
            ("味噌酱", "3", "勺", "seasoning"),
            ("日式酱油", "1", "勺", "seasoning"),
            ("味醂", "1", "勺", "seasoning"),
            ("蒜泥", "1", "勺", "seasoning"),
            ("姜泥", "1", "勺", "seasoning"),
            ("鸡汤", "800", "ml", "main"),
        ]):
            db.add(RecipeIngredient(
                recipe_id=recipe5.id, name=name, amount=amount,
                unit=unit, category=cat, sort_order=i,
            ))

        for step_num, (instruction, duration, tip) in enumerate([
            ("五花肉卷好用棉线扎紧，放入加了酱油、味醂的水中小火煮40分钟，取出切片。溏心蛋提前煮好备用。", 45, "五花肉冷却后更容易切出整齐的薄片"),
            ("锅中少许油，小火炒香蒜泥和姜泥，加入味噌酱炒匀，倒入鸡汤搅匀，煮开后转小火保温。", 10, "味噌不要大火煮太久，会失去风味"),
            ("另起锅煮面，按包装时间煮至Q弹，捞出放入碗中。", 5, ""),
            ("浇上味噌汤底，摆上五花肉片、溏心蛋、玉米段和豆芽，撒上葱花即可。", 3, ""),
        ], 1):
            db.add(CookingStep(
                recipe_id=recipe5.id, step_number=step_num,
                instruction=instruction, duration=duration, tip=tip,
            ))

        # === 食谱 6: 蒜香黄油虾 ===
        recipe6 = Recipe(
            author_id=user.id,
            title="蒜香黄油虾",
            description="10分钟快手菜，蒜香浓郁，虾肉鲜嫩弹牙。",
            category="晚餐",
            tags='["快手菜", "HIGH PROTEIN"]',
            cuisine_type="西餐",
            prep_time=10,
            cook_time=8,
            total_time=18,
            servings=2,
            difficulty="easy",
            calories=280,
            protein=30,
            carbs=5,
            fat=15,
            fiber=1,
            source="manual",
            is_featured=True,
        )
        db.add(recipe6)
        await db.flush()

        for i, (name, amount, unit, cat) in enumerate([
            ("大虾", "12", "只", "main"),
            ("蒜", "6", "瓣", "main"),
            ("黄油", "30", "g", "seasoning"),
            ("白葡萄酒", "2", "勺", "seasoning"),
            ("柠檬", "1", "个", "seasoning"),
            ("欧芹碎", "", "适量", "seasoning"),
            ("盐", "", "适量", "seasoning"),
            ("黑胡椒", "", "适量", "seasoning"),
            ("红椒碎", "", "少许", "seasoning"),
        ]):
            db.add(RecipeIngredient(
                recipe_id=recipe6.id, name=name, amount=amount,
                unit=unit, category=cat, sort_order=i,
            ))

        for step_num, (instruction, duration, tip) in enumerate([
            ("大虾去壳留尾，挑去虾线，用厨房纸擦干。蒜切末。", 8, "虾身擦干才能煎出漂亮的焦色"),
            ("平底锅中火融化黄油，放入蒜末炒香约30秒，加入虾两面各煎2分钟至变色卷曲。", 5, "不要频繁翻动，让每一面都充分接触锅面"),
            ("烹入白葡萄酒，挤入柠檬汁，撒盐、黑胡椒和红椒碎，翻炒均匀，撒上欧芹碎即可。", 3, ""),
        ], 1):
            db.add(CookingStep(
                recipe_id=recipe6.id, step_number=step_num,
                instruction=instruction, duration=duration, tip=tip,
            ))

        await db.commit()
        print(f"  创建食谱: {recipe1.title}")
        print(f"  创建食谱: {recipe2.title}")
        print(f"  创建食谱: {recipe3.title}")
        print(f"  创建食谱: {recipe4.title}")
        print(f"  创建食谱: {recipe5.title}")
        print(f"  创建食谱: {recipe6.title}")
        print("种子数据插入完成!")


if __name__ == "__main__":
    asyncio.run(seed())
