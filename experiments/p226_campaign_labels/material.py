"""Trace three label changes to exact existing rows and physical candidate keys."""
import gzip
import json
from pathlib import Path

from context_p21 import prepare_text, signature
from experiments.p182_object_scope.training import blocks
from experiments.p198_input_lm.data import TRAIN, read
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
NATIVE = ROOT / "results_architecture_p21/native-trained"
OLD = ROOT / "results_architecture_p17"
BOUN = ROOT / "data/a1a2a3-sources-v1/BOUN/tr_boun-ud-train.conllu"
P225 = ROOT / "experiments/p225_blind_paths"
ARCHIVE = P225 / "runs/20261210T090827704281Z"


def key(root, pos, events):
    return json.dumps([root, pos, events, "NOUN"], ensure_ascii=False, separators=(",", ":"))


def corrections():
    items = read(BASE / "corrections.json")
    assert len(items) == 3 and len({(x["sentence"], x["token"]) for x in items}) == 3
    for row in items:
        tail = [[row["case"], "-"]] if row["case"] else []
        row["old"] = key("çek", "VERB", [["VOICE_PASS", "VERB"], ["VN_IS", "NOUN"]] + tail)
        row["new"] = key("çekiliş", "NOUN", tail)
    return items


def verify_package():
    for name, expected in read(BASE / "preparation.json")["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P226 girdi özeti farklı: " + name)
    return digest(BASE / "preparation.json")


def label_copy():
    from training_controls.architecture_p17.native_train import np
    targets = {(x["sentence"], x["token"]):x for x in corrections()}
    with np.load(NATIVE / "training-labels.npz", allow_pickle=False) as lab:
        starts, original = lab["starts"], lab["good"]
    good = original.copy()
    edits, docs = [], set()
    with gzip.open(NATIVE / "example-metadata.jsonl.gz", "rt", encoding="utf8") as stream:
        for i, row in enumerate(map(json.loads, stream)):
            docs.add(row["document"])
            edit = targets.pop((row["id"], row["token"]), None)
            if edit is None:
                continue
            keys = row["keys"]
            start = int(starts[i])
            stop = int(starts[i+1]) if i+1 < len(starts) else len(good)
            assert (row["document"], row["raw"], row["label_origin"], row["gold_key"]) == (
                "3.42", edit["raw"], "EXACT_WORD", edit["old"])
            assert stop-start == len(keys) == len(set(keys))
            assert original[start:stop].tolist() == [k == edit["old"] for k in keys]
            good[start + keys.index(edit["old"])] = False
            good[start + keys.index(edit["new"])] = True
            edits.append(dict(edit, example=i, original_candidates=keys,
                              context_signature=row["context_signature"]))
    assert i+1 == len(starts) and not targets and np.count_nonzero(good != original) == 6
    return starts, good, edits, docs


def cases(edits):
    by_id = {x["sentence"]:x for x in edits}
    cases = []
    with gzip.open(TRAIN, "rt", encoding="utf8") as stream:
        for row in map(json.loads, stream):
            sid = row["id"]
            if sid not in by_id and sid != "3.3.8":
                continue
            text = " ".join(t["raw"] for t in row["tokens"])
            if sid in by_id:
                e = by_id[sid]
                t = row["tokens"][e["token"]]
                assert row["document"] == "3.42" and (t["raw"],t["source_line"]) == (e["raw"],e["source_line"])
                assert signature(prepare_text(text)) == e["context_signature"]
                cases.append(dict(role="train", sid=sid, text=text, raw=e["raw"], gold=e["new"], ids=e["ids"]))
            else:
                t = row["tokens"][10]
                assert t["source_line"] == 217294 and t["gold"] == "tırman+Verb+Pos^DB+Noun+Inf3+A3sg+P3sg+Dat"
                gold = key("tırman","VERB",[["VN_IS","NOUN"],["POSS_3_SING","-"],["CASE_DAT","-"]])
                cases.append(dict(role="climb", sid=sid, text=text, raw=t["raw"], gold=gold,
                                  ids=[63231,223156,224054,223491]))
    for _,meta,rows in blocks(BOUN):
        if meta["sent_id"] == "bio_1348":
            t, = (r for r in rows if r[1] == "çekilişi")
            assert t[2:4] == ["çek","VERB"] and {"Voice=Pass","VerbForm=Vnoun","Person[psor]=3"} <= set(t[5].split("|"))
            gold = key("çek","VERB",[["VOICE_PASS","VERB"],["VN_IS","NOUN"],["POSS_3_SING","-"]])
            cases.append(dict(role="withdrawal", sid=meta["sent_id"], text=meta["text"], raw=t[1],
                              gold=gold, ids=[141065,222991,223157,224055]))
    sid = "tr-guide:00000709:S033"
    doc, = (d for d in read(P225 / "panel.json") if d["sentence"] == sid)
    with (ARCHIVE / "pairs.jsonl").open(encoding="utf8") as f:
        row, = (r for r in map(json.loads,f) if r["sentence"] == sid and r["raw"] == "çekilişe")
    assert row["full_pair"] == ["wrong","wrong"] and row["full_ids"] == [140315,223482]
    cases.append(dict(role="target", sid=sid, text=doc["text"], raw=row["raw"],
                      gold=key("çekiliş","NOUN",[["CASE_DAT","-"]]), ids=row["full_ids"], archived=row["P185"]))
    assert len(cases) == len({c["sid"] for c in cases}) == 6
    assert all(sum(1 for u in prepare_text(c["text"]).units
                   if c["text"][u.start:u.end] == c["raw"]) == 1 for c in cases)
    return cases
