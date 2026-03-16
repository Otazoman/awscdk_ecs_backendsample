"""
バックエンドAPIサーバー（サンプル）
FastAPI を使用したシンプルなREST API
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import logging

# ロギング設定
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO").upper())
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Backend API",
    description="ECS Fargate上で動作するバックエンドAPI",
    version="1.0.0",
)

ENV = os.getenv("ENV", "development")
PORT = int(os.getenv("PORT", "3000"))

# CORS設定
# フロントエンドのオリジンからのリクエストを許可
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://mnfronttest1.ait.try-test.se.msp.ptw.jp"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """ヘルスチェックエンドポイント（ALBのヘルスチェックに使用）"""
    return {"status": "healthy", "env": ENV}


@app.get("/api/v1/items")
async def list_items():
    """アイテム一覧取得（サンプル）"""
    logger.info("list_items called")
    return {
        "items": [
            {"id": 1, "name": "Item 1"},
            {"id": 2, "name": "Item 2"},
        ]
    }


@app.get("/api/v1/items/{item_id}")
async def get_item(item_id: int):
    """アイテム詳細取得（サンプル）"""
    logger.info(f"get_item called: item_id={item_id}")
    return {"id": item_id, "name": f"Item {item_id}"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=PORT)
