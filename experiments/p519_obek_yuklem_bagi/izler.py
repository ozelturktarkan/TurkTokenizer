"""Karar yalnız eski kişi, yerel işaret, ham metin ve özgün adaylarla verilir."""
from hashlib import sha256
import gzip
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p514_iyelik_train_aktarimi.izler import fingerprint
from experiments.p514_iyelik_train_aktarimi.bag import paired,scope
from .hazirla import A1,CACHE,TRAIN,RUN,BASE,read,require
from .bag import examine,bare_adverbs
from .dosya import save


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    base=read(BASE/"girdiler.json")
    pairs=base["pairs"]
    held=read(BASE.parents[1]/"hedefler.json")["samples"]
    # P518 birleşik kararını taşımıyoruz. Yerel karşılaştırma P517 kişisiyle başlar.
    prior={r["address"]:(r["raw"],r["previous"],r["panel"],r.get("local"),r.get("adv"))
           for r in stream(RUN/"izler.jsonl.gz")}
    require(len(prior)==base["traced"] and not prior.keys() & held.keys(),"P518 kapsamı")
    lex={r["raw"]:r["keys"] for r in stream(CACHE) if r["complete"]}
    require(len(lex)==base["complete"] and all(
        ps==[list(pair) for pair in paired(lex[w]) if scope(pair[0])] for w,ps in pairs.items()),
        "P508 ve P514 özgün çiftleri")
    forms={w for w in pairs if bare_adverbs(lex[w])}
    order=sha256()
    total=written=panel=0
    skipped={}
    tick("Yerel işaret, öbek sınırı ve yüklem için aynı cümleler")
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n") as fp:
        for n,doc in enumerate(stream(TRAIN),1):
            sid=doc["id"]
            words=[t["raw"] for t in doc["tokens"]]
            fingerprint(order,sid,words)
            total+=len(words)
            for i,raw in enumerate(words):
                a=f"{sid}/{i}"
                if a in held:
                    skipped[a]=raw
                    continue
                if raw not in pairs:
                    continue
                w,previous,in_panel,baseline,adv=prior.pop(a)
                require(w==raw and (w in forms)==in_panel,a+" girdi")
                t=dict(address=a,raw=w,previous=previous,panel=in_panel,person=previous)
                if in_panel:
                    t.update(examine(words,i,lex,pairs[raw],previous,baseline))
                    require(t["adv"]==adv and (not t["joint"] or t["joint"] in lex[w]),a+" yol")
                    panel+=1
                fp.write(key(t)+"\n")
                written+=1
            if n%6000==0:
                tick(f"Sağ ve sol öbekler · {n}/{base['sentences']} TRAIN cümlesi")
    require(not prior and skipped==held and written==base["traced"] and total==base["tokens"]
            and n==base["sentences"] and order.hexdigest()==base["order"],"Kapsam veya sıra")
    save(out/"girdiler.json",dict(phase="P519",source_run=RUN.name,traced=written,main=panel,
        excluded=len(skipped),tokens=total,sentences=n,order=order.hexdigest(),applied=False))
