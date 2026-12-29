from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # The env file lives in the repo root; commands run from backend/.
    model_config = SettingsConfigDict(env_file="../.env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/fastdesk"
    cors_origins: str = "http://localhost:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
