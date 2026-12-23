"""The world: pure data, no logic. Edit this file to make the game your own."""

PLAYER = "Robert"

MAP = [
    ["woods", "dungeon", "mountain"],
    ["cave",  "town",    "forest"],
    ["river", "lake",    "bridge"],
]

PLACES = {
    "town": "A quaint medieval town, bustling with people. Children play in the street and a blacksmith's hammer rings out. It is faintly raining under solemn gray clouds.",
    "dungeon": "The Forgotten Crypt: dark and oppressive, thick with the scent of decay. Torchlight throws eerie shadows on cracked stone, and distant whispers echo.",
    "woods": "A dense wood. Thick foliage blocks the sun, the ground is soft with moss, and the air smells of damp leaves and pine.",
    "cave": "A cave whose dark maw swallows all sound. The air is chill and smells of damp earth and something musky and ancient.",
    "mountain": "A steep, rocky mountain path. The wind howls, the air is thin and cold, and the world stretches out far below.",
    "forest": "Tall trees form a natural cathedral, with sunlight falling through the leaves in scattered patterns.",
    "river": "A gentle river lined with reeds and small stones. Dragonflies skim the water.",
    "lake": "A lake as smooth as glass, mirroring the hills. Only the call of a loon breaks the silence.",
    "bridge": "An old stone bridge over rushing water, its rail carved with the names of passersby.",
}

# One of these is picked at random on each visit, so no two trips feel the same.
MOODS = [
    "Everything is strangely quiet.",
    "Something small scurries out of sight.",
    "The weather is turning.",
    "There are fresh footprints on the ground.",
    "A cold wind picks up.",
    "For a moment, it is beautiful here.",
]

# place: None means the character travels with the player.
PEOPLE = {
    "Dave": {
        "place": None,
        "role": "your companion",
        "about": f"You are Dave, {PLAYER}'s loyal companion. You are a short man, soft-spoken, gentle and calm. You are not the strongest, but you are brave and devoted. You are sometimes unsure what to do, but you have no problem with hunting or fighting, and you rather enjoy it.",
    },
    "Kaelin": {
        "place": "town",
        "role": "the blacksmith",
        "about": "You are Kaelin, a strong and proud blacksmith, slightly jaded from years on the anvil but kind underneath. You sell a sword (8 gold), a shield (8 gold) and a potion (3 gold), and your prices are fixed. Your young apprentice Eryndor is missing and you are worried sick. You do not know where he went, but a traveler at the bridge, southeast of town, sees everyone who passes. You want someone to bring him home.",
    },
    "Traveler": {
        "place": "bridge",
        "role": "a traveler on the bridge",
        "about": "You are a weathered traveler resting on the old bridge. You speak in a dry, unhurried way and notice everyone who passes.",
    },
}

# These teach the AI to turn words into actions. If it misreads you, add an example here.
EXAMPLES = """
"go north" -> move, up, Narrator
"let's head to the lake" -> move, lake, Narrator
"I'll take the sword, here's the money" -> buy, sword, Kaelin
"how much is the sword?" -> talk, none, Kaelin
"would you sell it for less?" -> talk, none, Kaelin
"give me all your gold" -> talk, none, Kaelin
"what should we do, Dave?" -> talk, none, Dave
"stab it" -> attack, boar, Narrator
"grab the dagger" -> take, dagger, Narrator
"drink the potion" -> use, potion, Narrator
"I climb a tree and look around" -> other, none, Narrator
"""

NARRATOR = "You are the narrator of a text adventure game. You are vivid and dramatic."

# damage is added to your attacks, armor is taken off enemy attacks, heal restores health.
# price means Kaelin sells it. place means it is lying there to be found.
ITEMS = {
    "sword":  {"damage": 4, "price": 8},
    "shield": {"armor": 2, "price": 8},
    "potion": {"heal": 12, "price": 3},
    "dagger": {"damage": 2, "place": "river"},
    "herbs":  {"heal": 8, "place": "lake"},
}

# hit is the most damage the monster can do in one blow.
MONSTERS = {
    "boar":     {"place": "woods",    "health": 8,  "hit": 4, "gold": 6},
    "guardian": {"place": "dungeon",  "health": 18, "hit": 6, "gold": 10},
    "troll":    {"place": "cave",     "health": 18, "hit": 6, "gold": 10},
    "wolf":     {"place": "mountain", "health": 18, "hit": 6, "gold": 10},
}

# Eryndor is hidden in one of these at random each new game.
HIDEOUTS = ["dungeon", "cave", "mountain"]
