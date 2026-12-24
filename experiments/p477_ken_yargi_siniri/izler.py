"""P476’nın kayıtlı tüm birimleri. Soru listesi ve referanslar ölçüme kadar açılmaz."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import RUN, A1, lines, require
from .dosya import atomic
from .bag import evaluate


def scan(out, lock, tick):
    require(lock["a1_contract_id"] == A1, "P21")
    rules = Rules()
    base = list(lines(RUN/"birimler.jsonl"))
    prior = {r["position"]: r["full"] for r in lines(RUN/"izler.jsonl")}
    require(len(base) == 182 and len(prior) == 2768, "P476 kapsamı")
    traces = []
    for n, doc in enumerate(base[:153], 1):
        seq = doc["units"]
        for i, u in enumerate(seq):
            k = u["address"]
            old = prior[k]
            require(k not in rules.controls and old["kept"] == u["keys"] and old["raw"] == u["raw"], k)
            here, full = evaluate(seq, i, old, rules)
            traces.append(dict(position=k, raw=u["raw"], old=old, local=here, full=full))
        if n%40 == 0 or n == 153:
            tick(f"Yargı ve öbek sınırları · {n}/153 cümle")
    require({r["position"] for r in traces} == set(prior) and len(traces) == len(prior), "İzler")
    atomic(out/"birimler.jsonl", (RUN/"birimler.jsonl").read_bytes())
    atomic(out/"izler.jsonl", "".join(json.dumps(r,ensure_ascii=False)+"\n" for r in traces))
