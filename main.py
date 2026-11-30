#!/usr/bin/env python3
"""Defend Your Weirdest Food Combo in One Line.

A deterministic program for make.fun's "Defend Your Weirdest Food Combo
in One Line" bounty. It picks the strongest one-line defense from a small
hand-written shortlist and writes it to /output/entry.txt.

The gate requires UTF-8 text of 1 to 199 characters, not only whitespace.
The judge rewards a line that names a weird pairing, gives a concrete
reason it works (texture, temperature, contrast, memory), is funny and
original, and fits in one tight sentence. The shortlist is scored on
exactly those qualities, deterministically, so every run writes the
same line.
"""

import os

# Hand-written candidate defenses. Each is one sentence, names two foods,
# and argues with a concrete sensory reason instead of just naming a pair.
CANDIDATES = [
    "Hot buttered popcorn drowned in vanilla ice cream is the movie snack "
    "finally admitting it wanted to be dessert: salty crunch, cold melt, "
    "warm and cold in every single bite.",
    "Peanut butter on a dill pickle works because the brine cuts the sticky "
    "fat and the crunch saves the cream, the sandwich you mocked is the "
    "one you finish first.",
    "Cold watermelon cubes in soy sauce taste like the ocean decided to be "
    "dessert: salty, cold, and so refreshing you finish the bowl before "
    "admitting it worked.",
    "Jam on a fried egg sounds wrong until the sweet yolk runs over the "
    "salty white and your childhood breakfast beats every fifteen-dollar "
    "brunch on the menu.",
    "Cottage cheese whipped with hot honey and chili flakes on toast eats "
    "like cheesecake's rebellious cousin: cold, creamy, sweet heat in "
    "every bite.",
]

# Words that signal a real argument (a reason the pairing works).
REASON_WORDS = (
    "because", "until", "cuts", "saves", "turns", "runs over",
    "admitting", "finally", "decided", "beats",
)

# Words that signal a concrete sensory contrast.
SENSORY_WORDS = (
    "salty", "sweet", "cold", "warm", "hot", "crunch", "melt",
    "creamy", "brine", "yolk", "refreshing",
)

# Overused pairings from the bounty brief and the obvious classics:
# never enter with one of these, the judge has read them all before.
BANNED_PHRASES = (
    "pickles in a milkshake",
    "ketchup on scrambled eggs",
    "cereal with orange juice",
    "pineapple on pizza",
    "fries in ice cream",
    "fries dipped in ice cream",
)

# Food words the line must name: a defense has to name its pairing.
FOOD_WORDS = (
    "popcorn", "ice cream", "pickle", "peanut butter", "watermelon",
    "soy sauce", "egg", "jam", "cottage cheese", "honey", "toast",
    "chili", "yolk",
)


def names_pairing(line):
    """True when the line names at least two distinct foods."""
    lowered = line.lower()
    found = {w for w in FOOD_WORDS if w in lowered}
    return len(found) >= 2


def is_valid(line):
    """Gate check: 1-199 chars, one line, one sentence, no banned pair."""
    if not line or line != line.strip():
        return False
    if not 1 <= len(line) <= 199:
        return False
    if "\n" in line or "\r" in line:
        return False
    # One tight sentence: exactly one sentence-ending mark, at the end.
    if line.count(".") != 1 or not line.endswith("."):
        return False
    if any(p in line.lower() for p in BANNED_PHRASES):
        return False
    if not names_pairing(line):
        return False
    return True


def score(line):
    """Deterministic quality score, mirroring the judge's brief.

    Length near the sweet spot, a concrete reason, a sensory contrast,
    and a named pairing all earn points; anything invalid is rejected.
    """
    if not is_valid(line):
        return -1000
    points = 0
    # Sweet spot: 150-185 chars leaves room for wit without padding.
    points += 10 - abs(len(line) - 168) // 6
    lowered = line.lower()
    points += 4 * sum(1 for w in REASON_WORDS if w in lowered)
    points += 3 * sum(1 for w in SENSORY_WORDS if w in lowered)
    # Contrast is the heart of the defense: hot vs cold, salty vs sweet.
    if ("warm" in lowered and "cold" in lowered) or (
        "salty" in lowered and "sweet" in lowered
    ):
        points += 6
    if ":" in line:  # setup, then punchline after the colon
        points += 2
    return points


def choose():
    """Pick the highest-scoring candidate; ties go to the earliest."""
    best = None
    best_score = None
    for line in CANDIDATES:
        s = score(line)
        if best_score is None or s > best_score:
            best, best_score = line, s
    if best is None or best_score < 0:
        raise RuntimeError("no valid candidate line")
    return best


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    line = choose()
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    print(f"wrote {len(line)} chars to {path}")


if __name__ == "__main__":
    main()
