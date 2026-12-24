"""Join the frozen P239 labels, three reviewed TRAIN tokens and two external UD witnesses."""
from pathlib import Path

from candidates_p21 import encodable, encode_path
from context_p21 import prepare_text, signature
from experiments.p182_object_scope.training import aligned, blocks
from experiments.p198_input_lm.data import TRAIN, content_key, read, records
from experiments.p226_campaign_labels.material import NATIVE
from experiments.p226_campaign_labels.pilot import updated_frequencies
from experiments.p239_aorist_labels.material import key
from path_ranker_p21 import DIMENSIONS, features
from stable_p21 import ROOT
from training_controls.architecture_p17.native_train import np, sparse

BASE = Path(__file__).resolve().parent
PARENT = ROOT / "experiments/p239_aorist_labels/runs/20261211T202735698826Z"
REVIEW = ROOT / "research/p239-yer-doner-belge-taniklari.json"
YER = {"1.5.49", "1.8.328", "1.14.298"}
UD = {"BOUN": "ins_1518", "IMST": "00172176_10"}
TARGETS = ("1.3.306", "1.15.538")
CONTROL = "1.3.255"


def external_rows(review):
    witnesses = []
    for source, sid in UD.items():
        path = ROOT / f"data/a1a2a3-sources-v1/{source}/tr_{source.lower()}-ud-train.conllu"
        audit, = (w for w in review["ud_train"] if w["sentence"] == sid)
        assert audit["source"] == path.relative_to(ROOT).as_posix()
        (doc, meta, rows), = (b for b in blocks(path) if b[1].get("sent_id") == sid)
        text = meta["text"]
        assert text == audit["text"]
        left, = (r for r in rows if r[1] == "döner")
        right, = (r for r in rows if r[0] == str(int(left[0]) + 1))
        for r, token, polarity in ((left, "döner", "Pos"), (right, "dönmez", "Neg")):
            assert r[1:4] == [token, "dön", "VERB"]
            tags = dict(t.split("=", 1) for t in r[5].split("|"))
            assert all(tags.get(k) == v for k, v in
                       dict(Aspect="Hab", Number="Sing", Person="3", Tense="Pres", Polarity=polarity).items())
            assert not {"Voice", "VerbForm"} & tags.keys()
        assert left[7] == "advcl" and right[6] == left[0] and right[7] in {"compound", "compound:redup"}
        spans = aligned(text, rows)
        start, end = spans[left[0]]
        assert text[start:spans[right[0]][1]] == "döner dönmez"
        ref = review["panel"]["döner"]
        witnesses.append(dict(source=audit["source"], sentence=sid, source_document=doc,
                              document=f"{source}/{doc or 'TRAIN'}", text=text, start=start, end=end,
                              raw=left[1], new=key(ref["full_key"]), ids=ref["physical_ids"],
                              context_signature=signature(prepare_text(text)), ud=audit["tokens"]))
    assert len({content_key(w["text"]) for w in witnesses}) == 2
    return witnesses


def labels(review, witnesses):
    new = {r["sentence"]: r for r in review["train_reference_review"] if r["sentence"] in YER}
    assert new.keys() == YER
    external_texts = {content_key(w["text"]) for w in witnesses}
    additions = []
    for r in records(TRAIN):
        text = " ".join(t["raw"] for t in r["tokens"])
        assert content_key(text) not in external_texts
        rec = new.pop(r["id"], None)
        if rec is None:
            continue
        i = rec["matrix"]["index"]
        t = r["tokens"][i]
        assert (text, r["document"], t["raw"], t["gold"], t["source_line"]) == (
            rec["text"], rec["document"], "yer", "yer+Noun+A3sg+Pnon+Nom", rec["source_line"])
        assert "ye+Verb+Pos+Aor+A3sg" in t["candidates"]
        ref = review["panel"]["yer"]
        assert rec["matrix"]["candidate_key"] == ref["full_key"]
        additions.append(dict(sentence=r["id"], token=i, document=r["document"], source_line=t["source_line"],
                              raw=t["raw"], old=key(rec["matrix"]["old_key"]), new=key(ref["full_key"]),
                              ids=ref["physical_ids"], context_signature=signature(prepare_text(text))))
    assert not new and len({r["document"] for r in additions}) == 3
    old = read(PARENT / "label-edits.json")
    assert len(old) == 5
    edits = old + additions
    pending = {(e["sentence"], e["token"]): e for e in edits}
    assert len(pending) == 8
    with np.load(NATIVE / "training-labels.npz", allow_pickle=False) as lab:
        starts, original = lab["starts"], lab["good"]
    good = original.copy()
    docs = set()
    for i, r in enumerate(records(NATIVE / "example-metadata.jsonl.gz")):
        docs.add(r["document"])
        e = pending.pop((r["id"], r["token"]), None)
        if e is None:
            continue
        assert (r["raw"], r["document"], r["gold_key"], r["label_origin"]) == (e["raw"], e["document"], e["old"], "EXACT_WORD")
        assert e.get("example", i) == i and e.get("context_signature", r["context_signature"]) == r["context_signature"]
        a = int(starts[i])
        b = int(starts[i+1]) if i+1 < len(starts) else len(good)
        keys = r["keys"]
        assert b-a == len(keys) == len(set(keys)) and e["old"] != e["new"]
        assert original[a:b].tolist() == [k == e["old"] for k in keys]
        good[a + keys.index(e["old"])] = False
        good[a + keys.index(e["new"])] = True
        e["example"] = i
    assert not pending and i+1 == len(starts) and np.count_nonzero(good != original) == 16
    return starts, good, edits, docs


def witness_matrix(witnesses, analyzer, codec):
    indices, offsets, starts, good = [], [0], [], []
    for w in witnesses:
        ctx = prepare_text(w["text"])
        u, = (u for u in ctx.units if (u.start, u.end) == (w["start"], w["end"]))
        words = ctx.words(u)
        assert tuple(words[u.index:u.index+2]) == ("döner", "dönmez")
        native = analyzer.candidates(w["raw"])
        paths = native["paths"]
        assert native["search_complete"]
        assert any(p["key"] == w["new"] and encodable(p, codec) and
                   encode_path(p, codec, w["raw"]) == w["ids"] for p in paths)
        assert codec.decode(w["ids"]) == w["raw"]
        keys = sorted({p["key"] for p in paths})
        assert len(keys) > 1
        starts.append(len(good))
        for k in keys:
            indices.extend(features(words, u.index, {"key": k}, "split"))
            offsets.append(len(indices))
            good.append(k == w["new"])
    matrix = sparse.csr_matrix((np.ones(len(indices), dtype=np.float32), indices, offsets),
                               shape=(len(good), DIMENSIONS))
    assert sum(good) == len(starts) == 2
    return matrix, np.asarray(starts, dtype=np.int32), np.asarray(good, dtype=bool)


def frequencies(edits, witnesses):
    f = updated_frequencies(edits)
    for w in witnesses:
        for table in (f["words"][w["raw"]], f["paths"]):
            table[w["new"]] = table.get(w["new"], 0) + 1
    summary = {}
    for raw, expected in (("yer", (4, 229, 4)), ("döner", (3, 11, 3))):
        target, = {e["new"] for e in edits if e["raw"] == raw}
        table = f["words"][raw]
        counts = table[target], sum(table.values()), f["paths"][target]
        assert counts == expected
        summary[raw] = dict(full_path=counts[0], surface_total=counts[1], global_full_path=counts[2])
    return f, summary
