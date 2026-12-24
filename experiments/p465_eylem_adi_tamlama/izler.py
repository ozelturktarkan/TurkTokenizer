"""Yeni bağları hedef ve kaynak dosyasını açmadan bütün kayıtlar için çıkar."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p464_eylem_adi_yerel_bag.izler import document
from .bag import inspect
from .dosya import atomic
from .hazirla import HERE, RUN, P451, REF, BASE, A1, exclusions, read, lines, require


def write_rows(f, rows):
    atomic(f, "".join(json.dumps(v, ensure_ascii=False)+"\n" for v in rows))


def scan(out, lock, tick):
    require(lock["a1_contract_id"] == A1, "P21")
    rules = Rules()
    blocked = exclusions() | set(rules.controls)
    data = read(HERE/"girdiler.json")
    prior = {t["position"]:t for t in lines(RUN/"izler.jsonl")}
    buf = []
    for n, row in enumerate(lines(BASE), 1):
        x = document(row, data[row["sid"]], blocked)
        for i, u in enumerate(x["units"]):
            if not u["word"]:
                continue
            k = u["address"]
            prev = prior[k]
            require(prev["kept"] == u["keys"] and prev["raw"] == u["raw"] and not prev["applied"], k)
            q = prev["action_name"]
            modes = inspect(x, i, q["ortak"], rules) if q else None
            buf.append(dict(prev, compound=modes))
        if n%20 == 0 or n == len(data):
            tick(f"K08.2 ve K03.3 · {n}/{len(data)} cümle kaydı")
    require(len(data) == 84 and len(buf) == len(prior) == 1220 and len(blocked) == 109, "Kapsam")
    write_rows(out/"izler.jsonl", buf)
    tick("P451 · kayıtlı doğal örnekler ve tasarımlar")
    texts = read(P451/"girdiler.json")
    old = {v["code"]:v["traces"] for v in lines(RUN/"p451_izler.jsonl")}
    bank = []
    for row in lines(REF/"izler.jsonl"):
        code = row["code"]
        x = dict(code=code, units=row["units"], text=texts[code]["text"])
        decisions = []
        for prev in old[code]:
            i = prev["index"]
            require(x["units"][i]["start"] == prev["start"], code)
            modes = inspect(x, i, prev["modes"]["ortak"], rules)
            decisions.append(dict(index=i, start=prev["start"], modes=modes))
        bank.append(dict(code=code, traces=decisions))
    require(len(bank) == len(old) == 59, "P451 metinleri")
    write_rows(out/"p451_izler.jsonl", bank)
