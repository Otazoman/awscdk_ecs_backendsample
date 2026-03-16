"""
バックエンドAPIのテスト
"""
from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from main import app

client = TestClient(app)


def test_health_check():
    """ヘルスチェックエンドポイントのテスト"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_list_items():
    """アイテム一覧取得のテスト"""
    response = client.get("/api/v1/items")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) > 0


def test_get_item():
    """アイテム詳細取得のテスト"""
    response = client.get("/api/v1/items/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1


def test_cors_preflight():
    """CORSプリフライト（OPTIONS）リクエストのテスト"""
    response = client.options(
        "/api/v1/items",
        headers={
            "Origin": "https://mnfronttest1.ait.try-test.se.msp.ptw.jp",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Content-Type,Authorization",
        }
    )
    assert response.status_code == 200
    assert "access-control-allow-origin" in response.headers
    assert response.headers["access-control-allow-origin"] == \
        "https://mnfronttest1.ait.try-test.se.msp.ptw.jp"


def test_cors_headers_on_get():
    """GETリクエストにCORSレスポンスヘッダーが付与されるかのテスト"""
    response = client.get(
        "/api/v1/items",
        headers={"Origin": "https://mnfronttest1.ait.try-test.se.msp.ptw.jp"}
    )
    assert response.status_code == 200
    assert "access-control-allow-origin" in response.headers
    assert response.headers["access-control-allow-origin"] == \
        "https://mnfronttest1.ait.try-test.se.msp.ptw.jp"


def test_cors_blocked_for_unknown_origin():
    """許可されていないオリジンからのリクエストはCORSヘッダーが付与されないことのテスト"""
    response = client.get(
        "/api/v1/items",
        headers={"Origin": "https://evil.example.com"}
    )
    assert response.status_code == 200
    # 許可されていないオリジンにはAccess-Control-Allow-Originが返らない
    assert response.headers.get("access-control-allow-origin") != "https://evil.example.com"
