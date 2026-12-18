import boto3

REGION = "ap-southeast-2"
MODEL_ID = "amazon.nova-micro-v1:0"
QUESTION = "Suggest one creative name for a new cricket and football turf. Reply with the name only."

client = boto3.client("bedrock-runtime", region_name=REGION)

for temperature in [0.0, 1.0]:
    print(f"--- temperature {temperature} ---")
    for attempt in range(3):
        response = client.converse(
            modelId=MODEL_ID,
            messages=[{"role": "user", "content": [{"text": QUESTION}]}],
            inferenceConfig={"maxTokens": 20, "temperature": temperature},
        )
        print(response["output"]["message"]["content"][0]["text"])