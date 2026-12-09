#!/usr/bin/env python3
"""Friday 5 PM Hotfix — a program that writes one sharp commit line.

The bounty asks for a single line: the git commit message for a Friday
5 PM production hotfix. The line must work as a real commit subject: it
names what broke and that it is fixed, in as few hard words as possible,
with any wit drawn from the hour itself rather than a bolted-on pun.

This program keeps a small shelf of original lines, scores each one
against the judge's published brief, and writes the best-scoring line
to /output/entry.txt.

Scoring mirrors the brief, most important first:
  1. on-subject: a Friday 5 PM production hotfix line (all candidates are);
  2. sharpness: fewest hard words while still naming the breakage and
     the fix (short lines score, sprawl is penalised);
  3. plausibility: reads like a real commit subject (conventional
     "fix:" / "fix(scope):" prefix, no headline tricks, no exclamation);
  4. wit from the situation: the hour, the panic, the broken deploy
     (Friday, 5 PM, weekend, the minute the deploy went out);
  5. restraint: no filler, no ticket noise, no explaining.
"""

import os

CANDIDATES = [
    # Specific breakage, canonical fix verb, the hour doing the work:
    # a deploy that double-charged checkout, undone before the weekend.
    "fix(payments): Friday's 5 PM deploy double-charged checkout; reverted",
    # The classic shape: revert the deploy, checkout back, weekend saved.
    "fix: revert Friday's 5 PM deploy; checkout back before the weekend",
    # A login outage at the worst hour, rolled back in one breath.
    "fix(login): Friday's 5 PM deploy locked everyone out; rolled back",
    # Prod down at 5 PM, reverted two minutes later: the hour is the joke.
    "fix: Friday's 5 PM deploy took prod down; reverted at 5:02",
    # Tightest of the shelf: what broke, what stopped it, when.
    "fix(checkout): stop double charges from Friday's 5 PM deploy",
    # The deploy went out at 4:59; the log, the green build, the weekend.
    "fix: revert the 4:59 deploy; prod is green, weekend intact",
]

BREAKAGE_WORDS = (
    "double-charged", "double charges", "locked everyone out",
    "took prod down", "broke",
)

FIX_WORDS = ("revert", "reverted", "rolled back", "stop")

HOUR_WORDS = ("friday", "5 pm", "4:59", "5:02", "weekend")


def score(line: str) -> float:
    """Score one candidate against the judge's brief."""
    low = line.lower()
    points = 0.0

    # 2. Sharpness: the breakage and the fix, named in few words.
    named = sum(1 for word in BREAKAGE_WORDS if word in low)
    points += 3.0 * min(named, 1)
    fixed = sum(1 for word in FIX_WORDS if word in low)
    points += 3.0 * min(fixed, 1)
    if "double-charg" in low:
        # money going out twice is the most concrete, checkable harm a
        # hotfix can name: a tired engineer sees the damage at once
        points += 1.0
    words = len(line.split())
    if words <= 10:
        points += 2.0
    elif words <= 12:
        points += 1.0
    if len(line) > 80:
        points -= (len(line) - 80) / 10.0

    # 3. Plausibility: a real commit subject line.
    if low.startswith("fix(") or low.startswith("fix:"):
        points += 2.0
    if "!" in line:
        points -= 3.0  # exclamation marks doing the work of precision
    if line.endswith("."):
        points -= 1.0  # commit subjects do not end in a full stop

    # 4. Wit from the situation itself: the hour, the panic, the deploy.
    hour = sum(1 for word in HOUR_WORDS if word in low)
    points += 1.5 * min(hour, 2)

    # 5. Restraint: a pivot (";") carries the second beat, no explaining.
    if ";" in line:
        points += 1.0
    if "because" in low or "so that" in low:
        points -= 2.0

    return points


def pick() -> str:
    """Return the best-scoring candidate line."""
    ranked = sorted(CANDIDATES, key=score, reverse=True)
    return ranked[0]


def main() -> None:
    line = pick()
    assert 1 <= len(line) <= 100, f"line is {len(line)} chars"
    assert line.strip() == line and line, "line must not be blank"
    assert "\n" not in line, "line must be a single line"
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(line)
    print(line)


if __name__ == "__main__":
    main()
