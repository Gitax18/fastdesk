from functools import lru_cache

from langchain_xai import ChatXAI

from app.config import settings


@lru_cache
def get_chat_model(temperature: float = 0.0, max_tokens: int | None = None) -> ChatXAI:
    if not settings.xai_api_key.get_secret_value() or not settings.llm_model:
        raise RuntimeError("Set XAI_API_KEY and LLM_MODEL to get written answers")
    return ChatXAI(
        model=settings.llm_model,
        api_key=settings.xai_api_key,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=settings.llm_timeout_seconds,
        max_retries=1,
    )
