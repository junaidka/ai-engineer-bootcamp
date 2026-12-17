import boto3

REGION = "ap-southeast-2"
MODEL_ID = "amazon.nova-micro-v1:0"

client = boto3.client("bedrock-runtime", region_name=REGION)

# This list holds the whole conversation
messages = []

# --- Turn 1 ---
messages.append({"role": "user", "content": [{"text": "My name is Junaid."}]})

response1 = client.converse(
    modelId=MODEL_ID,
    messages=messages,
    inferenceConfig={"maxTokens": 100},
)

print("Reply 1:", response1["output"]["message"]["content"][0]["text"])
print("Input tokens:", response1["usage"]["inputTokens"])
print("Output tokens:", response1["usage"]["outputTokens"])

# Save the model's reply in the conversation
messages.append(response1["output"]["message"])

# --- Turn 2 ---
messages.append({"role": "user", "content": [{"text": "What is my name?"}]})

response2 = client.converse(
    modelId=MODEL_ID,
    messages=messages,
    inferenceConfig={"maxTokens": 100},
)

print("Reply 2:", response2["output"]["message"]["content"][0]["text"])
print("Input tokens:", response2["usage"]["inputTokens"])
print("Output tokens:", response2["usage"]["outputTokens"])
print("COnten in messages:", messages)