import boto3

REGION = "ap-southeast-2"
MODEL_ID = "amazon.nova-micro-v1:0"

# "bedrock-runtime" is the service used to send prompts to models
client = boto3.client("bedrock-runtime", region_name=REGION)

response = client.converse(
    modelId=MODEL_ID,
    messages=[
        {"role": "user", "content": [{"text": "My Name is Junaid"}]}
    ],
    inferenceConfig={"maxTokens": 100},  # hard limit on reply length, protects credits
)

print("Reply:", response["output"]["message"]["content"][0]["text"])
print("Input tokens:", response["usage"]["inputTokens"])
print("Output tokens:", response["usage"]["outputTokens"])

response = client.converse(
    modelId=MODEL_ID,
    messages=[
        {"role": "user", "content": [{"text": "What is my name ?"}]}
    ],
    inferenceConfig={"maxTokens": 100},  # hard limit on reply length, protects credits
)

print("Reply:", response["output"]["message"]["content"][0]["text"])
print("Input tokens:", response["usage"]["inputTokens"])
print("Output tokens:", response["usage"]["outputTokens"])