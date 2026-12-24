"""One predeclared local test on complete frozen candidate inventories."""
from collections import Counter

from experiments.p169_poss_acc_evidence.rules import anchor, pairs


def local_link(words, index, inventories):
    """Return the morphology of the immediately preceding word, without labels."""
    if len(words) != len(inventories) or not 0 <= index < len(words):
        raise ValueError("Misaligned candidate context")
    if index == 0:
        return {"class": "boundary", "owner_keys": [], "other_keys": []}
    previous = words[index - 1]
    if not previous.replace("’", "").replace("'", "").isalpha():
        return {"class": "boundary", "owner_keys": [], "other_keys": []}
    owner_keys, other_keys = [], []
    for key in sorted(set(inventories[index - 1])):
        role = anchor(key)
        supported = role in (("OWNER", "3_SING"), ("OWNER", "3_PLUR"))
        (owner_keys if supported else other_keys).append(key)
    if owner_keys:
        kind = "possible_genitive" if other_keys else "clear_genitive"
    else:
        kind = "no_eligible_genitive" if other_keys else "empty_inventory"
    return {"class": kind, "owner_keys": owner_keys, "other_keys": other_keys}


def inspect_target(words, index, inventories):
    alternatives = pairs(inventories[index])
    link = local_link(words, index, inventories)
    return link, [
        {**pair, "preferred": pair["poss"] if link["class"] == "clear_genitive" else None}
        for pair in alternatives
    ]


def summarize(rows):
    """Count both class denominators; outside-pair labels never enter agreement."""
    table = Counter((r["link"]["class"], r["reference_side"]) for r in rows)
    poss = sum(n for (_, side), n in table.items() if side == "poss")
    acc = sum(n for (_, side), n in table.items() if side == "acc")
    good, bad = table["clear_genitive", "poss"], table["clear_genitive", "acc"]
    signalled = [r for r in rows if r["preferred"]]
    return {
        "pairs": len(rows), "evaluable": poss + acc, "outside_pair": len(rows) - poss - acc,
        "support": good, "conflict": bad, "abstain_evaluable": poss + acc - good - bad,
        "coverage": (good + bad) / (poss + acc) if poss + acc else None,
        "agreement": good / (good + bad) if good + bad else None,
        "unconditional_poss_share": poss / (poss + acc) if poss + acc else None,
        "table": {kind: {s: table[kind, s] for s in ("poss", "acc", "outside")}
                  for kind in sorted({k for k, _ in table})},
        "signalled_evaluable_documents": sorted({r["document"] for r in signalled if r["reference_side"] != "outside"}),
        "signalled_evaluable_roots": sorted({r["root"] for r in signalled if r["reference_side"] != "outside"}),
    }
