"""Everything about how the game looks in the terminal."""

import shutil

import rules
from world import FOES, ITEMS, MAP, PLACES, QUEST

GREEN, YELLOW, RED, BOLD, NORMAL = "\033[92m", "\033[93m", "\033[91m", "\033[1m", "\033[0m"


def title(text):
    print(f"\n{BOLD}{YELLOW}{text}{NORMAL}")


def note(text):
    """Yellow text comes straight from the rules, so it is always true."""
    if text:
        print(YELLOW + text + NORMAL)


def say(speaker, pieces, keep_lines=False):
    """Print a reply in green while the AI is still writing it. Returns the whole text."""
    width = min(80, shutil.get_terminal_size().columns)
    print(f"{BOLD}{GREEN}{speaker}:{NORMAL}{GREEN}", end="", flush=True)
    column, text, printed = len(speaker) + 1, "", 0
    if keep_lines:  # for poems
        print("\n" + "".join(pieces).strip() + NORMAL)
        return ""
    for piece in pieces:
        text += piece
        words = text.split()
        for word in words[printed:-1]:  # the last word may not be finished yet
            column = print_word(word, column, width)
            printed += 1
    for word in text.split()[printed:]:
        column = print_word(word, column, width)
    print(NORMAL)
    return " ".join(text.split())


def print_word(word, column, width):
    """Print one word, on a new line if it does not fit. Returns the new column."""
    if column + 1 + len(word) > width:
        print("\n" + word, end="", flush=True)
        return len(word)
    print(" " + word, end="", flush=True)
    return column + 1 + len(word)


def show_place(game):
    here = rules.place(game)
    foe = rules.foe_here(game)
    print(f"\n{BOLD}{here.upper()}{NORMAL}\n{PLACES[here]['text']}")
    print("Ways: " + ", ".join(f"{direction} ({name})" for direction, name in rules.exits(game).items()))
    print("People: " + ", ".join(name.capitalize() for name in rules.people_here(game)))
    if game["ground"][here]:
        print("Items: " + ", ".join(game["ground"][here]))
    if here == "town":
        print("For sale: " + ", ".join(f"{name} ({item['price']} gold)" for name, item in ITEMS.items() if "price" in item))
    if foe:
        print(f"{RED}Enemy: {foe} ({game['foes'][foe]} health){NORMAL}")


def show_map(game):
    for y, row in enumerate(MAP):
        print("  ".join((f"[{name}]" if (x, y) == (game["x"], game["y"]) else f" {name} ").ljust(10)
                        for x, name in enumerate(row)))


def show_quest(game):
    """Finished steps and the next one. Later steps stay a surprise."""
    for step in QUEST:
        print(f"[{'x' if rules.step_done(game, step) else ' '}] {step['text']}")
        if step == rules.next_step(game):
            break
    print(f"Dangers dealt with: {sum(foe in game['done'] for foe in FOES)} of {len(FOES)}")


def show_clues(game):
    print("What people say about the night Eryndor was locked in:")
    for name in rules.MOTIVES:
        print("  " + (rules.alibi(game, name) if name in game["heard"] else f"{name}: not asked yet"))


def show_status(game):
    bag = ", ".join(game["bag"]) or "empty"
    foe = rules.foe_here(game)
    enemy = f" | {foe}: {game['foes'][foe]} health" if foe else ""
    print(f"\n{YELLOW}[{rules.place(game)} | health {game['health']}/{game['max_health']} | "
          f"gold {game['gold']} | bag: {bag}{enemy}]{NORMAL}")
