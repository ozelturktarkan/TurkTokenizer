"""Sadece P508'in kapatılmış fiziksel kayıtları ve harmanlanmamış 318 ad."""
import gzip
import json
from experiments.p507_lik_yumusamasi.bag import catalog
from .hazirla import HERE,REGISTRY,RUN,read,require,A1
from .bag import compact_path,fold,key
from .dosya import save


def lines(file):
    with gzip.open(file,"rb") as src:
        for line in src:
            yield json.loads(line)


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    plan=read(HERE/"hedefler.json")
    words=set(plan["queries"])
    inv=plan["expected"]
    pairs=catalog(read(REGISTRY)["records"])
    prior=read(RUN/"girdiler.json")
    require(len(pairs)==8 and pairs==prior["pairs"] and not words.intersection(prior["queries"]),"P508 ekleri")
    written=set()
    found=set()
    traces=keys=0
    # P508 ana kümesindeki 538 yazımı diğer kapsamların aynı adlı izlerinden ayır.
    allowed=set(plan["forms"])
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n") as f:
        for item in lines(RUN/"izler.jsonl.gz"):
            raw=item["raw"]
            if raw not in allowed:
                continue
            require(raw not in written and item["complete"] and not item["prior"] and
                    item["keys"]==sorted(set(item["keys"])),raw)
            links=[t for t in item["traces"] if t["lemma"]]
            names={t["lemma"] for t in links}
            require(len(names)==1 and names<=words,raw)
            word=next(iter(names))
            for t in links:
                pair=pairs[t["record"]]
                require(t["original"] in item["keys"] and t["output"]=="NOUN"
                        and not any(t[k] for k in ("ids","view","flags","queried","rules"))
                        and t["reason"]=="aynı türde bağımsız madde yok" and pair["hard_id"]==t["partner"]
                        and pair["mid"]==t["mid"] and fold(t["suffix"])==pair["soft"]
                        and fold(t["base"])+pair["hard"]==word and t["base"]+t["suffix"]+t["rest"]==raw,raw)
            f.write(key(dict(raw=raw,word=word,keys=item["keys"],traces=[compact_path(t) for t in links]))+"\n")
            written.add(raw)
            found.add(word)
            traces+=len(links)
            keys+=len(item["keys"])
    require(written==allowed and found==words and len(written)==inv["forms"]
            and traces==inv["traces"] and keys==inv["keys"],"Yazım, fiziksel iz ve anahtar")
    save(out/"girdiler.json",dict(phase="P509",queries=sorted(found),forms=len(written),traces=traces,
                                   keys=keys,applied=False,source_run=RUN.name))
    tick(f"{len(written)} yazım, {traces} iz ve {keys} özgün anahtar doğrulandı")
