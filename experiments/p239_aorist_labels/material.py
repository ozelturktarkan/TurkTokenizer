"""Bind the five changes and the unedited control to source offsets and native training rows."""
from collections import Counter
import json
from pathlib import Path

from context_p21 import prepare_text, signature
from experiments.p198_input_lm.data import TRAIN, read, records
from experiments.p226_campaign_labels.material import NATIVE
from stable_p21 import ROOT, digest
from training_controls.architecture_p17.native_train import np

BASE = Path(__file__).resolve().parent
AUDIT = ROOT / "research/p238-bes-isim-secimi-cikar-karsilastirmasi.json"


def key(parts):
    return json.dumps(parts, ensure_ascii=False, separators=(",", ":"))


def panel():
    specs = read(BASE / "panel.json")
    by_id = {s["sid"]: s for s in specs}
    assert len(by_id) == 6 and Counter(s["role"] for s in specs) == {"target": 2, "train": 3, "control": 1}
    audit = read(AUDIT)
    earlier = ROOT / audit["source"]
    assert digest(earlier) == audit["source_sha256"]
    scores = {r["sid"]: r for r in audit["positions"]}
    assert set(scores) == set(by_id)
    positions = [r for r in read(earlier)["positions"] if r["split"] == "TRAIN" and r["sid"] in by_id]
    cases = {}
    for row in records(TRAIN):
        sid = row["id"]
        if sid not in by_id:
            continue
        spec, scored = by_id[sid], scores[sid]
        tokens = row["tokens"]
        i = spec["token"]
        target, following = tokens[i:i+2]
        raw = target["raw"]
        text = " ".join(t["raw"] for t in tokens)
        assert sid not in cases and text == scored["original_text"] and row["document"] == scored["doc"]
        assert (raw, following["raw"], target["source_line"]) == (scored["target"], scored["following"], spec["line"])
        start = sum(len(t["raw"]) + 1 for t in tokens[:i])
        end = start + len(raw)
        pos, = (r for r in positions if r["sid"] == sid and r["p"] == start)
        assert pos["text"] == text and pos["q"] == end + 1 and pos["usage"] == "zaman"
        assert text[:end+1+len(following["raw"])].endswith(spec["phrase"])
        assert (target["gold"], following["gold"]) == (pos["left_gold"], pos["right_gold"])
        root = scored["context_reading"][0]
        verb = [root, "VERB", [["TAM_AOR", "-"], ["AGR_3_SING", "-"]], "VERB"]
        assert pos["expected_reachable"] and pos["expected"] == scored["context_reading"] == verb
        assert following["gold"] == root + "+Verb+Neg+Aor+A3sg"
        old = pos["reference"]
        assert pos["route"] == scored["p185_route"] == "MORPH"
        assert old == scored["source_reference"] == scored["p185_selected"] == pos["selected"]
        assert old == (verb if spec["role"] == "control" else scored["scores"]["noun"]["key"])
        verb_scores = scored["scores"]["verb"]
        ids, = verb_scores["ids"]
        assert verb_scores["key"] == verb and len(ids) == 3
        cases[sid] = dict(spec, doc=row["document"], raw=raw, text=text, start=start,
                          old=key(old), gold=key(verb), noun=key(scored["scores"]["noun"]["key"]),
                          ids=ids, p185_ids=pos["selected_ids"],
                          context_signature=signature(prepare_text(text)))
    assert cases.keys() == by_id.keys()
    return [cases[s["sid"]] for s in specs]


def label_copy(cases):
    pending = {(c["sid"], c["token"]): c for c in cases}
    with np.load(NATIVE / "training-labels.npz", allow_pickle=False) as labels:
        starts, original = labels["starts"], labels["good"]
    good = original.copy()
    docs, edits = set(), []
    for i, row in enumerate(records(NATIVE / "example-metadata.jsonl.gz")):
        docs.add(row["document"])
        c = pending.pop((row["id"], row["token"]), None)
        if c is None:
            continue
        assert (row["raw"], row["document"], row["gold_key"], row["context_signature"], row["label_origin"]) == (
            c["raw"], c["doc"], c["old"], c["context_signature"], "EXACT_WORD")
        keys = row["keys"]
        start = int(starts[i])
        stop = int(starts[i+1]) if i+1 < len(starts) else len(good)
        assert stop-start == len(keys) == len(set(keys)) and c["gold"] in keys
        assert original[start:stop].tolist() == [k == c["old"] for k in keys]
        if c["role"] != "control":
            assert json.loads(c["old"])[1:] == ["NOUN", [], "NOUN"] and c["old"] != c["gold"]
            good[start + keys.index(c["old"])] = False
            good[start + keys.index(c["gold"])] = True
            edits.append(dict(sentence=c["sid"], token=c["token"], source_line=c["line"], document=c["doc"],
                              raw=c["raw"], old=c["old"], new=c["gold"], ids=c["ids"], example=i))
    assert not pending and i+1 == len(starts) and len(edits) == 5
    assert np.count_nonzero(good != original) == 10
    return starts, good, edits, docs
