# Adventure Game, version 2

A rebuild of the original game (in the folder above, unchanged). Python keeps the facts, and the AI tells the story.

**Your quest:** Kaelin the blacksmith's apprentice, Eryndor, is missing. Find him and bring him home. He is somewhere different every game.

## Play

You need Python 3 and an [OpenRouter key](https://openrouter.ai/keys). There is nothing to `pip install`.

Windows PowerShell:

```powershell
$env:AI_KEY = "your-key"
python game.py
```

Mac or Linux:

```sh
export AI_KEY="your-key"
python game.py
```

Never put the key in a file here, or it could end up on GitHub.

Type what you want to do or say: `ask Dave what he thinks`, `buy the sword`, `attack the boar`.
Quick commands: `up`, `down`, `left`, `right`, `look`, `map`, `new`, `quit`. The game saves itself.

## How a turn works

```
you type: "smack that pig with my sword"
   1. understand()  AI      -> {"action": "attack", "target": "boar", "speaker": "Narrator"}
   2. do_action()   Python  -> "You hit the boar for 7. It has 1 health left..."
   3. tell()        AI      -> "Narrator: Your blade sings through the damp air..."
```

The AI never touches your gold, health or bag. You can sweet-talk it into *saying* you are rich, but only step 2 can make it true. The yellow text is always the truth.

## Files, in reading order

| File | What it is |
|---|---|
| `world.py` | Map, places, people, items, monsters. Only data. Edit this to make your own world. |
| `game.py` | The game state, the three steps, and the main loop. |
| `ai.py` | The two ways to ask the AI: `write()` for prose, `choose()` for a decision. |
| `test_game.py` | Checks the rules without an AI: `python -m unittest` |

## Changing the AI model

The default is `deepseek/deepseek-v4.1-flash-1017` on OpenRouter. Set `AI_MODEL` to use another one.

To play free and offline with [Ollama](https://ollama.com), run `ollama pull llama3.1` and set:

- `AI_URL` to `http://localhost:11434/v1`
- `AI_MODEL` to `llama3.1`

Any OpenAI-compatible server works if it supports JSON schema output.
