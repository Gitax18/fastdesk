from dotenv import load_dotenv
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv("../.env")  # LangSmith reads its settings straight from the environment


class Settings(BaseSettings):
    # The env file lives in the repo root; commands run from backend/.
    model_config = SettingsConfigDict(env_file="../.env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/fastdesk"
    cors_origins: str = "http://localhost:5173"

    typesafe_api_key: SecretStr = SecretStr("")
    typesafe_base_url: str = "https://api.typesafe.ai"
    triage_model: str = "jev-latest"
    triage_timeout_seconds: float = 10

    xai_api_key: SecretStr = SecretStr("")
    llm_model: str = "grok-4.20-0309-non-reasoning"
    llm_timeout_seconds: float = 30
    judge_model: str = ""  # only for evaluation, empty uses llm_model

    staff_password: SecretStr = SecretStr("")  # empty keeps the staff dashboard off

    retrieval_min_score: float = 0.60  # lower matches were mostly off-topic in testing
    auto_ingest: bool = True

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
