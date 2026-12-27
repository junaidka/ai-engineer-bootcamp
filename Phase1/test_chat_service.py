import pytest
from botocore.exceptions import BotoCoreError, EndpointConnectionError

from chat_service import ask, calculate_cost, trim_history


class FakeClient:
    """Pretends to be the Bedrock client. Always returns the same reply."""

    def __init__(self, reply_text="Hello Junaid!", input_tokens=10, output_tokens=5):
        self.reply_text = reply_text
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
        self.calls = []   # records what was sent, so tests can check it

    def converse(self, **kwargs):
        self.calls.append(kwargs)
        return {
            "output": {"message": {"role": "assistant", "content": [{"text": self.reply_text}]}},
            "usage": {"inputTokens": self.input_tokens, "outputTokens": self.output_tokens},
        }


class FailingClient:
    """Pretends the network is down."""

    def converse(self, **kwargs):
        raise EndpointConnectionError(endpoint_url="https://fake-endpoint")


def test_ask_returns_reply_and_token_counts():
    client = FakeClient(reply_text="Hi!", input_tokens=12, output_tokens=3)

    reply, input_tokens, output_tokens = ask(client, "fake-model", "Be brief.", [], "Hello")

    assert reply == "Hi!"
    assert input_tokens == 12
    assert output_tokens == 3


def test_ask_adds_user_message_and_reply_to_history():
    messages = []

    ask(FakeClient(), "fake-model", "Be brief.", messages, "My name is Junaid")

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[0]["content"][0]["text"] == "My name is Junaid"
    assert messages[1]["role"] == "assistant"


def test_ask_removes_user_message_when_call_fails():
    messages = []

    with pytest.raises(BotoCoreError):
        ask(FailingClient(), "fake-model", "Be brief.", messages, "Hello")

    assert messages == []


def test_calculate_cost_matches_exit_test_example():
    cost = calculate_cost(116, 25)

    assert cost == pytest.approx(0.00000756)

def test_trim_history_returns_only_last_messages():
    messages = [{"role": "user", "content": [{"text": f"Message {i}"}]} for i in range(30)]

    trimmed = trim_history(messages, max_messages=10)

    assert len(trimmed) == 10
    assert trimmed[0]["content"][0]["text"] == "Message 20"
    assert trimmed[-1]["content"][0]["text"] == "Message 29"

def test_calculate_cost_for_1000_tokens_each():
    cost = calculate_cost(1000, 1000)

    expected_cost = (1000 * 0.000035 + 1000 * 0.00014) / 1000
    assert cost == pytest.approx(expected_cost)
    