import asyncio
import pytest
import httpx
import openai
import anthropic

from unittest.mock import AsyncMock

from services import resilience


@pytest.fixture(autouse=True)
def disable_retry_delay(monkeypatch):
    monkeypatch.setattr(
        resilience.asyncio,
        "sleep",
        AsyncMock()
    )


@pytest.mark.asyncio
async def test_successful_operation():
    operation = AsyncMock(return_value="OK")

    result = await resilience.execute_with_retry(operation)

    assert result == "OK"
    assert operation.await_count == 1


@pytest.mark.asyncio
async def test_retry_after_timeout():
    operation = AsyncMock(
        side_effect=[TimeoutError(), "OK"]
    )

    result = await resilience.execute_with_retry(operation)

    assert result == "OK"
    assert operation.await_count == 2


@pytest.mark.asyncio
async def test_max_attempts():
    operation = AsyncMock(
        side_effect=TimeoutError()
    )

    with pytest.raises(TimeoutError):
        await resilience.execute_with_retry(operation)

    assert operation.await_count == 3


@pytest.mark.asyncio
async def test_non_retryable_error():
    operation = AsyncMock(
        side_effect=ValueError("Invalid request")
    )

    with pytest.raises(ValueError):
        await resilience.execute_with_retry(operation)

    assert operation.await_count == 1


@pytest.mark.parametrize(
    "status,expected",
    [
        (400, False),
        (401, False),
        (403, False),
        (408, True),
        (429, True),
        (500, True),
        (503, True)
    ]
)
def test_openai_http_errors(status, expected):
    response = httpx.Response(
        status,
        request=httpx.Request(
            "POST",
            "https://example.com"
        )
    )

    error = openai.APIStatusError(
        "Simulated error",
        response=response,
        body=None
    )

    assert resilience.is_retryable(error) == expected


def test_anthropic_rate_limit():
    response = httpx.Response(
        429,
        request=httpx.Request(
            "POST",
            "https://example.com"
        )
    )

    error = anthropic.RateLimitError(
        "Rate limit",
        response=response,
        body=None
    )

    assert resilience.is_retryable(error) is True


@pytest.mark.asyncio
async def test_stream_retry_before_content():
    attempts = 0

    async def operation():
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            raise TimeoutError()

        yield "Hola"
        yield " mundo"

    chunks = [
        chunk
        async for chunk in resilience.stream_with_retry(
            operation
        )
    ]

    assert attempts == 2
    assert "".join(chunks) == "Hola mundo"


@pytest.mark.asyncio
async def test_stream_no_duplicate_content():
    attempts = 0
    chunks = []

    async def operation():
        nonlocal attempts
        attempts += 1

        yield "Hola"
        raise TimeoutError()

    with pytest.raises(TimeoutError):
        async for chunk in resilience.stream_with_retry(
            operation
        ):
            chunks.append(chunk)

    assert attempts == 1
    assert chunks == ["Hola"]


@pytest.mark.asyncio
async def test_connection_error():
    error = openai.APIConnectionError(
        request=httpx.Request(
            "POST",
            "https://example.com"
        )
    )

    operation = AsyncMock(
        side_effect=[error, "Recovered"]
    )

    result = await resilience.execute_with_retry(operation)

    assert result == "Recovered"
    assert operation.await_count == 2


@pytest.mark.asyncio
async def test_rate_limit_retry():
    response = httpx.Response(
        429,
        request=httpx.Request(
            "POST",
            "https://example.com"
        )
    )

    error = openai.RateLimitError(
        "Rate limit",
        response=response,
        body=None
    )

    operation = AsyncMock(
        side_effect=[error, "Recovered"]
    )

    result = await resilience.execute_with_retry(operation)

    assert result == "Recovered"
    assert operation.await_count == 2