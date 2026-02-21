"""AI API 엔드포인트 — 포스트 카테고리 분류"""

import time
from fastapi import APIRouter, HTTPException

from app.core.log import logger
from app.models.schemas import CategorizeRequest, CategorizeResponse
from app.services.ai_service import categorize_posts

router = APIRouter()


@router.post("/categorize", response_model=CategorizeResponse)
async def api_categorize_posts(request: CategorizeRequest):
    """포스트들을 사용자 요구사항에 맞게 카테고리별로 분류합니다."""
    start = time.time()
    logger.info(f"[POST /ai/categorize] ids={request.post_ids}, request={request.request}")

    try:
        result = await categorize_posts(
            post_ids=request.post_ids,
            user_request=request.request,
        )
        elapsed = time.time() - start
        logger.info(f"[POST /ai/categorize] 완료 — {result['total_posts']}개 포스트, {elapsed:.2f}초 소요")
        return CategorizeResponse(**result)
    except Exception as e:
        elapsed = time.time() - start
        logger.error(f"[POST /ai/categorize] 실패 ({elapsed:.2f}초) — {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"AI 분류 실패: {str(e)}")
