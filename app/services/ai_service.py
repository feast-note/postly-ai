"""AI 서비스 — LangChain v1 + Structured Output으로 포스트 분류 기능을 제공합니다."""

from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage

from app.config import settings
from app.core.log import logger
from app.core.prompts import CATEGORIZE_SYSTEM_PROMPT
from app.models.schemas import CategorizeOutput
from app.services.sanity_service import fetch_posts_by_ids


def _get_structured_model():
    """Structured Output을 지원하는 LLM을 초기화합니다.

    with_structured_output(PydanticModel)을 사용하면:
    - LLM이 JSON 파싱 없이 Pydantic 모델 인스턴스를 직접 반환
    - 스키마에 맞지 않는 응답이면 자동으로 재시도
    """
    logger.info(f"모델 초기화: {settings.ai_model} (structured output)")
    model = init_chat_model(
        settings.ai_model,
        model_provider="openai",
        api_key=settings.openai_api_key,
    )
    return model.with_structured_output(CategorizeOutput)


async def categorize_posts(post_ids: list[str], user_request: str) -> dict:
    """포스트들을 Sanity에서 조회한 뒤, 사용자 요구사항에 맞게 카테고리별로 분류합니다.

    TODO: 포스트 수가 매우 많아 토큰 한도를 초과할 경우,
          청킹(100개씩 분할 → 각각 LLM 호출 → 결과 병합) 전략 적용 필요
    """
    logger.info(f"카테고리 분류 시작 — post_ids: {post_ids}, 요청: {user_request}")

    # 1. Sanity에서 포스트 조회
    posts = await fetch_posts_by_ids(post_ids)
    logger.info(f"Sanity 조회 결과: {len(posts)}개 포스트")

    if not posts:
        logger.warning("조회된 포스트가 없습니다")
        return {
            "categories": [],
            "total_posts": 0,
        }

    # 2. 포스트 내용을 컨텍스트로 구성
    context_parts = []
    for post in posts:
        post_id = post.get("_id", "unknown")
        title = post.get("title", "제목 없음")
        content = post.get("content", "내용 없음")
        context_parts.append(f"[ID: {post_id}]\n제목: {title}\n내용: {content}")
        logger.info(f"포스트 로드: id={post_id}, title={title}")

    context = "\n\n---\n\n".join(context_parts)
    logger.info(f"포스트 컨텍스트: {context}")

    # 3. Structured Output으로 LLM 호출
    structured_model = _get_structured_model()
    messages = [
        SystemMessage(content=CATEGORIZE_SYSTEM_PROMPT),
        HumanMessage(
            content=f"사용자 요구사항: {user_request}\n\n"
            f"다음 {len(posts)}개의 포스트를 분류해 주세요:\n\n{context}"
        ),
    ]

    logger.info(f"LLM 호출 시작 — 모델: {settings.ai_model}")
    result: CategorizeOutput = await structured_model.ainvoke(messages)
    logger.info(f"LLM 응답 수신 — 카테고리 {len(result.categories)}개 분류 완료")

    return {
        "categories": [cat.model_dump() for cat in result.categories],
        "total_posts": len(posts),
    }
