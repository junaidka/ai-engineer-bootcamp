import boto3
from botocore.exceptions import BotoCoreError, ClientError

REGION = "ap-southeast-2"
MODEL_ID = "amazon.nova-micro-v1:0"
SYSTEM_PROMPT=    "You are a tutor for a beginner learning AWS. Answer in two sentences or less. " \
"If you don't know the answer, say 'I don't know.'"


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

    # TODO 1: add the user's message to the messages list
    messages.append({"role": "user", "content": [{"text": user_text}]})
    try:
        response = client.converse(
            modelId=MODEL_ID,
            system=[{"text": SYSTEM_PROMPT}],
            messages=messages,
            inferenceConfig={"maxTokens": 200, "temperature": 0.5},
        )
    except (BotoCoreError, ClientError) as error:
        print("Call failed:", error)
        messages.pop()  # remove the last user message if the call fails
        continue


    messages.append(response["output"]["message"])

    print("Bot:", response["output"]["message"]["content"][0]["text"])

    input_tokens = response["usage"]["inputTokens"]
    output_tokens = response["usage"]["outputTokens"]
    cost = (input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE) / 1000
    total_cost = total_cost + cost

    print(f"[in: {input_tokens}, out: {output_tokens}, total: ${total_cost:.6f}]")
