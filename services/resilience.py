import asyncio
import openai
import anthropic


MAX_ATTEMPTS = 3
TIMEOUT_SECONDS = 30


def is_retryable(error: Exception) -> bool:

    if isinstance(error, (
        TimeoutError,
        openai.APIConnectionError,
        anthropic.APIConnectionError
    )):
        return True

    if isinstance(error, (
        openai.APIStatusError,
        anthropic.APIStatusError
    )):
        return (
            error.status_code in (408, 429)
            or 500 <= error.status_code < 600
        )

    return False


async def execute_with_retry(operation):

    for attempt in range(MAX_ATTEMPTS):

        try:
            async with asyncio.timeout(TIMEOUT_SECONDS):
                return await operation()

        except Exception as error:

            if (
                not is_retryable(error)
                or attempt == MAX_ATTEMPTS - 1
            ):
                raise

            delay = 2 ** attempt

            print(
                f"Error temporal. "
                f"Reintentando en {delay}s..."
            )

            await asyncio.sleep(delay)


async def stream_with_retry(operation):

    for attempt in range(MAX_ATTEMPTS):

        received_content = False

        try:
            async for chunk in operation():

                received_content = True

                yield chunk

            return

        except Exception as error:

            if (
                received_content
                or not is_retryable(error)
                or attempt == MAX_ATTEMPTS - 1
            ):
                raise

            delay = 2 ** attempt

            print(
                f"Error de streaming. "
                f"Reintentando en {delay}s..."
            )

            await asyncio.sleep(delay)