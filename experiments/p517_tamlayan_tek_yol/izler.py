"""Önceki iz ve yazım adaylarını eşleştir. Değerlendirme verisini karardan ayrı tut."""
from hashlib import sha256
import gzip
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p514_iyelik_train_aktarimi.izler import fingerprint
from .bag import SECOND,examine,combine
from .hazirla import A1,CACHE,TRAIN,RUN,BASE,read,require
from .dosya import save


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    base=read(BASE/"girdiler.json")
    pairs=base["pairs"]
    held=read(BASE.parents[1]/"hedefler.json")["samples"]
    prior={r["address"]:r for r in stream(RUN/"izler.jsonl.gz")}
    require(len(prior)==base["traced"] and not prior.keys() & held.keys(),"P516 izleri")
    lex={r["raw"]:r["keys"] for r in stream(CACHE) if r["complete"]}
    require(len(lex)==base["complete"],"P508 adayları")
    tick(f"{len(prior)} iz · tamlayan ve hedef yolları")
    order=sha256()
    total=written=0
    skipped={}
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
                old=prior.pop(a)
                left=words[i-1] if i else ""
                near=lex.get(left,[]) if i else []
                require(old["raw"]==raw and near==old["left_keys"],a+" komşu")
                # Uzak ikinci kişi denetiminde ara sözcüğe yanlışlıkla tamlayan rolü verme.
                hint=old["raw_hint"]
                gap=old["gap"]
                j=i-1-gap if hint==SECOND and gap>0 else i-1
                require(j>=0 or not hint,a+" tamlayan konumu")
                word=words[j] if j>=0 else ""
                keys=lex.get(word,[]) if j>=0 else []
                note=examine(keys,hint,gap,pairs[raw],lex[raw],old["target_keys"])
                previous=old["person"]
                final=combine(previous,note["signal"])
                fp.write(key(dict(address=a,raw=raw,previous=previous,raw_hint=hint,
                                  owner_address=f"{sid}/{j}" if j>=0 else "",owner=word,
                                  left=left,**note,**final))+"\n")
                written+=1
            if n%6000==0:
                tick(f"Özgün yollar · {n}/{base['sentences']} TRAIN cümlesi")
    require(not prior and skipped==held and written==base["traced"] and total==base["tokens"]
            and n==base["sentences"] and order.hexdigest()==base["order"],"Kapsam veya sıra")
    save(out/"girdiler.json",dict(phase="P517",source_run=RUN.name,traced=written,forms=len(pairs),
        excluded=len(held),tokens=total,sentences=n,order=order.hexdigest(),applied=False))
