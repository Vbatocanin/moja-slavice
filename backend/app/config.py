from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Moja Slavica API"
    secret_key: str = "promeni-me-u-produkciji"
    access_token_expire_minutes: int = 60 * 24 * 7
    database_url: str = "postgresql+psycopg://moja_slavica:moja_slavica@localhost:5432/moja_slavica"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    seed_on_startup: bool = True

    model_config = {"env_prefix": "MOJA_SLAVICA_", "env_file": ".env"}


settings = Settings()
