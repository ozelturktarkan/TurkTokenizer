"""Bağlam taraması. Ölçüm başlamadan izler kapatılır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p462_ettirgen_ilgec.bag import causative as before
from .paylasilan import sentence, causative, good
from .bag import inspect
from .hazirla import A1, BASE, HERE, RUN, exclusions, read, lines, require
from .dosya import atomic


def scan(out, lock, tick):
    require(lock["a1_contract_id"] == A1, "P21")
    records = list(lines(BASE))
    data = read(HERE / "girdiler.json")
    previous = {v["position"]: v for v in lines(RUN / "izler.jsonl")}
    rules = Rules()
    blocked = exclusions() | set(rules.controls)
    require(len(blocked) == 109 and len(records) == len(data) == 84 and len(previous) == 1220, "Kapsam")
    buf = []
    for n, record in enumerate(records, 1):
        units = record["units"]
        require(data[record["sid"]] == " ".join(u["raw"] for u in units), record["sid"])
        common = sentence(units, blocked, rules)
        for i, u in enumerate(units):
            if not u["word"]:
                continue
            k = u["address"]
            local = inspect(units, i, blocked, rules)
            polarity = dict(before=before(u), after=causative(u)) if good(u, blocked) else None
            item = common.get(k, dict(relation=None, extension=None, shared=None))
            prior = previous[k]
            require(prior["raw"] == u["raw"] and prior["kept"] == u["keys"] and not prior["applied"]
                    and item["relation"] == prior["relation"], "P461 izi " + k)
            row = dict(prior, **item, local=local, polarity=polarity)
            buf.append(json.dumps(row, ensure_ascii=False) + "\n")
        if n % 20 == 0 or n == len(records):
            tick(f"K18.1 ve K18.2 · {n}/{len(records)} cümle kaydı")
    require(len(buf) == len(previous), "Sözcük sayısı")
    atomic(out / "izler.jsonl", "".join(buf))
