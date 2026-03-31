"""AI 服务层 - 集成 OpenAI API"""
import json
from typing import Optional, List
from openai import AsyncOpenAI

from app.core.config import settings
from app.schemas.ai import (
    AIRecommendationResponse, AIRecommendedRecipe,
    AIParseRecipeResponse, AINutritionAnalysisResponse,
)


class AIService:
    """AI 功能服务"""

    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
        )
        self.model = settings.OPENAI_MODEL

    async def recommend_recipes(
        self,
        user,
        meal_type: str = "dinner",
        servings: int = 2,
        available_ingredients: List[str] = None,
        exclude_ingredients: List[str] = None,
        max_cook_time: Optional[int] = None,
        count: int = 3,
    ) -> AIRecommendationResponse:
        """AI 智能推荐食谱"""

        # 构建用户画像
        user_profile = {
            "taste_preferences": json.loads(user.taste_preferences or "[]"),
            "dietary_restrictions": json.loads(user.dietary_restrictions or "[]"),
            "allergens": json.loads(user.allergens or "[]"),
            "cuisine_preferences": json.loads(user.cuisine_preferences or "[]"),
            "cooking_skill": user.cooking_skill_level,
        }

        prompt = f"""你是「食光」App 的 AI 烹饪顾问，请为用户推荐 {count} 道适合作为{self._meal_type_cn(meal_type)}的菜品。

用户画像:
- 口味偏好: {user_profile['taste_preferences']}
- 饮食限制: {user_profile['dietary_restrictions']}
- 过敏原: {user_profile['allergens']}
- 菜系偏好: {user_profile['cuisine_preferences']}
- 烹饪水平: {user_profile['cooking_skill']}
- 用餐人数: {servings} 人

约束条件:
- 可用食材: {available_ingredients or '不限'}
- 排除食材: {exclude_ingredients or '无'}
- 最长烹饪时间: {f'{max_cook_time}分钟' if max_cook_time else '不限'}

请返回 JSON 格式:
{{
  "recipes": [
    {{
      "title": "菜名",
      "description": "简短描述",
      "category": "分类(早餐/午餐/晚餐/甜品/汤品/沙拉)",
      "tags": ["标签1", "标签2"],
      "total_time": 30,
      "difficulty": "easy/medium/hard",
      "calories": 350,
      "protein": 25,
      "carbs": 30,
      "fat": 15,
      "recommendation_reason": "推荐理由(50字以内)",
      "ingredients": [
        {{"name": "食材名", "amount": "用量", "unit": "单位", "category": "main/seasoning"}}
      ],
      "steps": [
        {{"step_number": 1, "instruction": "步骤说明", "duration": 5, "tip": "小贴士(可选)"}}
      ]
    }}
  ],
  "nutrition_summary": {{
    "total_calories": 850,
    "total_protein": 42,
    "total_carbs": 35,
    "total_fat": 18,
    "balance_comment": "营养均衡评价"
  }},
  "message": "整体推荐评语"
}}

要求:
1. 菜品之间营养互补，搭配合理
2. 每道菜的食材和步骤要详细、可执行
3. 考虑用户的口味偏好和饮食限制
4. 推荐理由要具体且有说服力
5. 必须严格遵守过敏原限制"""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的中式/西式烹饪顾问，精通营养学。请始终返回有效的JSON。"},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.8,
                response_format={"type": "json_object"},
            )

            result = json.loads(response.choices[0].message.content)

            recipes = [
                AIRecommendedRecipe(**recipe)
                for recipe in result.get("recipes", [])
            ]

            return AIRecommendationResponse(
                recipes=recipes,
                nutrition_summary=result.get("nutrition_summary", {}),
                message=result.get("message", ""),
            )

        except json.JSONDecodeError:
            return AIRecommendationResponse(
                recipes=[],
                message="AI 返回格式异常，请重试",
            )

    async def parse_recipe(
        self,
        url: Optional[str] = None,
        text: Optional[str] = None,
        image_base64: Optional[str] = None,
    ) -> AIParseRecipeResponse:
        """AI 解析食谱（从链接/文本/图片）"""

        messages = [
            {"role": "system", "content": "你是食谱解析专家。请将输入内容解析为结构化食谱数据，返回JSON格式。"},
        ]

        if url:
            content = f"请解析这个食谱链接的内容: {url}"
            messages.append({"role": "user", "content": content})
        elif text:
            content = f"""请将以下文本解析为结构化食谱:

{text}

返回 JSON 格式:
{{
  "title": "食谱名称",
  "description": "简介",
  "category": "分类",
  "prep_time": 10,
  "cook_time": 20,
  "total_time": 30,
  "servings": 2,
  "difficulty": "medium",
  "ingredients": [
    {{"name": "食材", "amount": "用量", "unit": "单位", "category": "main/seasoning"}}
  ],
  "steps": [
    {{"step_number": 1, "instruction": "步骤", "duration": 5, "tip": ""}}
  ],
  "ai_notes": "AI 补充说明（如缺失信息的推测）"
}}"""
            messages.append({"role": "user", "content": content})
        elif image_base64:
            messages.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": "请识别这张图片中的食谱，并解析为结构化JSON格式，包含title、ingredients、steps等字段。"},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}},
                ],
            })

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.3,
                response_format={"type": "json_object"},
            )

            result = json.loads(response.choices[0].message.content)

            return AIParseRecipeResponse(
                success=True,
                recipe=result,
                ai_notes=result.get("ai_notes", ""),
            )

        except Exception as e:
            return AIParseRecipeResponse(
                success=False,
                error=f"解析失败: {str(e)}",
            )

    async def analyze_nutrition(
        self,
        ingredients: List[dict],
    ) -> AINutritionAnalysisResponse:
        """AI 营养成分分析"""

        ingredients_text = "\n".join(
            f"- {ing.get('name', '')} {ing.get('amount', '')} {ing.get('unit', '')}"
            for ing in ingredients
        )

        prompt = f"""请分析以下食材组合的营养成分（按2人份计算）:

{ingredients_text}

返回 JSON 格式:
{{
  "calories": 总热量(kcal),
  "protein": 蛋白质(g),
  "carbs": 碳水化合物(g),
  "fat": 脂肪(g),
  "fiber": 膳食纤维(g),
  "analysis": "营养分析说明(100字以内)",
  "suggestions": ["改善建议1", "改善建议2"]
}}"""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是营养学专家，请提供准确的营养成分估算。返回有效JSON。"},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                response_format={"type": "json_object"},
            )

            result = json.loads(response.choices[0].message.content)

            return AINutritionAnalysisResponse(
                calories=result.get("calories", 0),
                protein=result.get("protein", 0),
                carbs=result.get("carbs", 0),
                fat=result.get("fat", 0),
                fiber=result.get("fiber", 0),
                analysis=result.get("analysis", ""),
                suggestions=result.get("suggestions", []),
            )

        except Exception as e:
            return AINutritionAnalysisResponse(
                analysis=f"分析失败: {str(e)}",
            )

    @staticmethod
    def _meal_type_cn(meal_type: str) -> str:
        return {
            "breakfast": "早餐",
            "lunch": "午餐",
            "dinner": "晚餐",
            "snack": "加餐",
        }.get(meal_type, "正餐")
