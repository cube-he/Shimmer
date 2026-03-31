"""用户接口测试"""
import pytest


@pytest.mark.asyncio
async def test_get_current_user(client, auth_headers, test_user):
    """测试获取当前用户信息"""
    response = await client.get("/api/v1/users/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["phone"] == test_user.phone
    assert data["nickname"] == test_user.nickname


@pytest.mark.asyncio
async def test_get_user_unauthorized(client):
    """测试未认证访问"""
    response = await client.get("/api/v1/users/me")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_update_user_profile(client, auth_headers):
    """测试更新用户信息"""
    response = await client.put(
        "/api/v1/users/me",
        headers=auth_headers,
        json={
            "nickname": "新昵称",
            "bio": "热爱美食的人",
            "default_servings": 3,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["nickname"] == "新昵称"
    assert data["bio"] == "热爱美食的人"
    assert data["default_servings"] == 3


@pytest.mark.asyncio
async def test_update_user_preferences(client, auth_headers):
    """测试更新口味偏好"""
    response = await client.put(
        "/api/v1/users/me/preferences",
        headers=auth_headers,
        json={
            "taste_preferences": ["微辣", "清淡"],
            "allergens": ["花生"],
            "cuisine_preferences": ["中餐", "日料"],
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "微辣" in data["taste_preferences"]
    assert "花生" in data["allergens"]
