"""The only file that talks to the AI model.

The default is DeepSeek Flash on OpenRouter. Put your key in the AI_KEY
environment variable, never in this file. AI_URL and AI_MODEL switch to another
OpenAI-style server, such as Ollama on your own computer.
"""

import json
import os
import urllib.error
import urllib.request

URL = os.environ.get("AI_URL", "https://openrouter.ai/api/v1")
MODEL = os.environ.get("AI_MODEL", "deepseek/deepseek-v4.1-flash-1017")
KEY = os.environ.get("AI_KEY", "")


def write(system, user, schema=None, max_tokens=400, **options):
    """Ask the AI for text. Yields it piece by piece, as it is written.

    With a schema, the text is JSON that follows that schema.
    """
    body = {
        "model": MODEL,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "stream": True,
        "max_tokens": max_tokens,
        **options,
    }
    if schema:
        body["response_format"] = {"type": "json_schema", "json_schema": {"name": "answer", "schema": schema}}
    if "openrouter.ai" in URL:
        body["reasoning"] = {"enabled": False}  # answer right away: faster and cheaper
        body["provider"] = {"sort": "price", "require_parameters": True}  # cheapest host that can do the job

    request = urllib.request.Request(URL + "/chat/completions", json.dumps(body).encode(), {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + KEY,
        "User-Agent": "adventure-game",
    })
    try:
        reply = urllib.request.urlopen(request, timeout=120)
    except urllib.error.HTTPError as error:
        raise OSError(f"{error}\n{error.read().decode()[:500]}")  # the server's own explanation
    with reply:
        for line in reply:
            line = line.decode().strip()
            if line.startswith("data: {"):
                data = json.loads(line[len("data: "):])
                if "error" in data:
                    raise OSError(data["error"].get("message", "the AI stopped halfway"))
                if data["choices"]:
                    yield data["choices"][0]["delta"].get("content") or ""


def decide(system, user, schema):
    """Ask the AI for a decision. Returns a dictionary that follows the schema."""
    return json.loads("".join(write(system, user, schema, temperature=0)))


# ---------- Short ways to describe the shape of an answer ----------

def one_of(*choices):
    return {"type": "string", "enum": list(choices)}


def fields(**shapes):
    return {"type": "object", "properties": shapes, "required": list(shapes), "additionalProperties": False}
