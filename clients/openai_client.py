from openai import AsyncOpenAI
from typing import AsyncIterator
from clients.base import BaseLLMClient
from schemas.llm_request import LLMRequest


class OpenAIClient(BaseLLMClient):

    def __init__(self, api_key: str, model: str):
        self.client = AsyncOpenAI(
            api_key=api_key,
            max_retries=0,
            timeout=30.0
        )
        self.model = model

    async def generate(self, request: LLMRequest) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "user", "content": request.prompt}
            ],
            temperature=request.temperature,
            max_completion_tokens=request.max_tokens
        )

        return response.choices[0].message.content or ""

    async def stream(
        self, request: LLMRequest
    ) -> AsyncIterator[str]:

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "user", "content": request.prompt}
            ],
            temperature=request.temperature,
            max_completion_tokens=request.max_tokens,
            stream=True
        )

        async with response:
            async for chunk in response:
                if chunk.choices:
                    content = chunk.choices[0].delta.content

                    if content:
                        yield content

    async def close(self) -> None:
        await self.client.close()