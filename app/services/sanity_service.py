"""Sanity CMS 서비스 — 읽기 전용 GROQ 쿼리를 통해 포스트 데이터를 조회합니다."""

import httpx

from app.config import settings
from app.core.log import logger


SANITY_API_URL = (
    f"https://{settings.sanity_project_id}.api.sanity.io"
    f"/v2024-01-01/data/query/{settings.sanity_dataset}"
)

# 토큰이 있으면 헤더에 포함, 없으면(Public 데이터셋) 헤더 없이 요청
HEADERS: dict[str, str] = {}
if settings.sanity_token:
    HEADERS["Authorization"] = f"Bearer {settings.sanity_token}"
    logger.info("Sanity 토큰 설정됨 (인증 모드)")
else:
    logger.info("Sanity 토큰 없음 (Public 모드)")


async def fetch_posts_by_ids(post_ids: list[str]) -> list[dict]:
    """여러 포스트를 ID 목록으로 조회합니다."""
    ids_str = ", ".join(f'"{pid}"' for pid in post_ids)
    query = f'*[_type == "post" && _id in [{ids_str}]]{{ _id, title, content, color }}'

    logger.info(f"Sanity GROQ 쿼리: {query}")

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                SANITY_API_URL,
                params={"query": query},
                headers=HEADERS,
                timeout=10.0,
            )
            response.raise_for_status()
            data = response.json()
            result = data.get("result", [])
            logger.info(f"Sanity 조회 성공: {len(result)}개 포스트 반환")
            return result
        except httpx.HTTPStatusError as e:
            logger.error(f"Sanity HTTP 에러: {e.response.status_code} — {e.response.text}")
            raise
        except httpx.RequestError as e:
            logger.error(f"Sanity 연결 에러: {e}")
            raise


async def fetch_post_by_id(post_id: str) -> dict | None:
    """단일 포스트를 ID로 조회합니다."""
    query = f'*[_type == "post" && _id == "{post_id}"][0]{{ _id, title, content, color }}'

    logger.info(f"Sanity 단일 조회: {post_id}")

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                SANITY_API_URL,
                params={"query": query},
                headers=HEADERS,
                timeout=10.0,
            )
            response.raise_for_status()
            data = response.json()
            result = data.get("result")
            logger.info(f"Sanity 단일 조회 {'성공' if result else '결과 없음'}: {post_id}")
            return result
        except httpx.HTTPStatusError as e:
            logger.error(f"Sanity HTTP 에러: {e.response.status_code}")
            raise
        except httpx.RequestError as e:
            logger.error(f"Sanity 연결 에러: {e}")
            raise
