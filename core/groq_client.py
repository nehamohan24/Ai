from openai import OpenAI
from core.config import GROQ_API_KEY, GROQ_MODEL

# Groq is OpenAI-compatible — we just point the base_url at Groq
client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

def chat(messages: list[dict], system: str = None, model: str = GROQ_MODEL, temperature: float = 0.2) -> str:
    """Simple chat wrapper. Returns the assistant text response."""
    full_messages = []
    if system:
        full_messages.append({"role": "system", "content": system})
    full_messages.extend(messages)

    resp = client.chat.completions.create(
        model=model,
        messages=full_messages,
        temperature=temperature,
    )
    return resp.choices[0].message.content

def chat_json(messages: list[dict], system: str = None) -> str:
    """Forces JSON output mode."""
    full_messages = []
    if system:
        full_messages.append({"role": "system", "content": system})
    full_messages.extend(messages)

    resp = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=full_messages,
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    return resp.choices[0].message.content