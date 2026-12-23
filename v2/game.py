"""A text adventure where Python keeps the facts and the AI tells the story.

Every turn has three steps:
  1. understand()  The AI turns what you typed into one simple action.
  2. do_action()   Plain Python decides what really happens. No AI here.
  3. tell()        The AI tells you about it, as the narrator or a character.
"""

import json
import os
import random

import ai
from world import EXAMPLES, HIDEOUTS, ITEMS, MAP, MONSTERS, MOODS, NARRATOR, PEOPLE, PLACES, PLAYER

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "save.json")
MAX_HEALTH = 20
DIRECTIONS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
GREEN, YELLOW, NORMAL = "\033[92m", "\033[93m", "\033[0m"
HELP = """Just type what you want to do or say, for example:
  ask Dave what he thinks  /  buy the sword  /  attack the boar  /  drink the potion
Quick commands: up, down, left, right, look, map, new, quit"""


# ---------- The game state: everything that is true right now ----------

def new_game():
    return {
        "x": 1, "y": 1,
        "health": MAX_HEALTH,
        "gold": 10,
        "bag": [],
        "ground": {name: item["place"] for name, item in ITEMS.items() if "place" in item},
        "monsters": {name: monster["health"] for name, monster in MONSTERS.items()},
        "hideout": random.choice(HIDEOUTS),
        "found": False,    # is Eryndor with you?
        "won": False,
        "summary": "",     # older events, squeezed into a few sentences
        "recent": [],      # the latest events, word for word
    }


def save(game):
    with open(SAVE_FILE, "w") as f:
        json.dump(game, f, indent=2)


def load():
    try:
        with open(SAVE_FILE) as f:
            return json.load(f)
    except FileNotFoundError:
        return new_game()


# ---------- Small questions about the state ----------

def place(game):
    return MAP[game["y"]][game["x"]]


def people_here(game):
    return [name for name, person in PEOPLE.items() if person["place"] in (None, place(game))]


def monsters_here(game):
    return [name for name, health in game["monsters"].items()
            if health > 0 and MONSTERS[name]["place"] == place(game)]


def items_here(game):
    return [name for name, where in game["ground"].items() if where == place(game)]


def items_for_sale(game):
    return [name for name, item in ITEMS.items() if "price" in item] if place(game) == "town" else []


def exits(game):
    """Which way leads where, e.g. {"up": "dungeon"}."""
    result = {}
    for direction, (dx, dy) in DIRECTIONS.items():
        x, y = game["x"] + dx, game["y"] + dy
        if 0 <= y < len(MAP) and 0 <= x < len(MAP[y]):
            result[direction] = MAP[y][x]
    return result


def best(game, power):
    """The best bonus in your bag, e.g. best(game, "damage")."""
    return max([ITEMS[item].get(power, 0) for item in game["bag"]], default=0)


def surroundings(game):
    """Everything around the player, described for the AI."""
    people = [f"{name} ({PEOPLE[name]['role']})" for name in people_here(game)]
    return f"""Ways to go: {exits(game)}
People here: {people}
Living monsters here: {monsters_here(game)}
Lying on the ground: {items_here(game)}
For sale: {items_for_sale(game)}"""


# ---------- Step 1: understand what the player typed ----------

def understand(game, text):
    system = f"""You turn a player's words into one game action.
action:
- move: go somewhere
- take: pick up something lying on the ground
- buy: the player clearly agrees to pay the price. Questions and haggling are talk, not buy.
- use: drink or use up something in the bag
- attack: fight a monster
- talk: say or ask something to a person
- other: anything else
target: the thing or direction the action is about. For talk and other, it is none.
speaker: for talk, the person being spoken to. If that is unclear, whoever spoke last. For anything else, Narrator.

Examples:
{EXAMPLES}"""

    last_lines = "\n".join(game["recent"][-2:])
    situation = f"""{surroundings(game)}
All places: {list(PLACES)}
In the bag: {game["bag"]}

Just now:
{last_lines}

The player types: {text}"""

    # The model may only answer with things that exist right now.
    targets = [*exits(game), *PLACES, *monsters_here(game), *items_here(game), *items_for_sale(game), *game["bag"], "none"]
    return ai.choose(system, situation, {
        "action": ["move", "take", "buy", "use", "attack", "talk", "other"],
        "target": list(dict.fromkeys(targets)),  # removes duplicates
        "speaker": ["Narrator", *people_here(game)],
    })


# ---------- Step 2: the rules. Each returns a sentence saying what happened ----------

def do_action(game, action, target):
    rules = {"move": move, "take": take, "buy": buy, "use": use, "attack": attack}
    if action in rules:
        return rules[action](game, target)
    return ""  # talking changes nothing


def move(game, target):
    goal = exits(game).get(target, target)  # turns "up" into "dungeon"
    if goal not in PLACES or goal == place(game):
        return "You can't go that way."
    for y, row in enumerate(MAP):
        if goal in row:
            game["x"], game["y"] = row.index(goal), y
    result = f"You go to the {goal}."
    if place(game) == "town" and game["found"] and not game["won"]:
        game["won"] = True
        game["gold"] += 50
        result += " Eryndor runs into Kaelin's arms. He is home! Kaelin gives you 50 gold. YOU WIN!"
    return result


def take(game, item):
    if item not in items_here(game):
        return "There is nothing like that to take."
    del game["ground"][item]
    game["bag"].append(item)
    return f"You take the {item}."


def buy(game, item):
    if item not in items_for_sale(game):
        return "Nobody is selling that here."
    price = ITEMS[item]["price"]
    if game["gold"] < price:
        return f"The {item} costs {price} gold. You only have {game['gold']}."
    game["gold"] -= price
    game["bag"].append(item)
    return f"You buy the {item} for {price} gold."


def use(game, item):
    if item not in game["bag"]:
        return "You don't have that."
    if "heal" not in ITEMS[item]:
        return f"You hold the {item} ready. It helps you in a fight."
    game["bag"].remove(item)
    game["health"] = min(MAX_HEALTH, game["health"] + ITEMS[item]["heal"])
    return f"You use the {item}. Your health is now {game['health']}."


def attack(game, monster):
    if monster not in monsters_here(game):
        return "There is nothing like that to fight here."

    damage = random.randint(1, 6) + best(game, "damage")
    game["monsters"][monster] -= damage
    result = f"You hit the {monster} for {damage}."

    if game["monsters"][monster] <= 0:
        gold = MONSTERS[monster]["gold"]
        game["gold"] += gold
        result += f" The {monster} is dead! You find {gold} gold."
        if place(game) == game["hideout"]:
            game["found"] = True
            result += " Behind it you find Eryndor, alive! He follows you. Take him home to town."
        return result

    hurt = max(0, random.randint(1, MONSTERS[monster]["hit"]) - best(game, "armor"))
    game["health"] -= hurt
    result += f" It has {game['monsters'][monster]} health left. It hits you for {hurt}."

    if game["health"] <= 0:
        game["health"] = MAX_HEALTH
        game["gold"] //= 2
        game["x"], game["y"] = 1, 1
        result += " Everything goes dark. Dave drags you back to town. You wake up healed, but half your gold is gone."
    return result


# ---------- Step 3: tell the story ----------

def facts(game):
    """What the storyteller needs to know. This stops the AI from making things up."""
    lines = [
        f"Place: the {place(game)}. {PLACES[place(game)]}",
        surroundings(game),
        f"{PLAYER} has {game['health']} of {MAX_HEALTH} health, {game['gold']} gold, and carries: {game['bag']}",
    ]
    if game["won"]:
        lines.append("Eryndor, Kaelin's apprentice, is safely home.")
    elif game["found"]:
        lines.append(f"Eryndor, Kaelin's lost apprentice, is with {PLAYER} and must be taken to town.")
    return "\n".join(lines)


def tell(game, speaker, player_text, result):
    """Print the reply as it is written, and remember it."""
    about = NARRATOR if speaker == "Narrator" else PEOPLE[speaker]["about"]
    if speaker == "Traveler":
        about += f" You saw a boy named Eryndor heading for the {game['hideout']}. Say so if asked."

    system = f"""{about}
Reply only as {speaker}, in 1 to 3 sentences. Do not write anyone else's words.
Talk to {PLAYER} as "you". Never decide what {PLAYER} does next.
The facts below are true. Never invent items, gold, monsters, people or places beyond them.

FACTS
{facts(game)}

STORY SO FAR
{game["summary"]}
{chr(10).join(game["recent"])}"""

    user = f"{PLAYER}: {player_text}"
    if result:
        user += f"\nWhat just happened: {result}"

    reply = ""
    print(GREEN + f"{speaker}: ", end="", flush=True)
    for piece in ai.write(system, user):
        print(piece, end="", flush=True)
        reply += piece
    print(NORMAL)
    game["recent"] += [user, f"{speaker}: {reply.strip()}"]


def shorten_memory(game):
    """When the story gets long, squeeze the older half into a summary."""
    if len(game["recent"]) < 24:
        return
    old, new = game["recent"][:12], game["recent"][12:]
    system = "Summarize this adventure in at most 6 sentences. Keep names, promises and unfinished business."
    game["summary"] = "".join(ai.write(system, game["summary"] + "\n" + "\n".join(old)))
    game["recent"] = new


# ---------- The screen ----------

def yellow(text):
    return YELLOW + text + NORMAL


def show_map(game):
    for y, row in enumerate(MAP):
        print("  ".join((f"[{name}]" if (x, y) == (game["x"], game["y"]) else f" {name} ").ljust(10)
                        for x, name in enumerate(row)))


def show_status(game):
    bag = ", ".join(game["bag"]) or "empty"
    print(yellow(f"[{place(game)} | health {game['health']}/{MAX_HEALTH} | gold {game['gold']} | bag: {bag}]"))


# ---------- The game loop ----------

def play_turn(game, text):
    if text in DIRECTIONS:  # quick commands skip step 1
        action, target, speaker = "move", text, "Narrator"
    elif text == "look":
        action, target, speaker = "other", "none", "Narrator"
    else:
        choice = understand(game, text)
        action, target, speaker = choice["action"], choice["target"], choice["speaker"]

    old_place = place(game)
    result = do_action(game, action, target)
    if result:
        print(yellow(result))
    if place(game) != old_place or text == "look":
        result += " Describe the place. " + random.choice(MOODS)

    tell(game, speaker, text, result)
    shorten_memory(game)


def main():
    game = load()
    print(yellow(f"Welcome to the adventure, {PLAYER}!"))
    print(HELP)

    while True:
        show_status(game)
        text = input(yellow(">>> ")).strip()
        if text == "quit":
            break
        elif text in ("h", "help"):
            print(HELP)
        elif text == "map":
            show_map(game)
        elif text == "new":
            game = new_game()
            print("A new adventure begins.")
        elif text:
            try:
                play_turn(game, text)
            except OSError as error:
                print(f"{NORMAL}\nThe AI at {ai.URL} did not answer: {error}")
                if not ai.KEY:
                    print("AI_KEY is not set. See the README.")
        save(game)


if __name__ == "__main__":
    main()
