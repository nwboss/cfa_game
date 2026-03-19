import os


class Settings:
    app_name: str = "CFA AI Learning Assistant"
    api_v1_prefix: str = "/api/v1"
    sqlite_url: str = os.getenv("DATABASE_URL", "sqlite:///./cfa_leaner.db")
    default_user_id: str = os.getenv("DEFAULT_USER_ID", "demo-user")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-5-mini")
    openai_base_url: str | None = os.getenv("OPENAI_BASE_URL")
    openai_reasoning_effort: str = os.getenv("OPENAI_REASONING_EFFORT", "low")
    default_ai_provider: str = os.getenv(
        "AI_PROVIDER",
        "openai" if os.getenv("OPENAI_API_KEY") else "mock",
    )


settings = Settings()
