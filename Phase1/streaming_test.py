import boto3

REGION = "ap-southeast-2"
MODEL_ID = "amazon.nova-micro-v1:0"

client = boto3.client("bedrock-runtime", region_name=REGION)

response = client.converse_stream(
    modelId=MODEL_ID,
    messages=[{"role": "user", "content": [{"text": "Explain what AWS Lambda is in 5 sentences."}]}],
    inferenceConfig={"maxTokens": 300},
)

full_text = ""

for event in response["stream"]:
    if "contentBlockDelta" in event:
        piece = event["contentBlockDelta"]["delta"]["text"]
        print(piece, end="", flush=True)
        full_text = full_text + piece
    elif "metadata" in event:
        usage = event["metadata"]["usage"]
        print()
        print("Input tokens:", usage["inputTokens"])
        print("Output tokens:", usage["outputTokens"])

print("Characters received:", len(full_text))