"""Reconcile the two DEV queues from archived decisions; only A1 IDs are looked up."""
from collections import Counter
from pathlib import Path
import json

from codec_p21 import Tokenizer
from typed_candidates_p21 import Analyzer
from experiments.p180_bulk_admission.run import P21, ROOT, read, records
from experiments.p182_object_scope.model import Observations, pair
from stable_p21 import digest, verify_lock

BASE = Path(__file__).resolve().parent
P180 = ROOT/"experiments/p180_bulk_admission/results"
P181 = ROOT/"experiments/p181_path_support/birlesik"
RUN = ROOT/"experiments/p182_object_scope/runs/20261130T170206402116Z"


def lines(path):
    with path.open(encoding="utf8") as f:
        yield from map(json.loads,f)


def token(r):
    return r["id"],r["token"]


def main():
    verify_lock()
    receipt = read(RUN/"receipt.json")
    assert digest(RUN/"degisimler.json")==receipt["outputs"]["degisimler.json"]
    manifest = read(P181/"son-makbuz.json")["files"]
    ledger = {}
    for name in ("P21-diger-kayitlar","P180-degisen-kararlar"):
        path = P180/(name+".jsonl")
        for r in lines(path):
            ledger[token(r)] = r
    changes = {token(r):r for r in lines(P181/"tum-degisimler.jsonl")}
    old = {token(r):r["P21"]["accepted"] for r in records(P21/"live-dev-decisions.jsonl.gz")}
    for k,r in ledger.items():
        assert old[k]==r["P21_accept"]
        old[k] = r["P180_accept"]
    for k,r in changes.items():
        assert old[k]==(r["P180"] not in ("bpe","split"))
        old[k] = r["P181"] not in ("bpe","split")
    steps = read(RUN/"degisimler.json")
    flips = {token(r):r for r in steps if pair(r["P181D"]["key"]) and
             pair(r["P181D"]["key"])==(r["P181D"]["key"],r["P182"]["key"])}
    assert len(flips)==94
    obs = Observations(Analyzer(),Tokenizer())
    a,b = [],[]
    bpe = 0
    for r in records(P21/"dev-aligned-source.jsonl.gz"):
        k = token(r)
        bpe += int(not old[k] and r["runtime_status"]!="SPLIT_SOURCE_TOKEN")
        if r["runtime_status"]!="EXACT_MORPH":
            continue
        source = r["gold_key"]
        pk = pair(r["decision"]["path"]["key"]) if r["decision"] else None
        if not pk:
            continue
        def item():
            assert r["text"][r["start"]:r["end"]]==r["raw"]
            return dict(id=k[0],token=k[1],unit=r["unit"],document=r["document"],word=r["raw"],
                        text=r["text"],start=r["start"],end=r["end"],reference=source,paths=pk,
                        ids=obs.ids(r["raw"],pk),P181D_accept=old[k])
        if k in flips:
            f = flips[k]
            assert pk==(f["P181D"]["key"],f["P182"]["key"]) and source==f["reference"]
            a.append(dict(item(),group="A",P181D=f["P181D"],P182=f["P182"]))
        if old[k] or not r["reachable"] or not r["source_label_resolved"]:
            continue
        chosen = changes[k]["new_path"] if k in changes else r["decision"]["path"]["key"]
        if chosen!=source or source not in pk or not obs.ids(r["raw"],pk):
            continue
        prior = ledger.get(k)
        if k in changes:
            assert changes[k]["P180"]=="correct" and changes[k]["P181"]=="bpe"
            reason = "P181_PATH_VETO"
            score = changes[k]["new_score"]
        else:
            assert prior and not prior["P180_accept"]
            reason = "P180_BPE" if prior["P180_score"] is not None else prior["gate_reason"]
            score = prior["P180_score"]
        b.append(dict(item(),group="B",side=("ACC" if source==pk[1] else "POSS"),
                      gate_reason=reason,gate_score=score))
    assert bpe==3691 and len(a)==94 and Counter(r["side"] for r in b)=={"POSS":188,"ACC":26}
    assert all(r["ids"] for r in a+b)
    assert Counter("POSS" if r["reference"]==r["paths"][0] else "ACC" if r["reference"]==r["paths"][1] else "other" for r in a)=={"POSS":71,"ACC":15,"other":8}
    for path in (P181/"tum-degisimler.jsonl",P180/"P180-degisen-kararlar.jsonl",P21/"dev-aligned-source.jsonl.gz"):
        assert digest(path)==manifest[str(path.relative_to(ROOT))]
    with (BASE/"kayitlar.jsonl").open("w",encoding="utf8") as out:
        for group in (a,b):
            for i,row in enumerate(group,1):
                row["case"] = f"{row['group']}{i:03d}"
                out.write(json.dumps(row,ensure_ascii=False)+"\n")
    print("A",len(a),"B",len(b),"ortak",len(set(map(token,a)) & set(map(token,b))),Counter(r["gate_reason"] for r in b))


if __name__=="__main__":
    main()
