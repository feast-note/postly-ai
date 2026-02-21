from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """애플리케이션 설정 — .env 파일에서 환경변수를 자동 로드합니다."""

    # OpenAI
    openai_api_key: str = ""

    # Sanity CMS (읽기 전용)
    sanity_project_id: str = ""
    sanity_dataset: str = "production"
    sanity_token: str = ""  # Public 데이터셋이면 비워도 됨

    # AI 모델 설정 (분류 태스크에 gpt-4.1-nano가 가장 효율적)
    ai_model: str = "gpt-4.1-nano"

    # LangSmith 추적
    langsmith_tracing: str = "false"
    langsmith_api_key: str = ""
    langsmith_project: str = "postly-ai"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
