import pytest
import config

from unittest.mock import AsyncMock
from clients.openai_client import OpenAIClient
from clients.anthropic_client import AnthropicClient
from schemas.llm_request import LLMRequest
from services.llm_manager import AsyncLLMManager


@pytest.mark.asyncio
async def test_select_openai(monkeypatch):
    monkeypatch.setattr(config, "LLM_PROVIDER", "openai")
    monkeypatch.setattr(config, "OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(config, "OPENAI_MODEL", "test-model")

    manager = AsyncLLMManager()

    try:
        assert isinstance(manager.client, OpenAIClient)
    finally:
        await manager.close()


@pytest.mark.asyncio
async def test_select_anthropic(monkeypatch):
    monkeypatch.setattr(config, "LLM_PROVIDER", "anthropic")
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr(config, "ANTHROPIC_MODEL", "test-model")

    manager = AsyncLLMManager()

    try:
        assert isinstance(manager.client, AnthropicClient)
    finally:
        await manager.close()


def test_invalid_provider(monkeypatch):
    monkeypatch.setattr(config, "LLM_PROVIDER", "invalid")

    with pytest.raises(ValueError):
        AsyncLLMManager()


@pytest.mark.asyncio
async def test_manager_generate(monkeypatch):
    monkeypatch.setattr(config, "LLM_PROVIDER", "openai")
    monkeypatch.setattr(config, "OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(config, "OPENAI_MODEL", "test-model")

    manager = AsyncLLMManager()

    mock_generate = AsyncMock(
        return_value="Respuesta simulada"
    )

    monkeypatch.setattr(
        manager.client,
        "generate",
        mock_generate
    )

    try:
        result = await manager.generate(
            LLMRequest(prompt="Hola")
        )

        assert result == "Respuesta simulada"
    finally:
        await manager.close()


@pytest.mark.asyncio
async def test_manager_stream(monkeypatch):
    monkeypatch.setattr(config, "LLM_PROVIDER", "openai")
    monkeypatch.setattr(config, "OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(config, "OPENAI_MODEL", "test-model")

    manager = AsyncLLMManager()

    async def fake_stream(request):
        yield "Hola"
        yield " mundo"

    monkeypatch.setattr(
        manager.client,
        "stream",
        fake_stream
    )

    try:
        chunks = [
            chunk
            async for chunk in manager.stream(
                LLMRequest(prompt="Hola")
            )
        ]

        assert chunks == ["Hola", " mundo"]
        assert "".join(chunks) == "Hola mundo"
    finally:
        await manager.close()