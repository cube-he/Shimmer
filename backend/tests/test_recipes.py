"""食谱接口测试"""
import pytest


@pytest.mark.asyncio
async def test_list_recipes(client, test_recipe):
    """测试获取食谱列表"""
    response = await client.get("/api/v1/recipes")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert len(data["items"]) >= 1
    assert data["items"][0]["title"] == "测试食谱"


@pytest.mark.asyncio
async def test_list_recipes_with_filter(client, test_recipe):
    """测试筛选食谱"""
    response = await client.get("/api/v1/recipes?category=午餐")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1

    response2 = await client.get("/api/v1/recipes?category=早餐")
    data2 = response2.json()
    assert data2["total"] == 0


@pytest.mark.asyncio
async def test_list_recipes_with_search(client, test_recipe):
    """测试搜索食谱"""
    response = await client.get("/api/v1/recipes?search=测试")
    assert response.status_code == 200
    assert response.json()["total"] >= 1


@pytest.mark.asyncio
async def test_get_recipe_detail(client, test_recipe):
    """测试获取食谱详情"""
    response = await client.get(f"/api/v1/recipes/{test_recipe.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "测试食谱"
    assert len(data["ingredients"]) == 2
    assert len(data["steps"]) == 1
    assert data["view_count"] >= 1  # 浏览计数+1


@pytest.mark.asyncio
async def test_get_recipe_not_found(client):
    """测试食谱不存在"""
    response = await client.get("/api/v1/recipes/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_recipe(client, auth_headers):
    """测试创建食谱"""
    response = await client.post(
        "/api/v1/recipes",
        headers=auth_headers,
        json={
            "title": "红烧肉",
            "description": "经典家常菜",
            "category": "晚餐",
            "cuisine_type": "中餐",
            "cook_time": 60,
            "total_time": 75,
            "servings": 4,
            "difficulty": "medium",
            "ingredients": [
                {"name": "五花肉", "amount": "500", "unit": "g", "category": "main"},
                {"name": "冰糖", "amount": "30", "unit": "g", "category": "seasoning"},
            ],
            "steps": [
                {"step_number": 1, "instruction": "五花肉切块焯水", "duration": 10},
                {"step_number": 2, "instruction": "炒糖色，放入五花肉翻炒", "duration": 5},
            ],
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "红烧肉"
    assert len(data["ingredients"]) == 2
    assert len(data["steps"]) == 2


@pytest.mark.asyncio
async def test_update_recipe(client, auth_headers, test_recipe):
    """测试更新食谱"""
    response = await client.put(
        f"/api/v1/recipes/{test_recipe.id}",
        headers=auth_headers,
        json={"title": "更新后的食谱", "servings": 4},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "更新后的食谱"
    assert response.json()["servings"] == 4


@pytest.mark.asyncio
async def test_delete_recipe(client, auth_headers, test_recipe):
    """测试删除食谱"""
    response = await client.delete(
        f"/api/v1/recipes/{test_recipe.id}",
        headers=auth_headers,
    )
    assert response.status_code == 200

    response2 = await client.get(f"/api/v1/recipes/{test_recipe.id}")
    assert response2.status_code == 404


@pytest.mark.asyncio
async def test_mark_cooked(client, auth_headers, test_recipe):
    """测试标记做过"""
    response = await client.post(
        f"/api/v1/recipes/{test_recipe.id}/cook",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["cook_count"] >= 1
