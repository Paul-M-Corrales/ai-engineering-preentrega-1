from typing import AsyncIterator
from schemas.llm_request import LLMRequest
from services.resilience import (
    execute_with_retry,
    stream_with_retry
)

from clients.base import BaseLLMClient
from clients.openai_client import OpenAIClient
from clients.anthropic_client import AnthropicClient

import config


class AsyncLLMManager:

    def __init__(self):
        self.client: BaseLLMClient = self._create_client()

    def _create_client(self) -> BaseLLMClient:

        if config.LLM_PROVIDER == "openai":
            return OpenAIClient(
                api_key=config.OPENAI_API_KEY,
                model=config.OPENAI_MODEL
            )

        elif config.LLM_PROVIDER == "anthropic":
            return AnthropicClient(
                api_key=config.ANTHROPIC_API_KEY,
                model=config.ANTHROPIC_MODEL
            )

        else:
            raise ValueError(
                "Proveedor de IA no soportado"
            )

    async def generate(self, request: LLMRequest) -> str:
        return await execute_with_retry(
            lambda: self.client.generate(request)
        )

    async def stream(self, request: LLMRequest) -> AsyncIterator[str]:
        async for chunk in stream_with_retry(
            lambda: self.client.stream(request)
        ):
            yield chunk

    async def close(self) -> None:
        await self.client.close()
    
    async def close(self) -> None:
        await self.client.close()