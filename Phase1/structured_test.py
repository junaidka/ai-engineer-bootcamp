import json
import boto3

REGION = "ap-southeast-2"
MODEL_ID = "amazon.nova-micro-v1:0"
ALLOWED_DIFFICULTIES = ["beginner", "intermediate", "advanced"]

SYSTEM_PROMPT = (
    "You answer questions about AWS services. "
    "Reply with JSON only, with no other text before or after it. "
    "Use exactly these three keys: "
    "'service' is the name of the AWS service that best answers the question. "
    "'difficulty' is exactly one of: beginner, intermediate, advanced. "
    "'answer' is a short answer of no more than two sentences. "
    'Example: {"service": "Amazon S3", "difficulty": "beginner", "answer": "Amazon S3 stores files such as images."} '
)

QUESTION = "How do I run code without managing servers?"

client = boto3.client("bedrock-runtime", region_name=REGION)

response = client.converse(
    modelId=MODEL_ID,
    system=[{"text": SYSTEM_PROMPT}],
    messages=[{"role": "user", "content": [{"text": QUESTION}]}],
    inferenceConfig={"maxTokens": 200, "temperature": 0},
)

reply = response["output"]["message"]["content"][0]["text"]
print("Raw reply:")
print(reply)

# Check 1: was the reply cut off?
if response["stopReason"] != "end_turn":
    exit(f"Reply was cut off ({response['stopReason']}). Increase maxTokens or ask for a shorter answer.")

# Check 2: is it valid JSON with all three keys?
try:
    data = json.loads(reply)
    service = data["service"]
    difficulty = data["difficulty"]
    answer = data["answer"]
except (json.JSONDecodeError, KeyError) as error:
    exit(f"Reply was not valid JSON with the expected keys: {error}")

# Check 3: is the difficulty one of the allowed values?
if difficulty not in ALLOWED_DIFFICULTIES:
    exit(f"Unexpected difficulty '{difficulty}'. Allowed: {ALLOWED_DIFFICULTIES}")

# All checks passed
print("Service:", service)
print("Difficulty:", difficulty)
print("Answer:", answer)