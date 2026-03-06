from openai import OpenAI
from core.config import GROQ_API_KEY, GROQ_MODEL

# Lazy-loaded client to avoid SSL issues at import time
_client = None

# Helper to produce fake responses when API key isn't configured
class _FakeResp:
    def __init__(self, content):
        # mimic {choices: [ {message: {content: ...}} ]}
        class Msg:
            def __init__(self, c):
                self.content = c
        class Choice:
            def __init__(self, c):
                self.message = Msg(c)
        self.choices = [Choice(content)]


def _fake_response(json_mode: bool):
    # return empty object or text depending on caller
    if json_mode:
        return "{}"
    return ""

def get_client():
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )
    return _client

def chat(messages: list[dict], system: str = None, model: str = GROQ_MODEL, temperature: float = 0.2) -> str:
    """Simple chat wrapper. Returns the assistant text response."""
    full_messages = []
    if system:
        full_messages.append({"role": "system", "content": system})
    full_messages.extend(messages)

    # if no API key is provided, skip network call and return dummy text
    if not GROQ_API_KEY:
        print("[groq_client] GROQ_API_KEY is not set, returning empty response")
        return _fake_response(json_mode=False)

    client = get_client()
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

    # if no API key is provided, return empty JSON without calling network
    if not GROQ_API_KEY:
        print("[groq_client] GROQ_API_KEY is not set, returning empty JSON response")
        return _fake_response(json_mode=True)

    client = get_client()
    resp = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=full_messages,
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    return resp.choices[0].message.content