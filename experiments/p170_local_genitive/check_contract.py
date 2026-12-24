"""Small synthetic checks for witnesses, abstention and paired denominators."""
import json

from experiments.p169_poss_acc_evidence.rules import pairs
from experiments.p170_local_genitive.evidence import inspect_target, summarize
from experiments.p170_local_genitive.pilot import measure


def check():
    def key(root, pos, *events):
        return json.dumps([root, pos, [[e, "-"] for e in events], pos], ensure_ascii=False)
    gen = key("kişi", "NOUN", "NUMBER_PL", "CASE_GEN")
    poss = key("isim", "NOUN", "NUMBER_PL", "POSS_3_SING")
    acc = key("isim", "NOUN", "NUMBER_PL", "CASE_ACC")
    extra = key("isim", "NOUN", "POSS_3_PLUR")
    wrong_person = key("sen", "PRON", "CASE_GEN")
    words = ["Haberde", ",", "kişilerin", "isimleri", "geçti"]
    inventories = [[], [], [gen], [extra, poss, acc], []]
    link, (pair,) = inspect_target(words, 3, inventories)
    assert link["class"] == "clear_genitive" and pair["preferred"] == poss
    for neighbors, expected in (([gen, wrong_person], "possible_genitive"),
                               ([wrong_person], "no_eligible_genitive"),
                               ([], "empty_inventory")):
        link, (pair,) = inspect_target(words, 3, [[], [], neighbors, [poss, acc], []])
        assert link["class"] == expected and pair["preferred"] is None
    assert inspect_target(["kişilerin", ",", "isimleri"], 2, [[gen], [], [acc, poss]])[0]["class"] == "boundary"
    assert inspect_target(["isimleri"], 0, [[acc, poss]])[1][0]["preferred"] is None
    assert inspect_target(words, 3, [[], [], [gen, gen], [acc, poss, extra], []])[1][0]["preferred"] == poss
    distinct_poss = key("isim", "NOUN", "POSS_3_SING")
    assert inspect_target(words, 3, [[], [], [gen], [distinct_poss, acc], []])[1] == []

    cached, parent = [], []
    for unit, gold in enumerate((poss, acc, extra)):
        row = {"id": "fixture", "unit": unit, "document": "doc", "index": 3, "words": words,
               "keys": inventories[3], "context_keys": inventories, "gold_key": gold, "source_gold": gold}
        cached.append(row)
        parent.append({**row, "context_signature": "test", "evidence": {"pairs": pairs(row["keys"]),
                                                                       "reason": "old_abstention"}})
    rows, n = measure(cached, parent, {"doc"})
    stats = summarize(rows)
    assert n == 3 and stats["evaluable"] == 2 and stats["outside_pair"] == 1
    assert stats["support"] == stats["conflict"] == 1 and stats["agreement"] == .5
    assert all(row["preferred"] == poss and row["target_has_other_paths"] for row in rows)
    assert summarize([])["agreement"] is None
    try:
        measure(cached[:-1], parent, {"doc"})
    except ValueError:
        pass
    else:
        raise AssertionError("Missing paired target must stop the audit")
