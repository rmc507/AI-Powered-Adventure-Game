"""The rules. Plain Python, no AI: this file alone decides what is true.

Every command returns a sentence saying what happened.
"""

import random

from world import DEALS, FOES, HIDING_PLACES, ITEMS, MAP, MOTIVES, PEOPLE, PLACES, QUEST

DIRECTIONS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


def new_game(player):
    culprit, alibis = new_mystery()
    return {
        "culprit": culprit,
        "alibis": alibis,
        "heard": [],         # who has told you their alibi
        "player": player,
        "x": 1, "y": 1,
        "health": 20, "max_health": 20,
        "gold": 10,
        "bag": [],
        "ground": {name: list(place["items"]) for name, place in PLACES.items()},
        "foes": {name: foe["health"] for name, foe in FOES.items()},
        "round": 0,          # how long the current fight has lasted
        "defended": False,   # defending makes your next hit count double
        "done": [],          # finished deals and beaten foes
        "deeds": [],         # what people have heard about you
        "trust": {name: 0 for name in PEOPLE},
        "chats": {name: [] for name in PEOPLE},
    }


def new_mystery():
    """Pick a culprit, and give everyone a story about that night.

    The four innocent people were together in pairs, so their stories match.
    The culprit names someone who will tell you something else.
    """
    culprit, a, b, c, d = random.sample(list(MOTIVES), 5)
    here, there = random.sample(HIDING_PLACES, 2)
    return culprit, {
        a: {"place": here, "with": b},
        b: {"place": here, "with": a},
        c: {"place": there, "with": d},
        d: {"place": there, "with": c},
        culprit: {"place": here, "with": a},  # the lie
    }


# ---------- Questions about the game ----------

def place(game):
    return MAP[game["y"]][game["x"]]


def exits(game):
    """Which way leads where, e.g. {"up": "dungeon"}."""
    result = {}
    for direction, (dx, dy) in DIRECTIONS.items():
        x, y = game["x"] + dx, game["y"] + dy
        if 0 <= y < len(MAP) and 0 <= x < len(MAP[y]):
            result[direction] = MAP[y][x]
    return result


def foe_here(game):
    for name, foe in FOES.items():
        if foe["place"] == place(game) and game["foes"][name] > 0:
            return name
    return None


def people_here(game):
    here = []
    for name, person in PEOPLE.items():
        with_you = person["place"] is None or (name == "Eryndor" and "forgiveness" in game["done"])
        hidden = "after" in person and person["after"] not in game["done"]
        killed = name in FOES and game["foes"][name] <= 0 and not made_peace(game, name)
        if with_you or (person["place"] == place(game) and not hidden and not killed):
            here.append(name)
    return here


def made_peace(game, foe):
    return any(deal.get("foe") == foe and name in game["done"] for name, deal in DEALS.items())


def best(game, power):
    """The best bonus in your bag, e.g. best(game, "weapon")."""
    return max([ITEMS[item].get(power, 0) for item in game["bag"]], default=0)


def step_done(game, step):
    return step["done"] in game["done"] or step.get("or") in game["done"]


def next_step(game):
    """The first unfinished step of the quest, or None when you have won."""
    return next((step for step in QUEST if not step_done(game, step)), None)


def open_deals(game, who):
    """Deals this person would make now if your words are right."""
    return [name for name, deal in DEALS.items()
            if deal["who"] == who and "judge" in deal and name not in game["done"]
            and deal.get("needs") in [None, *game["bag"]] and game["trust"][who] >= 0]


def mystery_is_open(game):
    return "forgiveness" in game["done"] and "truth" not in game["done"]


def alibi(game, who):
    story = game["alibis"][who]
    return f"{who} claims: I was at {story['place']} all night, with {story['with']} and nobody else."


# ---------- Commands ----------

def go(game, where):
    for direction, name in exits(game).items():
        if where in (direction, name):
            break
    else:
        return "You can't go there from here. Type map to look around."
    key = PLACES[name].get("key")
    if key and key not in game["bag"]:
        return f"The {name} is locked. You need a {key}."

    game["x"] += DIRECTIONS[direction][0]
    game["y"] += DIRECTIONS[direction][1]
    game.update(round=0, defended=False)
    result = f"You go {direction} to the {name}."
    if name == "town" and "forgiveness" in game["done"] and "home" not in game["done"]:
        game["done"].append("home")
        game["deeds"].append(f"{game['player']} brought Eryndor home to Kaelin.")
        result += " Eryndor is home!"
    return result


def take(game, item):
    if item not in game["ground"][place(game)]:
        return "There is nothing like that here."
    if foe_here(game):
        return f"The {foe_here(game)} is in the way."
    game["ground"][place(game)].remove(item)
    game["bag"].append(item)
    return f"You take the {item}."


def buy(game, item):
    price = ITEMS.get(item, {}).get("price")
    if place(game) != "town" or not price:
        return "Nobody sells that here."
    if game["gold"] < price:
        return f"The {item} costs {price} gold. You have {game['gold']}."
    game["gold"] -= price
    game["bag"].append(item)
    return f"You buy the {item} for {price} gold."


def use(game, item):
    if item not in game["bag"]:
        return "You don't have that."
    if "heal" not in ITEMS[item]:
        return f"The {item} works by itself, or is meant for someone else."
    game["bag"].remove(item)
    game["health"] = min(game["max_health"], game["health"] + ITEMS[item]["heal"])
    result = f"You use the {item}. You have {game['health']} health."
    return result + (foe_strikes(game, foe_here(game)) if game["round"] else "")


def rest(game):
    if place(game) != "town":
        return "You can only rest in town."
    game["health"] = game["max_health"]
    return "You sleep at the inn. Your health is full."


def give(game, item, who):
    if item not in game["bag"]:
        return "You don't have that."
    if who not in people_here(game) and who != foe_here(game):
        return "They are not here."
    for name, deal in DEALS.items():
        if deal["who"] == who and deal.get("gift") == item and name not in game["done"]:
            game["bag"].remove(item)
            return make_deal(game, name)
    return f"{who.capitalize()} has no use for the {item}."


def accuse(game, who):
    if "home" not in game["done"] or "truth" in game["done"]:
        return "There is nobody to accuse right now."
    if place(game) != "town":
        return "Do this in town, in front of everyone."
    if who not in MOTIVES:
        return "They are not a suspect."
    game["done"].append("truth")
    if who == game["culprit"]:
        game["gold"] += 50
        result = f"{game['player']} accused {who} of locking Eryndor in, and was right. {who} confessed. {MOTIVES[who]}"
    else:
        game["trust"][who] = -3
        result = f"{game['player']} accused {who} of locking Eryndor in, but {who} was innocent. The real culprit was never found."
    game["deeds"].append(result)
    return result


def make_deal(game, name):
    deal = DEALS[name]
    game["done"].append(name)
    game["deeds"].append(deal["then"])
    result = deal["then"]
    if name == "forgiveness":
        game["bag"].remove(deal["needs"])
    if "gives" in deal:
        game["bag"].append(deal["gives"])
        result += f" You receive the {deal['gives']}."
    if "foe" in deal:
        result += foe_gone(game, deal["foe"])
    return result


# ---------- Fighting ----------

def attack(game):
    foe = foe_here(game)
    if not foe:
        return "There is nothing to fight here."
    damage = random.randint(1, 6) + best(game, "weapon")
    if game["defended"]:
        damage *= 2
    game["defended"] = False
    game["foes"][foe] -= damage
    if game["foes"][foe] <= 0:
        game["deeds"].append(f"{game['player']} killed the {foe}.")
        return f"You hit the {foe} for {damage}. The {foe} is dead!" + foe_gone(game, foe)
    return f"You hit the {foe} for {damage}. It has {game['foes'][foe]} health left." + foe_strikes(game, foe)


def defend(game):
    foe = foe_here(game)
    if not foe:
        return "There is nothing to defend against."
    game["defended"] = True
    return "You raise your guard." + foe_strikes(game, foe)


def foe_strikes(game, foe):
    hits = FOES[foe]["hits"]
    damage = max(0, hits[game["round"] % len(hits)] - best(game, "armor"))
    if game["defended"]:
        damage //= 3
    game["health"] -= damage
    game["round"] += 1

    if game["health"] <= 0:
        game.update(x=1, y=1, health=game["max_health"], gold=game["gold"] // 2, round=0, defended=False)
        return f" The {foe} hits you for {damage}. Everything goes dark. Dave drags you back to town. Half your gold is gone."
    result = f" The {foe} hits you for {damage}."
    if game["defended"]:
        result += " Your next hit counts double."
    if game["round"] % len(hits) == len(hits) - 1:
        result += f"\n{FOES[foe]['warning']} Defend!"
    return result


def foe_gone(game, foe):
    """A foe is out of the way, killed or befriended. You get stronger either way."""
    game["foes"][foe] = 0
    game["done"].append(foe)
    game["gold"] += FOES[foe]["gold"]
    game["max_health"] += 3
    game["health"] += 3
    game.update(round=0, defended=False)
    result = f" You gain {FOES[foe]['gold']} gold and 3 health."
    if "loot" in FOES[foe]:
        game["ground"][place(game)].append(FOES[foe]["loot"])
        result += f" It leaves some {FOES[foe]['loot']}."
    return result


def change_trust(game, who, amount):
    before = game["trust"][who]
    game["trust"][who] = max(-3, min(3, before + amount))
    if game["trust"][who] == before:
        return ""
    return f"{who.capitalize()} trusts you {'more' if amount > 0 else 'less'}. ({game['trust'][who]:+})"
