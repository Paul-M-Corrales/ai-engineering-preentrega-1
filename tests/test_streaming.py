import pytest
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

from clients.openai_client import OpenAIClient
from clients.anthropic_client import AnthropicClient
from schemas.llm_request import LLMRequest


async def fake_openai_chunks():
    for text in ["Hola", " mundo"]:
        yield SimpleNamespace(
            choices=[
                SimpleNamespace(
                    delta=SimpleNamespace(content=text)
                )
            ]
        )

    yield SimpleNamespace(choices=[])

    yield SimpleNamespace(
        choices=[
            SimpleNamespace(
                delta=SimpleNamespace(content=None)
            )
        ]
    )


async def fake_anthropic_chunks():
    yield "Hola"
    yield " mundo"


@pytest.mark.asyncio
async def test_openai_stream(monkeypatch):
    client = OpenAIClient("test-key", "test-model")

    response = MagicMock()
    response.__aenter__ = AsyncMock(return_value=response)
    response.__aexit__ = AsyncMock(return_value=False)
    response.__aiter__.side_effect = fake_openai_chunks

    mock_create = AsyncMock(return_value=response)

    monkeypatch.setattr(
        client.client.chat.completions,
        "create",
        mock_create
    )

    try:
        chunks = [
            chunk
            async for chunk in client.stream(
                LLMRequest(prompt="Hola")
            )
        ]

        assert chunks == ["Hola", " mundo"]
        assert "".join(chunks) == "Hola mundo"
        assert mock_create.call_args.kwargs["stream"] is True

        response.__aexit__.assert_awaited_once()

    finally:
        await client.close()


@pytest.mark.asyncio
async def test_anthropic_stream(monkeypatch):
    client = AnthropicClient("test-key", "test-model")

    stream = SimpleNamespace(
        text_stream=fake_anthropic_chunks()
    )

    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=stream)
    context.__aexit__ = AsyncMock(return_value=False)

    mock_stream = MagicMock(return_value=context)

    monkeypatch.setattr(
        client.client.messages,
        "stream",
        mock_stream
    )

    try:
        chunks = [
            chunk
            async for chunk in client.stream(
                LLMRequest(prompt="Hola")
            )
        ]

        assert chunks == ["Hola", " mundo"]
        assert "".join(chunks) == "Hola mundo"

        context.__aexit__.assert_awaited_once()

    finally:
        await client.close()