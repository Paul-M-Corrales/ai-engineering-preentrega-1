import pytest
from types import SimpleNamespace
from unittest.mock import AsyncMock

from clients.base import BaseLLMClient
from clients.openai_client import OpenAIClient
from clients.anthropic_client import AnthropicClient
from schemas.llm_request import LLMRequest


def test_base_client_is_abstract():
    with pytest.raises(TypeError):
        BaseLLMClient()


def test_openai_inheritance():
    assert issubclass(OpenAIClient, BaseLLMClient)


def test_anthropic_inheritance():
    assert issubclass(AnthropicClient, BaseLLMClient)


@pytest.mark.asyncio
async def test_openai_generate(monkeypatch):
    client = OpenAIClient("test-key", "test-model")

    response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content="Hola OpenAI")
            )
        ]
    )

    mock_create = AsyncMock(return_value=response)

    monkeypatch.setattr(
        client.client.chat.completions,
        "create",
        mock_create
    )

    try:
        result = await client.generate(
            LLMRequest(prompt="Hola")
        )

        assert result == "Hola OpenAI"
        mock_create.assert_awaited_once()
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_anthropic_generate(monkeypatch):
    client = AnthropicClient("test-key", "test-model")

    response = SimpleNamespace(
        content=[
            SimpleNamespace(
                type="text",
                text="Hola Anthropic"
            )
        ]
    )

    mock_create = AsyncMock(return_value=response)

    monkeypatch.setattr(
        client.client.messages,
        "create",
        mock_create
    )

    try:
        result = await client.generate(
            LLMRequest(prompt="Hola")
        )

        assert result == "Hola Anthropic"
        mock_create.assert_awaited_once()
    finally:
        await client.close()