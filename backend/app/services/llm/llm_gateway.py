"""
LLM 网关服务 - 多模型统一调用
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncIterator

from openai import AsyncOpenAI
from app.core.config import settings


@dataclass
class LLMConfig:
    """LLM 配置"""
    model: str
    api_key: str
    base_url: str
    is_local: bool = False


class LLMProvider(ABC):
    """LLM 提供商抽象基类"""

    @abstractmethod
    async def chat(self, messages: list[dict], stream: bool = True, **kwargs) -> AsyncIterator[str]:
        pass

    @abstractmethod
    async def chat_sync(self, messages: list[dict], **kwargs) -> str:
        pass


class OpenAICompatibleProvider(LLMProvider):
    """OpenAI 兼容接口的 LLM 提供商"""

    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = AsyncOpenAI(
            api_key=config.api_key,
            base_url=config.base_url,
        )

    async def chat(self, messages: list[dict], stream: bool = True, **kwargs):
        response = await self.client.chat.completions.create(
            model=self.config.model,
            messages=messages,
            stream=stream,
            **kwargs,
        )
        if stream:
            async for chunk in response:
                content = chunk.choices[0].delta.content
                if content:
                    yield content
        else:
            yield response.choices[0].message.content or ""

    async def chat_sync(self, messages: list[dict], **kwargs) -> str:
        chunks = []
        async for chunk in self.chat(messages, stream=True, **kwargs):
            chunks.append(chunk)
        return "".join(chunks)


class LLMGateway:
    """
    LLM 网关
    根据场景智能路由到不同模型
    """

    def __init__(self):
        self._providers: dict[str, LLMProvider] = {}

    def register(self, name: str, config: LLMConfig):
        """注册 LLM 提供商"""
        self._providers[name] = OpenAICompatibleProvider(config)

    def get_provider(self, name: str = None) -> LLMProvider:
        """获取提供商"""
        if name is None:
            name = "default"
        if name not in self._providers:
            raise ValueError(f"Unknown LLM provider: {name}")
        return self._providers[name]

    async def route(self, messages: list[dict], scenario: str = "default", **kwargs):
        """
        按场景路由模型
        scenario: default | sensitive | reasoning | long_context
        """
        route_map = {
            "default": "deepseek",      # DeepSeek-V3 主力
            "sensitive": "qwen_local",  # 千问本地部署
            "reasoning": "deepseek_r1", # DeepSeek-R1 复杂推理
            "long_context": "deepseek", # DeepSeek (1M 上下文)
        }
        provider_name = route_map.get(scenario, "default")
        provider = self.get_provider(provider_name)
        return provider.chat(messages, **kwargs)


llm_gateway = LLMGateway()

# 注册模型
llm_gateway.register("deepseek", LLMConfig(
    model=settings.LLM_DEFAULT_MODEL,
    api_key=settings.LLM_DEFAULT_API_KEY,
    base_url=settings.LLM_DEFAULT_BASE_URL,
))

llm_gateway.register("qwen_local", LLMConfig(
    model=settings.LLM_LOCAL_MODEL,
    api_key="not-needed",
    base_url=settings.LLM_LOCAL_BASE_URL,
    is_local=True,
))
