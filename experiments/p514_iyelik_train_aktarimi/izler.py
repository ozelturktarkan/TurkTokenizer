"""P508 adayları ve ham TRAIN sözcükleri. Kaynakla karşılaştırma izler kapandıktan sonra."""
import gzip
from hashlib import sha256
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.izler import stream
from .bag import paired,scope,infer
from .hazirla import HERE,CACHE,TRAIN,A1,read,require
from .dosya import save


def fingerprint(h,sid,words):
    h.update((key([sid,words])+"\n").encode("utf8"))


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    goal=read(HERE/"hedefler.json")
    held=goal["samples"]
    inv=goal["expected"]
    lex,targets={},{}
    seen=set()
    for row in stream(CACHE):
        raw=row["raw"]
        require(raw not in seen,"Tekrarlı P508 yazımı")
        seen.add(raw)
        if row["complete"]:
            lex[raw]=row["keys"]
            pairs=[p for p in paired(lex[raw]) if scope(p[0])]
            if pairs:
                targets[raw]=pairs
    require(len(seen)==inv["forms"],"P508 yazım sayısı")
    tick(f"{len(targets)} yazımda iyelik ve hâl çifti var. 807 konum dışarıda tutuluyor")
    total=traced=0
    skipped={}
    ids=set()
    order=sha256()
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n") as fp:
        for doc in stream(TRAIN):
            sid=doc["id"]
            require(sid not in ids,sid)
            ids.add(sid)
            words=[t["raw"] for t in doc["tokens"]]
            fingerprint(order,sid,words)
            total+=len(words)
            for i,raw in enumerate(words):
                a=f"{sid}/{i}"
                if a in held:
                    skipped[a]=raw
                    continue
                if raw not in targets:
                    continue
                note=infer(words,i,targets[raw],lex)
                fp.write(key(dict(address=a,raw=raw,**note))+"\n")
                traced+=1
            if len(ids)%6000==0:
                tick(f"İyelik ipuçları · {len(ids)}/{inv['sentences']} TRAIN cümlesi")
    require(skipped==held and total==inv["tokens"] and len(ids)==inv["sentences"],"TRAIN kapsamı")
    save(out/"girdiler.json",dict(phase="P514",tokens=total,sentences=len(ids),excluded=len(skipped),
        forms=len(seen),complete=len(lex),pairs=targets,traced=traced,order=order.hexdigest(),applied=False))
