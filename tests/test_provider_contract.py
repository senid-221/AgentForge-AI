import pytest

from agentforge.providers.base import ModelRequest, ModelResponse


def test_model_request_defaults_and_validation():
    request = ModelRequest(model="example-model", system_prompt="Be precise", user_prompt="Plan")
    assert request.temperature == 0.2
    assert request.max_output_tokens == 4096
    with pytest.raises(ValueError, match="temperature"):
        ModelRequest("m", "", "prompt", temperature=3)


def test_model_response_does_not_require_provider_specific_fields():
    response = ModelResponse(content="hello", provider="mock", model="mock-v1")
    assert response.content == "hello"
    assert response.input_tokens is None
