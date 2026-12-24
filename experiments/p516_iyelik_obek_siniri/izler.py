"""Bütün kapanmış P515 izlerini adres grubu ve etiket görmeden değerlendir."""
from hashlib import sha256
import gzip
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p514_iyelik_train_aktarimi.izler import fingerprint
from experiments.p514_iyelik_train_aktarimi.bag import paired,scope
from .bag import examine,combine
from .hazirla import A1,CACHE,TRAIN,RUN,BASE,read,require
from .dosya import save


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    inputs=read(BASE/"girdiler.json")
    pairs=inputs["pairs"]
    prior={r["address"]:(r["raw"],r["person"]) for r in stream(RUN/"izler.jsonl.gz")}
    held=read(BASE.parents[1]/"hedefler.json")["samples"]
    require(len(prior)==inputs["traced"] and not prior.keys() & held.keys(),"P515 adresleri")
    lex={r["raw"]:r["keys"] for r in stream(CACHE) if r["complete"]}
    require(len(lex)==inputs["complete"] and all(
        ps==[list(pair) for pair in paired(lex[w]) if scope(pair[0])] for w,ps in pairs.items()),
        "Özgün P514 çiftleri")
    order=sha256()
    total=written=0
    skipped={}
    tick(f"{len(prior)} eski iz · tamlayan, ortak sahip ve öbek sınırı")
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
                w,previous=prior.pop(a)
                require(raw==w,a)
                hint=examine(words,i,pairs[raw],lex)
                final=combine(previous,hint)
                fp.write(key(dict(address=a,raw=raw,previous=previous,**hint,**final))+"\n")
                written+=1
            if n%6000==0:
                tick(f"Bağlam · {n}/{inputs['sentences']} TRAIN cümlesi")
    require(not prior and skipped==held and written==inputs["traced"] and total==inputs["tokens"]
            and n==inputs["sentences"] and order.hexdigest()==inputs["order"],"Kapsam veya sıra")
    save(out/"girdiler.json",dict(phase="P516",source_run=RUN.name,traced=written,forms=len(pairs),
        excluded=len(held),tokens=total,sentences=n,order=order.hexdigest(),applied=False))
