"""认证接口测试"""
import pytest
from unittest.mock import patch, AsyncMock


@pytest.mark.asyncio
async def test_send_verification_code(client):
    """测试发送验证码"""
    with patch("app.api.v1.endpoints.auth.send_sms_code", new_callable=AsyncMock) as mock_sms:
        mock_sms.return_value = "123456"
        response = await client.post(
            "/api/v1/auth/send-code",
            json={"phone": "13800000001"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "验证码已发送"
        assert data["expires_in"] == 300


@pytest.mark.asyncio
async def test_send_code_invalid_phone(client):
    """测试无效手机号"""
    response = await client.post(
        "/api/v1/auth/send-code",
        json={"phone": "123"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client):
    """测试登录成功"""
    with patch("app.api.v1.endpoints.auth.verify_sms_code", new_callable=AsyncMock) as mock_verify:
        mock_verify.return_value = True
        response = await client.post(
            "/api/v1/auth/login",
            json={"phone": "13800000002", "code": "123456"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_code(client):
    """测试验证码错误"""
    with patch("app.api.v1.endpoints.auth.verify_sms_code", new_callable=AsyncMock) as mock_verify:
        mock_verify.return_value = False
        response = await client.post(
            "/api/v1/auth/login",
            json={"phone": "13800000001", "code": "000000"},
        )
        assert response.status_code == 400
        assert "验证码错误" in response.json()["detail"]
