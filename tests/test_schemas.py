import pytest
from pydantic import ValidationError

from llm_gateway.api.schemas import ChatCompletionRequest


def test_minimal_request_is_valid():
    req = ChatCompletionRequest(model="fast", messages=[{"role": "user", "content": "hola"}])
    assert req.temperature == 0.0 and req.stream is False


def test_empty_messages_rejected():
    with pytest.raises(ValidationError):
        ChatCompletionRequest(model="fast", messages=[])


def test_reasoning_effort_none_means_no_preference():
    msgs = [{"role": "user", "content": "hi"}]
    assert ChatCompletionRequest(model="fast", messages=msgs, reasoning_effort="none").reasoning_effort is None
    assert ChatCompletionRequest(model="fast", messages=msgs, reasoning_effort="low").reasoning_effort == "low"
    with pytest.raises(ValidationError):
        ChatCompletionRequest(model="fast", messages=msgs, reasoning_effort="extreme")
