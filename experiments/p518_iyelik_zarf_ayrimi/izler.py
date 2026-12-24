"""P517 kişi işaretini ve P508 adaylarını yalnız ham TRAIN bağlamıyla incele."""
from collections import defaultdict
from hashlib import sha256
import gzip
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p514_iyelik_train_aktarimi.izler import fingerprint
from experiments.p514_iyelik_train_aktarimi.bag import paired,scope
from .hazirla import A1,CACHE,TRAIN,RUN,BASE,read,require
from .bag import facts,bare_adverbs,witnesses,decide
from .dosya import save


def fold(w):
    return w.replace("I","ı").replace("İ","i").lower()


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    base=read(BASE/"girdiler.json")
    pairs=base["pairs"]
    held=read(BASE.parents[1]/"hedefler.json")["samples"]
    blocked={a.rsplit("/",1)[0] for a in held}
    prior={r["address"]:(r["raw"],r["person"]) for r in stream(RUN/"izler.jsonl.gz")}
    require(len(prior)==base["traced"] and not prior.keys() & held.keys(),"P517 adresleri")
    lex={r["raw"]:r["keys"] for r in stream(CACHE) if r["complete"]}
    require(len(lex)==base["complete"] and all(
        ps==[list(pair) for pair in paired(lex[w]) if scope(pair[0])] for w,ps in pairs.items()),
        "P508 ve P514 çiftleri")
    forms={w for w in pairs if bare_adverbs(lex[w])}
    rows=[]
    pool=defaultdict(list)
    tick("Ham cümleler, özgün adaylar ve sağdaki yüklem olasılığı")
    order=sha256()
    total=0
    skipped={}
    for n,doc in enumerate(stream(TRAIN),1):
        sid=doc["id"]
        words=[t["raw"] for t in doc["tokens"]]
        fingerprint(order,sid,words)
        total+=len(words)
        sig=None
        for i,raw in enumerate(words):
            a=f"{sid}/{i}"
            if a in held:
                skipped[a]=raw
                continue
            if raw not in pairs:
                continue
            old,previous=prior.pop(a)
            require(old==raw,a+" yazım")
            row=dict(address=a,raw=raw,previous=previous,person=previous,panel=raw in forms)
            rows.append(row)
            if not row["panel"]:
                continue
            if sig is None:
                sig=sha256(key([fold(w) for w in words]).encode("utf8")).hexdigest()
            row.update(document=str(doc["document"]),form=fold(raw),signature=sig,usable=sid not in blocked,
                       **facts(words,i,lex,pairs[raw]))
            pool[row["form"]].append(row)
        if n%6000==0:
            tick(f"Bağlam · {n}/{base['sentences']} TRAIN cümlesi")
    require(not prior and skipped==held and len(rows)==base["traced"] and total==base["tokens"]
            and n==base["sentences"] and order.hexdigest()==base["order"],"Kapsam veya sıra")
    tick("Ayrı belgelerde cümle başı ve virgül tanıkları, üç karşılaştırma")
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n") as fp:
        for t in rows:
            if t["panel"]:
                first,second=witnesses(t,pool[t["form"]])
                t.update(decide(t,t["previous"],first,second))
            fp.write(key(t)+"\n")
    save(out/"girdiler.json",dict(phase="P518",source_run=RUN.name,traced=len(rows),
        main=sum(map(len,pool.values())),forms=len(pool),writings=sum(len({t["raw"] for t in xs})
        for xs in pool.values()),excluded=len(skipped),tokens=total,sentences=n,order=order.hexdigest(),applied=False))
