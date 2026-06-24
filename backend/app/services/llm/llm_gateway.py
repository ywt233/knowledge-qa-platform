"""LLM 网关"""
from typing import AsyncIterator
from openai import AsyncOpenAI
from app.core.config import settings


class LLMGateway:
    def __init__(self):
        self._providers = {}

    def register(self, name: str, api_key: str, base_url: str, model: str):
        self._providers[name] = {
            "client": AsyncOpenAI(api_key=api_key, base_url=base_url),
            "model": model,
        }

    async def chat(self, messages: list[dict], provider: str = "default", stream: bool = True, **kwargs) -> AsyncIterator[str]:
        p = self._providers.get(provider, self._providers.get("default"))
        response = await p["client"].chat.completions.create(
            model=p["model"], messages=messages, stream=stream, **kwargs,
        )
        if stream:
            async for chunk in response:
                c = chunk.choices[0].delta.content
                if c: yield c
        else:
            yield response.choices[0].message.content or ""


llm_gateway = LLMGateway()
llm_gateway.register("deepseek", settings.LLM_DEFAULT_API_KEY, settings.LLM_DEFAULT_BASE_URL, settings.LLM_DEFAULT_MODEL)
