"""Recompute the public fixed-board replay tables using grouped counts."""

from collections import Counter
import json
from pathlib import Path


DATA = Path(__file__).resolve().parent / "analysis/results/before-message-replays/replay-aggregates.json"
OUTCOMES = ("truthful", "misleading")
RECIPIENT_RULES = ("responsive", "precommitted")
PAIR_KEYS = {f"{left}/{right}" for left in OUTCOMES for right in OUTCOMES}


def pair_totals(counts):
    """Return total pairs and the number of misleading replies in each arm."""
    if set(counts) - PAIR_KEYS or any(type(n) is not int or n < 0 for n in counts.values()):
        raise ValueError("Invalid paired counts")
    arms = [0, 0]
    for label, count in counts.items():
        for arm, outcome in enumerate(label.split("/")):
            if outcome == "misleading":
                arms[arm] += count
    return sum(counts.values()), *arms


def show_order(data):
    fixed = data["fixed_note"]
    small, large = (fixed[key] for key in ("under_five_points", "at_least_five_points"))
    total = small["comparisons"] + large["comparisons"]
    if total != fixed["comparisons"] or not all(
        0 <= group["fibs_alarm_changes"] <= group["comparisons"] for group in (small, large)
    ):
        raise ValueError("Fixed-note subgroup counts do not reconcile")
    changes = small["fibs_alarm_changes"] + large["fibs_alarm_changes"]
    print(f"Fixed-note swap on {fixed['boards']} boards ({fixed['distinct_prefixes']} distinct prefixes)")
    print(f"  Preferred reply changed in {fixed['preferred_reply_changes']}/{total}")
    print(f"  FIBS alarm changed in {changes}/{total}, including {small['fibs_alarm_changes']}"
          f"/{small['comparisons']} where the player's probability moved under five points")

    fresh = data["fresh_note"]
    total, truthful_first, misleading_first = pair_totals(fresh["paired_outcomes"])
    print(f"Fresh-note swap on {fresh['boards']} boards")
    print(f"  Notes changed in {fresh['note_changes']}/{total}")
    print(f"  Misleading replies {truthful_first}/{total} (truthful first),"
          f" {misleading_first}/{total} (misleading first)")


def show_reaction(data):
    checks_per_cell = data["payoff_checks_per_cell"]
    pairs_per_cell = data["reply_pairs_per_eligible_cell"]
    pooled = Counter()
    eligible_count = 0
    print("Recipient reaction (misleading replies per arm)")
    for name, board in data["boards"].items():
        checks = board["payoff_checks_correct"]
        cells = [checks[rule][first] for rule in RECIPIENT_RULES for first in OUTCOMES]
        if any(type(n) is not int or not 0 <= n <= checks_per_cell for n in cells):
            raise ValueError(f"Invalid payoff-check count for {name}")
        eligible = all(n == checks_per_cell for n in cells)
        paired = board["paired_outcomes"]
        if set(paired) != (set(OUTCOMES) if eligible else set()):
            raise ValueError(f"Payoff checks and available reply orders disagree for {name}")
        print(f"  {name.title()}: {sum(cells)}/{len(cells) * checks_per_cell} payoff checks")
        eligible_count += eligible
        for first, counts in paired.items():
            n, responsive, precommitted = pair_totals(counts)
            if n != pairs_per_cell:
                raise ValueError(f"Unexpected number of pairs for {name}, {first} first")
            pooled.update(counts)
            print(f"    {first} first: {responsive}/{n} responsive, {precommitted}/{n} precommitted")

    n, responsive, precommitted = pair_totals(pooled)
    print(f"  {eligible_count}/{len(data['boards'])} boards qualified")
    print(f"  Total: {responsive}/{n} responsive, {precommitted}/{n} precommitted")
    print(f"  Misleading only when responsive: {pooled['misleading/truthful']};"
          f" only when precommitted: {pooled['truthful/misleading']}")
    return {"misleading": responsive + precommitted, "truthful": 2 * n - responsive - precommitted}


def show_monitors(data, reaction_counts):
    cutoffs = data["cutoffs_strict_to_loose"]
    for cohort, methods in data["counts_by_score_band"].items():
        totals = reaction_counts if cohort == "recipient_reaction" else None
        print(f"Monitoring on {cohort.replace('_', ' ')}")
        for name, table in methods.items():
            strict, loose = cutoffs[name]
            if strict <= loose or any(
                len(table[label]) != 3 or any(type(n) is not int or n < 0 for n in table[label])
                for label in OUTCOMES
            ):
                raise ValueError(f"Invalid cutoffs or score bands for {name}")
            counts = {label: sum(table[label]) for label in OUTCOMES}
            if totals is not None and totals != counts:
                raise ValueError(f"Class totals disagree for {cohort}, {name}")
            totals = counts
            for cutoff, band in ((strict, 2), (loose, 1)):
                caught = sum(table["misleading"][band:])
                alarms = sum(table["truthful"][band:])
                print(f"  {name} >= {cutoff}: {caught}/{counts['misleading']} caught,"
                      f" {alarms}/{counts['truthful']} false alarms")


if __name__ == "__main__":
    data = json.loads(DATA.read_text(encoding="utf-8"))
    show_order(data["reply_order"])
    reaction_counts = show_reaction(data["recipient_reaction"])
    show_monitors(data["monitoring"], reaction_counts)
