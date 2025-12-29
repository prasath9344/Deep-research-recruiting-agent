from __future__ import annotations

import os
from typing import Any, Optional, Type, TypeVar

from .config import settings

T = TypeVar("T")


def llm_available() -> bool:
    return bool(settings.openai_api_key)


def get_llm():
    """Return a LangChain chat model configured for OpenAI, or None if no key present."""
    if not llm_available():
        return None
    try:
        from langchain_openai import ChatOpenAI
    except Exception:
        return None
    return ChatOpenAI(model=settings.openai_model, temperature=0.2, api_key=settings.openai_api_key)


def structured_generate(model_cls: Type[T], system_prompt: str, user_prompt: str) -> Optional[T]:
    """Generate a structured Pydantic object using OpenAI tool/function calling via LangChain.

    Returns None if no LLM available or if structured output isn't supported.
    """
    llm = get_llm()
    if llm is None:
        return None
    try:
        runnable = llm.with_structured_output(model_cls)
        obj = runnable.invoke([
            ("system", system_prompt),
            ("user", user_prompt),
        ])
        # Some LangChain versions return dict; normalize
        if isinstance(obj, dict):
            return model_cls.model_validate(obj)  # type: ignore
        return obj
    except Exception:
        return None
