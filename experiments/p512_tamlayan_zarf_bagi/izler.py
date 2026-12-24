"""Yalnız ham TRAIN metni, kayıtlı adaylar ve P511'in otomatik ipuçları."""
import gzip
from collections import defaultdict
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.izler import stream
from .hazirla import A1,HERE,RUN,BASE,TRAIN,CACHE,require,read
from .dosya import save
from .bag import inspect


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    samples=read(HERE/"hedefler.json")["samples"]
    pairs=read(RUN/"girdiler.json")["pairs"]
    forms=read(BASE/"girdiler.json")["forms"]
    prev={r["address"]:r for r in stream(RUN/"izler.jsonl.gz")}
    context={r["address"]:r for r in stream(BASE/"izler.jsonl.gz")}
    require(samples.keys()==prev.keys()==context.keys() and set(samples.values())==pairs.keys()==forms.keys(),"Girdi")
    need=defaultdict(list)
    for a in samples:
        sid,j=a.rsplit("/",1)
        need[sid].append((a,int(j)))
    texts={}
    wanted=set()
    for doc in stream(TRAIN):
        if doc["id"] not in need:
            continue
        words=[t["raw"] for t in doc["tokens"]]
        for a,i in need.pop(doc["id"]):
            raw=words[i]
            require(samples[a]==raw==prev[a]["raw"] and doc["document"]==context[a]["document"]
                    and " ".join(words[:i]+["["+raw+"]"]+words[i+1:])==context[a]["context"],a)
            texts[a]=(words,i)
            wanted.update(words[max(i-5,0):i+3])
        if not need:
            break
    require(not need,"Eksik metin")
    tick("P508 komşu adayları, P510 yolları ve P511 kişi çiftleri")
    lex={r["raw"]:r["keys"] for r in stream(CACHE) if r["raw"] in wanted and r["complete"]}
    require(all(f["keys"]==lex.get(raw) for raw,f in forms.items()),"Özgün aday listeleri")
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n") as fp:
        for a,raw in samples.items():
            words,i=texts[a]
            old={k:prev[a][k] for k in ("rule","person","proof")}
            answer=inspect(words,i,pairs[raw],lex,old)
            window=words[max(i-5,0):i+3]
            fp.write(key(dict(address=a,raw=raw,before=old,window=window,index=min(i,5),**answer))+"\n")
    save(out/"girdiler.json",dict(phase="P512",source_run=RUN.name,positions=len(texts),
            forms=len(forms),neighbors=len(wanted),cached=len(lex),missing=sorted(wanted-set(lex)),
            lex=lex,applied=False))
