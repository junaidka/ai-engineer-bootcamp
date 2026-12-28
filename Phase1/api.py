"""HTTP API for the AWS tutor chatbot."""
from functools import lru_cache

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from chat_service import ask, calculate_cost, trim_history

REGION = "ap-southeast-2"
MODEL_ID = "amazon.nova-micro-v1:0"
SYSTEM_PROMPT = (
    "You are a friendly tutor for a beginner learning AWS. "
    "The user may tell you things about themselves, such as their name. "
    "Remember these details and use them when the user asks. "
    "Answer in two sentences or less. "
    "If you don't know the answer to an AWS question, say 'I don't know.'"
)

app = FastAPI(title="AWS tutor chatbot")

# session_id -> conversation history. In memory for now; a database in Phase 6.
sessions: dict[str, list] = {}


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=64)
    message: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    reply: str
    input_tokens: int
    output_tokens: int
    cost_usd: float


@lru_cache
def get_client():
    """Create the Bedrock client once and reuse it."""
    return boto3.client("bedrock-runtime", region_name=REGION)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, client=Depends(get_client)):
    history = sessions.setdefault(request.session_id, [])
    try:
        reply, input_tokens, output_tokens = ask(
            client, MODEL_ID, SYSTEM_PROMPT, history, request.message
        )
    except (BotoCoreError, ClientError):
        raise HTTPException(status_code=502, detail="The model call failed. Please try again.")

    sessions[request.session_id] = trim_history(history)
    return ChatResponse(
        reply=reply,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cost_usd=calculate_cost(input_tokens, output_tokens),
    )