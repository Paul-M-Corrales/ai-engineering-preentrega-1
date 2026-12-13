import pytest
from pydantic import ValidationError
from schemas.llm_request import LLMRequest


def test_valid_request():
    request = LLMRequest(prompt="Hola")
    assert request.prompt == "Hola"
    assert request.temperature == 0.7
    assert request.max_tokens == 1024


@pytest.mark.parametrize("prompt", ["", "   "])
def test_invalid_prompt(prompt):
    with pytest.raises(ValidationError):
        LLMRequest(prompt=prompt)


@pytest.mark.parametrize("temperature", [-1, 1.5, 5])
def test_invalid_temperature(temperature):
    with pytest.raises(ValidationError):
        LLMRequest(
            prompt="Hola",
            temperature=temperature
        )


@pytest.mark.parametrize("max_tokens", [0, -1, 4097])
def test_invalid_max_tokens(max_tokens):
    with pytest.raises(ValidationError):
        LLMRequest(
            prompt="Hola",
            max_tokens=max_tokens
        )


def test_extra_fields():
    with pytest.raises(ValidationError):
        LLMRequest(
            prompt="Hola",
            unknown_field=True
        )


def test_strip_whitespace():
    request = LLMRequest(prompt="  Hola  ")
    assert request.prompt == "Hola"


def test_immutable_request():
    request = LLMRequest(prompt="Hola")

    with pytest.raises(ValidationError):
        request.prompt = ""