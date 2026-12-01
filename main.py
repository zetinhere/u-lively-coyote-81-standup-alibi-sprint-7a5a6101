#!/usr/bin/env python3
"""Standup Alibi Sprint — pick the funniest one-line excuse for missing
the morning standup and write it to /output/entry.txt.

How it works: a fixed list of original one-liners is scored against the
judge's published brief, most important first:

  1. it really is an excuse for missing the morning standup (weight 3)
  2. the twist is unexpected, yet sounds like something a person would
     really say (weight 3)
  3. it lands in one breath, payoff inside the sentence (weight 2)
  4. it is specific and concrete, with a vivid detail (weight 1)
  5. the wording is fresh and reads well out loud (weight 1)

Each criterion is scored 0-5, so the best possible total is 50.
Deterministic: fixed candidates, fixed scores, ties broken by list
order. No network, no randomness, no input, no environment secrets.
The output file holds exactly one line, 1-180 characters, no trailing
newline, as the gate requires.
"""

import json
import os
import sys

# (text, excuse, twist, breath, concrete, fresh)
# Scores are my own judgement of each line against the judge's brief.
CANDIDATES = [
    (
        "My cat unplugged my alarm to charge her heated blanket, "
        "and honestly, she's management now.",
        5, 4, 4, 4, 3,
    ),
    (
        "I missed standup because my Roomba escaped into the hallway "
        "and I spent the morning negotiating its return with the "
        "neighbour's dog.",
        5, 4, 4, 5, 4,
    ),
    (
        "My smart lock updated overnight and now only opens if I sing "
        "the password, so I spent the morning serenading my own front "
        "door.",
        5, 5, 5, 4, 5,
    ),
    (
        "I was ready for standup when my shower curtain collapsed, "
        "wrapped me up like a burrito, and I had to chew my way out.",
        5, 4, 5, 5, 4,
    ),
    (
        "My toothbrush paired itself with the neighbour's speaker at "
        "3am and started playing my breakup playlist at full volume.",
        4, 4, 3, 4, 4,
    ),
    (
        "My alarm and I had a fight about what 'morning' means, and "
        "it won by simply not ringing.",
        5, 3, 4, 2, 3,
    ),
    (
        "My calendar sent the standup invite, but my bed sent a "
        "counter-invite with better snacks, and I had to respect the "
        "process.",
        5, 3, 4, 3, 3,
    ),
    (
        "My Wi-Fi password changed itself overnight and now only my "
        "neighbour's parrot knows it.",
        4, 3, 4, 3, 3,
    ),
    (
        "I got stuck in the elevator with a delivery driver who "
        "pitched me his startup, and I couldn't leave mid-pitch.",
        5, 3, 4, 4, 3,
    ),
    (
        "My phone's face unlock stopped recognising me before coffee, "
        "so technically I wasn't myself until 10am.",
        4, 3, 4, 3, 4,
    ),
    (
        "My smart speaker heard me mumble 'snooze' in my sleep and "
        "took it as a legally binding contract.",
        5, 5, 4, 4, 4,
    ),
    (
        "I was locked in a staring contest with my cat at 8:55, and "
        "she doesn't blink, so I lost and missed standup.",
        5, 4, 4, 4, 3,
    ),
]

WEIGHTS = (3, 3, 2, 1, 1)


def score(candidate):
    text, excuse, twist, breath, concrete, fresh = candidate
    parts = (excuse, twist, breath, concrete, fresh)
    return sum(w * p for w, p in zip(WEIGHTS, parts))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT", "/output")
    ranked = sorted(
        ((score(c), i, c[0]) for i, c in enumerate(CANDIDATES)),
        key=lambda t: (-t[0], t[1]),
    )
    report = [
        {"rank": r + 1, "score": s, "chars": len(text), "text": text}
        for r, (s, _, text) in enumerate(ranked)
    ]
    winner = ranked[0][2]
    assert 1 <= len(winner) <= 180, "winner outside the 1-180 gate"
    assert winner.strip() == winner and "\n" not in winner
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(winner)
    print(json.dumps({"winner": winner, "score": ranked[0][0],
                      "chars": len(winner), "ranking": report},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
