import boto3
from botocore.exceptions import BotoCoreError, ClientError

REGION = "ap-southeast-2"
MODEL_ID = "amazon.nova-micro-v1:0"
MAX_MESSAGES = 20
SYSTEM_PROMPT = (
    "You are a friendly tutor for a beginner learning AWS. "
    "The user may tell you things about themselves, such as their name. "
    "Remember these details and use them when the user asks. "
    "Answer in two sentences or less. "
    "If you don't know the answer to an AWS question, say 'I don't know.'"
)

# Approximate prices in dollars per 1,000 tokens
INPUT_PRICE = 0.000035
OUTPUT_PRICE = 0.00014

client = boto3.client("bedrock-runtime", region_name=REGION)

messages = []
total_cost = 0

print("Chatbot ready. Type 'exit' to stop.")

while True:
    user_text = input("You: ").strip()

    if user_text.lower() == "exit":
        break
    if user_text == "":
        continue

    # Add the user's message to the history
    messages.append({"role": "user", "content": [{"text": user_text}]})

    try:
        response = client.converse_stream(
            modelId=MODEL_ID,
            system=[{"text": SYSTEM_PROMPT}],
            messages=messages,
            inferenceConfig={"maxTokens": 200, "temperature": 0.5},
        )

        full_text = ""
        input_tokens = 0
        output_tokens = 0

        print("Bot: ", end="", flush=True)
        for event in response["stream"]:
            if "contentBlockDelta" in event:
                piece = event["contentBlockDelta"]["delta"]["text"]
                print(piece, end="", flush=True)
                full_text = full_text + piece
            elif "metadata" in event:
                input_tokens = event["metadata"]["usage"]["inputTokens"]
                output_tokens = event["metadata"]["usage"]["outputTokens"]
        print()

    except (BotoCoreError, ClientError) as error:
        print()
        print("Call failed:", error)
        messages.pop()
        continue

    messages.append({"role": "assistant", "content": [{"text": full_text}]})
    messages = messages[-MAX_MESSAGES:]  # Keep only the last MAX_MESSAGES messages

    cost = (input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE) / 1000
    total_cost = total_cost + cost

    print(f"[in: {input_tokens}, out: {output_tokens}, total: ${total_cost:.6f}]")