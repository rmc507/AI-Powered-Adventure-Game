"""Everything that talks to the AI model.

The default is DeepSeek Flash on OpenRouter. Put your key in the AI_KEY
environment variable, never in this file. AI_URL and AI_MODEL switch to another
OpenAI-style server, such as Ollama on your own computer.
"""

import json
import os
import urllib.request

URL = os.environ.get("AI_URL", "https://openrouter.ai/api/v1")
MODEL = os.environ.get("AI_MODEL", "deepseek/deepseek-v4.1-flash-1017")
KEY = os.environ.get("AI_KEY", "")

# Extra settings that only OpenRouter understands.
OPENROUTER = {
    "reasoning": {"enabled": False},  # answer right away: faster and cheaper
    "provider": {
        "sort": "price",              # use the cheapest company hosting the model...
        "require_parameters": True,   # ...that supports everything we ask for
    },
}


def _send(system, user, **options):
    """Send one request and return the open connection."""
    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        **options,
    }
    if "openrouter.ai" in URL:
        body.update(OPENROUTER)
    request = urllib.request.Request(
        URL + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + KEY,
            "User-Agent": "adventure-game",
        },
    )
    return urllib.request.urlopen(request, timeout=300)


def write(system, user):
    """Ask for prose. Yields it piece by piece, so it can appear as it is written."""
    with _send(system, user, stream=True, max_tokens=300) as reply:
        for line in reply:
            line = line.decode().strip()
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            choices = json.loads(line[len("data: "):])["choices"]
            if choices:
                yield choices[0]["delta"].get("content") or ""


def choose(system, user, options):
    """Ask for a decision. options is {"question": [allowed answers]}.

    The schema makes the model pick from the lists, e.g. {"action": "attack"}.
    """
    schema = {
        "type": "object",
        "properties": {name: {"type": "string", "enum": allowed} for name, allowed in options.items()},
        "required": list(options),
        "additionalProperties": False,
    }
    response_format = {"type": "json_schema", "json_schema": {"name": "choice", "schema": schema}}
    with _send(system, user, response_format=response_format, temperature=0) as reply:
        answer = json.load(reply)["choices"][0]["message"]["content"]
    return json.loads(answer)
