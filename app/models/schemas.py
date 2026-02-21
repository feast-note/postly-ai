from pydantic import BaseModel, Field


class CategorizeRequest(BaseModel):
    """AI 카테고리 분류 요청"""

    post_ids: list[str] = Field(
        ..., description="분류할 포스트 ID 목록", min_length=1
    )
    request: str = Field(
        ..., description="사용자의 요구사항 (예: '주제별로 분류해줘')", min_length=1
    )


class PostItem(BaseModel):
    """분류된 포스트 항목"""

    id: str
    title: str
    content: str


class CategoryGroup(BaseModel):
    """카테고리 그룹"""

    category: str = Field(..., description="카테고리 이름")
    posts: list[PostItem] = Field(..., description="해당 카테고리에 속하는 포스트 목록")


class CategorizeOutput(BaseModel):
    """LLM structured output 스키마 — LLM이 직접 이 형태로 응답합니다."""

    categories: list[CategoryGroup] = Field(..., description="카테고리별 분류 결과")


class CategorizeResponse(BaseModel):
    """API 최종 응답"""

    categories: list[CategoryGroup] = Field(..., description="카테고리별 분류 결과")
    total_posts: int = Field(..., description="처리된 포스트 총 개수")
