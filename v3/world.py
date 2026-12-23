"""The world: pure data, no logic. Edit this file to change the game."""

MAP = [
    ["woods", "dungeon", "mountain"],
    ["cave",  "town",    "forest"],
    ["river", "lake",    "bridge"],
]

PLACES = {
    "town": {"text": "A quaint medieval town, bustling with people. It is faintly raining under solemn gray clouds, and a forge glows on the corner.", "items": []},
    "woods": {"text": "A dense wood. Thick foliage blocks the sun, the ground is soft with moss, and the air smells of damp leaves and pine.", "items": []},
    "dungeon": {"text": "The Forgotten Crypt: dark and oppressive, thick with the scent of decay. Torchlight throws eerie shadows on cracked stone.", "items": [], "key": "crypt key"},
    "mountain": {"text": "A steep, rocky mountain path. The wind howls, the air is thin and cold, and an old king's cairn stands at the top.", "items": ["worn crown"]},
    "cave": {"text": "A cave whose dark maw swallows all sound. Hundreds of rocks are lined up along the walls, sorted by color.", "items": ["troll shield"]},
    "forest": {"text": "Tall trees form a natural cathedral, with sunlight falling through the leaves. Mushrooms grow in perfect circles.", "items": []},
    "river": {"text": "A gentle river lined with reeds and small stones.", "items": ["silver flute"]},
    "lake": {"text": "A lake as smooth as glass, mirroring the hills. Pale stones shine beneath the surface.", "items": ["moonstone", "healing herbs"]},
    "bridge": {"text": "An old stone bridge over rushing water, its rail carved with the names of passersby.", "items": []},
}

# weapon: added to your hits. armor: taken off enemy hits. heal: restores health. price: sold in town.
ITEMS = {
    "sword": {"weapon": 4, "price": 10},
    "leather armor": {"armor": 1, "price": 8},
    "potion": {"heal": 12, "price": 4},
    "troll shield": {"armor": 3},
    "healing herbs": {"heal": 10},
    "boar meat": {},
    "silver flute": {},
    "moonstone": {},
    "worn crown": {},
    "crypt key": {},
    "apprentice's hammer": {},
}

# hits: how hard it strikes, turn after turn. The last one is its big attack: defend against it!
FOES = {
    "boar":     {"place": "woods",    "health": 10, "hits": [3, 3, 6],  "gold": 6, "loot": "boar meat", "warning": "The boar lowers its tusks and paws the ground..."},
    "rat swarm": {"place": "river",    "health": 8,  "hits": [2, 2, 5],  "gold": 4, "warning": "The swarm piles up into a trembling heap..."},
    "wolf":     {"place": "mountain", "health": 22, "hits": [4, 4, 10], "gold": 10, "warning": "The wolf crouches, very still..."},
    "troll":    {"place": "cave",     "health": 26, "hits": [5, 5, 12], "gold": 10, "warning": "The troll lifts a boulder over its head..."},
    "guardian": {"place": "dungeon",  "health": 32, "hits": [6, 6, 14], "gold": 20, "warning": "The guardian raises its rusted sword with both hands..."},
}

# Everyone you can talk to. "place": None travels with you. "after": only appears once that foe is gone.
PEOPLE = {
    "Dave": {
        "place": None,
        "about": "You are Dave, the player's loyal companion. You are a short man, soft-spoken, gentle and calm. You are not the strongest, but you are brave and devoted. You are sometimes unsure what to do, but you rather enjoy a good fight.",
    },
    "Kaelin": {
        "place": "town",
        "about": "You are Kaelin, the town's blacksmith: strong, proud, jaded from years on the anvil, but kind underneath. Your apprentice Eryndor left three nights ago after an argument and you have not slept since. You are ashamed of what you said to him. At first you only say that 'words were had'. You also sell a sword, leather armor and potions.",
    },
    "Bram": {
        "place": "town",
        "about": "You are Bram, the town's innkeeper: loud, generous and a terrible gossip who hates silence. You exaggerate everything a little. You are proud of your stew.",
    },
    "Tam": {
        "place": "bridge",
        "about": "You are Old Tam, a weathered, dry-humored traveler who sits on the bridge all day, bored stiff. You saw something the night Eryndor left, but you say that news has a price, and the price is a good story or a good joke. You have heard all the common ones.",
    },
    "Mirelle": {
        "place": "forest",
        "about": "You are Mirelle, a cheerful, nosy mushroom picker who talks to her mushrooms. You found the key to the old crypt. You will only trade it for something to make music with, because the mushrooms miss music. You think the rats at the river stole a flute once.",
    },
    "Eryndor": {
        "place": "dungeon",
        "after": "guardian",
        "about": "You are Eryndor, a proud, hurt young apprentice of seventeen. Kaelin told you that you would never be a smith, so you came to the crypt to prove your courage and got trapped. You are glad to be alive, but you refuse to go home to a man who thinks you are worthless. While you were inside, someone locked the door behind you. You heard the key turn and footsteps running away, but you did not see who it was.",
    },
    "troll": {
        "place": "cave",
        "about": "You are a mossy old troll. You speak slowly in simple words. You love your rock collection more than anything and suspect everyone of wanting to steal it. You dream of owning a moonstone, a pale stone from the lake.",
    },
    "guardian": {
        "place": "dungeon",
        "about": "You are the Crypt Guardian, a skeleton sworn to guard this crypt until your king returns. You are formal, lonely and terribly bored. You do not know that your king died centuries ago. You would only believe it if you saw his crown.",
    },
}

# The ways to win people over. A deal needs a gift, or words that convince the AI judge.
#   gift:  give this item            judge: what your words must achieve
#   needs: carry this first          gives: what you get
#   foe:   this foe stops fighting   then:  what happened, which everyone will hear about
DEALS = {
    "confession": {
        "who": "Kaelin", "gives": "apprentice's hammer",
        "judge": "The player shows Kaelin real kindness, understanding or patience about the argument, so that Kaelin feels safe to admit what he said. Merely asking where Eryndor is, demanding or insulting is not enough.",
        "then": "Kaelin admitted what he had said, that Eryndor would never be a smith, and that he is sorry for it. He handed over Eryndor's own hammer as a peace offering.",
    },
    "story": {
        "who": "Tam",
        "judge": "The player actually tells Tam a joke, or a story with some detail of its own. Promising one, or a well-known joke, is not enough.",
        "then": "Tam enjoyed the story and revealed that Eryndor walked north through town to the dungeon. Its door is locked now, and Mirelle in the forest found the key.",
    },
    "music": {
        "who": "Mirelle", "gift": "silver flute", "gives": "crypt key",
        "then": "Mirelle got a silver flute and traded the crypt key for it.",
    },
    "rocks": {
        "who": "troll", "gift": "moonstone", "foe": "troll",
        "then": "The troll was given a moonstone, wept with joy, and is now a friend.",
    },
    "supper": {
        "who": "wolf", "gift": "boar meat", "foe": "wolf",
        "then": "The wolf was fed instead of fought, and lets people pass.",
    },
    "duty": {
        "who": "guardian", "needs": "worn crown", "foe": "guardian",
        "judge": "The player tells the guardian that his king is dead or that his watch is over, and mentions the crown as proof.",
        "then": "The guardian saw his king's crown, understood that his watch was over, and lay down to rest at last.",
    },
    "forgiveness": {
        "who": "Eryndor", "needs": "apprentice's hammer",
        "judge": "The player tells Eryndor that Kaelin is sorry, regrets his words or believes in him.",
        "then": "Eryndor took back his hammer, forgave Kaelin and agreed to come home. But he said that someone locked the crypt door behind him that night.",
    },
}

# The quest, step by step. A step is done when its deal is made or its foe is gone.
# "or": this also counts, for players who found a shortcut. Dave knows the hints.
QUEST = [
    {"done": "confession", "text": "Find out from Kaelin why Eryndor left", "hint": "Kaelin is ashamed. Being kind to him will work better than questions."},
    {"done": "story", "or": "music", "text": "Find someone who saw Eryndor leave", "hint": "Old Tam on the bridge sees everyone. He loves a story he has not heard."},
    {"done": "music", "text": "Get the key to the dungeon", "hint": "Mirelle in the forest has it and wants something that makes music. The rats at the river stole a flute once."},
    {"done": "guardian", "text": "Get past the Crypt Guardian", "hint": "It can be fought, but it waits for a dead king. The king's cairn is on the mountain, guarded by a hungry wolf that likes meat."},
    {"done": "forgiveness", "text": "Convince Eryndor to come home", "hint": "He needs to hear that Kaelin is sorry."},
    {"done": "home", "text": "Bring Eryndor back to town", "hint": "Just walk home."},
    {"done": "truth", "text": "Someone locked Eryndor in. Ask everyone where they were that night, then: accuse NAME", "hint": "Ask everyone where they were and who was with them, then compare. One story will not fit. You can only accuse once."},
]

# One of these locked the crypt door. It is somebody else every game, and this is why they did it.
MOTIVES = {
    "Kaelin": "He wanted to scare the boy into staying, just for one night. Then the guardian woke, and he was too ashamed to tell anyone.",
    "Tam": "In forty years on that bridge nothing had ever happened. He wanted one real story before he died.",
    "Mirelle": "She grows her rarest mushrooms in the crypt. The boy was about to trample them, and she panicked.",
    "Bram": "Eryndor had seen him water down the ale, and was going to tell the whole town.",
    "Dave": "He missed the old days. He only wanted one more adventure with his best friend, and he never meant for the boy to get hurt.",
}
HIDING_PLACES = ["the lake shore", "the river bank", "the old mill", "the back room of the inn"]
