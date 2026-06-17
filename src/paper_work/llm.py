from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any

from paper_work.config import get_section


@dataclass(frozen=True)
class LLMConfig:
    provider: str = "openai"
    model: str = "gpt-4.1-mini"
    api_key: str | None = None
    base_url: str | None = None

    @classmethod
    def from_project_config(cls) -> "LLMConfig":
        section = get_section("llm")
        return cls(
            provider=str(os.environ.get("OPENAI_PROVIDER") or section.get("provider") or "openai"),
            model=str(os.environ.get("OPENAI_MODEL") or section.get("model") or "gpt-4.1-mini"),
            api_key=_optional_str(os.environ.get("OPENAI_API_KEY") or section.get("api_key")),
            base_url=_optional_str(os.environ.get("OPENAI_BASE_URL") or section.get("base_url")),
        )


class LLMClient:
    def __init__(self, config: LLMConfig | None = None):
        self.config = config or LLMConfig.from_project_config()

    @property
    def available(self) -> bool:
        return bool(self.config.api_key)

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        fallback: dict[str, Any],
    ) -> dict[str, Any]:
        if not self.available:
            return fallback

        try:
            from openai import OpenAI  # type: ignore
        except ImportError:
            return fallback

        client = OpenAI(api_key=self.config.api_key, base_url=self.config.base_url)
        try:
            response = client.chat.completions.create(
                model=self.config.model,
                temperature=0.2,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            content = response.choices[0].message.content or "{}"
            return json.loads(content)
        except Exception:
            return fallback


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None
