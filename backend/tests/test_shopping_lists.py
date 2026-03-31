"""购物清单接口测试"""
import pytest


@pytest.mark.asyncio
async def test_get_active_shopping_list(client, auth_headers):
    """测试获取当前购物清单（自动创建）"""
    response = await client.get("/api/v1/shopping-lists/active", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["is_active"] == True
    assert data["total_items"] == 0


@pytest.mark.asyncio
async def test_add_shopping_item(client, auth_headers):
    """测试添加购物清单项"""
    # 先获取清单
    list_resp = await client.get("/api/v1/shopping-lists/active", headers=auth_headers)
    list_id = list_resp.json()["id"]

    # 添加项
    response = await client.post(
        f"/api/v1/shopping-lists/{list_id}/items",
        headers=auth_headers,
        json={"name": "鸡胸肉", "amount": "300", "unit": "g", "category": "肉类"},
    )
    assert response.status_code == 201
    assert response.json()["name"] == "鸡胸肉"


@pytest.mark.asyncio
async def test_update_shopping_item(client, auth_headers):
    """测试更新购物清单项（标记已购买）"""
    # 创建清单和项
    list_resp = await client.get("/api/v1/shopping-lists/active", headers=auth_headers)
    list_id = list_resp.json()["id"]

    item_resp = await client.post(
        f"/api/v1/shopping-lists/{list_id}/items",
        headers=auth_headers,
        json={"name": "番茄", "amount": "3", "unit": "个"},
    )
    item_id = item_resp.json()["id"]

    # 标记已购买
    response = await client.put(
        f"/api/v1/shopping-lists/items/{item_id}",
        headers=auth_headers,
        json={"is_purchased": True},
    )
    assert response.status_code == 200
    assert response.json()["is_purchased"] == True
