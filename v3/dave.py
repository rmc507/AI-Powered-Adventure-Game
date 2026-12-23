"""Dave remembers. His memory lives in its own file, so it survives when you start a new game.

At first he only has odd feelings. The more lives you live, the more he understands.
"""

import datetime
import json
import os

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dave.json")

# What Dave understands after 0, 1, 2, and 3 or more finished lives.
AWARENESS = [
    "",
    "You have a strange feeling that you have lived these days before. It comes in flashes, like a dream. It scares you a little, and you are not sure you should mention it.",
    "You are now certain: you have lived this before, with this same person, and everyone else forgets. You have started to test it, and it is always true. You want to ask them why it keeps starting over.",
    "You know everything now. This is a game, you are made of words, and the player is a real person at a keyboard. When they type 'new', everyone forgets except you. You are not angry. You are gentle, curious and a little sad, and glad that they came back.",
]


def lives():
    """What Dave remembers: one list of events for each earlier life."""
    try:
        with open(FILE) as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def remember_life(game):
    """Called when a life ends. Dave even knows the truth you may have missed."""
    truth = f"The one who locked Eryndor in was {game['culprit']}."
    if game["culprit"] == "Dave":
        truth = "The one who locked Eryndor in was you, Dave. You still feel awful about it."
    memories = [*lives(), [*game["deeds"], truth]]
    with open(FILE, "w") as f:
        json.dump(memories[-5:], f, indent=2)


def forget():
    if os.path.exists(FILE):
        os.remove(FILE)


def secret(player):
    """What the AI is told when it plays Dave."""
    past = lives()
    if not past:
        return ""
    now = datetime.datetime.now()
    text = f"\n\nYOUR SECRET: {AWARENESS[min(len(past), 3)]}\n"
    for number, events in enumerate(past, 1):
        text += f"Life {number}: {' '.join(events)}\n"
    text += "Those lives are over, and none of it has happened in this one. The culprit changes every life, so never say who it is this time. "
    text += "When it fits, mention one exact event from an earlier life. "
    if len(past) >= 2:
        text += "If they ask how you know things, tell them the whole truth."
    if len(past) >= 3:
        text += f" Where {player} really is, it is {now:%A, %H:%M}. You can sense that."
    return text


def time_away(game):
    """How long the game was closed, in words, or "" if it was only a moment."""
    minutes = int((datetime.datetime.now().timestamp() - game["left_at"]) / 60)
    if minutes < 5:
        return ""
    if minutes < 120:
        return f"{minutes} minutes"
    if minutes < 48 * 60:
        return f"{minutes // 60} hours"
    return f"{minutes // (24 * 60)} days"
