from anthropic import AsyncAnthropic
from typing import AsyncIterator
from clients.base import BaseLLMClient
from schemas.llm_request import LLMRequest


class AnthropicClient(BaseLLMClient):

    def __init__(self, api_key: str, model: str):
        self.client = AsyncAnthropic(
            api_key=api_key,
            max_retries=0,
            timeout=30.0
        )
        self.model = model

    async def generate(self, request: LLMRequest) -> str:
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=request.max_tokens,
            messages=[
                {"role": "user", "content": request.prompt}
            ]
        )

        return "".join(
            block.text
            for block in response.content
            if block.type == "text"
        )

    async def stream(
        self, request: LLMRequest
    ) -> AsyncIterator[str]:

        async with self.client.messages.stream(
            model=self.model,
            max_tokens=request.max_tokens,
            messages=[
                {"role": "user", "content": request.prompt}
            ]
        ) as stream:

            async for text in stream.text_stream:
                yield text

    async def close(self) -> None:
        await self.client.close()