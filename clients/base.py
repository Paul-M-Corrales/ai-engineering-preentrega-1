from abc import ABC, abstractmethod
from typing import AsyncIterator
from schemas.llm_request import LLMRequest


class BaseLLMClient(ABC):

    @abstractmethod
    async def generate(self, request: LLMRequest) -> str:
        pass

    @abstractmethod
    def stream(self, request: LLMRequest) -> AsyncIterator[str]:
        pass
    
    @abstractmethod
    async def close(self) -> None:
        pass