"""Chat logic that can be tested without calling AWS."""
from botocore.exceptions import BotoCoreError, ClientError

INPUT_PRICE = 0.000035   # dollars per 1,000 input tokens
OUTPUT_PRICE = 0.00014   # dollars per 1,000 output tokens
MAX_MESSAGES = 20        # must be even, so history starts with a user message


def calculate_cost(input_tokens, output_tokens):
    """Return the cost in dollars of one model call."""
    return (input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE) / 1000


def trim_history(messages, max_messages=MAX_MESSAGES):
    """Return only the last max_messages items."""
    return messages[-max_messages:]


def ask(client, model_id, system_prompt, messages, user_text):
    """Send one message and return (reply_text, input_tokens, output_tokens).

    Adds the user message and the reply to messages.
    If the call fails, removes the user message and raises the error again.
    """
    messages.append({"role": "user", "content": [{"text": user_text}]})

    try:
        response = client.converse(
            modelId=model_id,
            system=[{"text": system_prompt}],
            messages=messages,
            inferenceConfig={"maxTokens": 200, "temperature": 0.5},
        )
    except (BotoCoreError, ClientError):
        messages.pop()
        raise

    reply = response["output"]["message"]
    messages.append(reply)
    usage = response["usage"]
    return reply["content"][0]["text"], usage["inputTokens"], usage["outputTokens"]