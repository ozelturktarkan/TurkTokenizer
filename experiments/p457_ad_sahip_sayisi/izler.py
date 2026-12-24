"""Bütün sözcüklerde P456'dan yalnız nesne ve dış yapı koşulunu aktar."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import HERE, BASE, RUN, A1, lines, read, require
from .bag import decide, witnesses


def scan(out, lock, tick):
    require(lock["a1_contract_id"]==A1, "P21")
    data = read(HERE/"girdiler.json")
    records = list(lines(BASE))
    gate = {t["position"]: bool(t["role"]=="nesne_adayi" and t["action"] and t["form"]=="iyelik_belirtme")
            for t in lines(RUN/"izler.jsonl")}
    rules = Rules()
    require(len(rules.controls)==55 and len(gate)==1220 and len(records)==len(data)==84, "Kapsam")
    index = witnesses(records, rules.controls)
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as stream:
        for n,r in enumerate(records,1):
            units = r["units"]
            require(data[r["sid"]]==" ".join(u["raw"] for u in units), r["sid"])
            for i,u in enumerate(units):
                if u["word"]:
                    tr = decide(rules, units, i, gate[u["address"]], index)
                    stream.write(json.dumps(tr,ensure_ascii=False)+"\n")
            if n%20==0 or n==len(data):
                tick(f"K05.1, K05.2 ve K05.3 · {n}/{len(data)} cümle kaydı")
