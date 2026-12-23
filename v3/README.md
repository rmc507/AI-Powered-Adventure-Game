# The Blacksmith's Apprentice (version 3)

A text adventure with fixed rules and living characters. Kaelin the blacksmith has lost his apprentice. Find Eryndor and bring him home, with Dave at your side.

## Play

You need Python 3 and an [OpenRouter key](https://openrouter.ai/keys). There is nothing to install.

```sh
read -rsp "OpenRouter key: " AI_KEY && export AI_KEY
python3 game.py
```

Never put the key in a file here, or it could end up on GitHub.

- `help` shows the commands.
- `talk kaelin` starts a conversation. Inside it, type whatever you like.
- Every danger can be fought. Most can also be solved another way.
- Stuck? `talk dave`.

## What the AI does, and what it can't

Python runs the map, fights, items and quest. The AI has three jobs:

| Job | Example |
|---|---|
| **Narrator** | Describes what the rules decided. |
| **Actor** | Plays everyone. They remember your talks and hear about your deeds. |
| **Judge** | Decides whether your words met a condition written in `world.py`, such as "tells Tam a story with some detail of its own". |

There is no magic phrase to find: Tam wants a good story, and you have to tell him one. But the AI can only answer "met" or "not met". Python decides what that gives you, so you can't talk your way to 1,000 gold.

**Yellow text comes from the rules and is always true. Green text is the AI.**

## Files, in reading order

| File | What it is |
|---|---|
| `world.py` | Places, items, enemies, people, deals and the quest. Only data. Edit this to change the game. |
| `rules.py` | What every command really does. No AI. |
| `game.py` | The AI's three jobs, conversations, and the main loop. |
| `screen.py` | How it looks. |
| `ai.py` | The connection to the model. |
| `test_game.py` | Checks the rules without an AI: `python3 -m unittest` |

## Changing the AI model

The default is `deepseek/deepseek-v4.1-flash-1017` on OpenRouter. Set `AI_MODEL` to use another one, or `AI_URL` for another OpenAI-compatible server that supports JSON schema output.
