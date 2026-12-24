"""P512'nin kapanmış bağlam ve aday izlerini oku. Kaynak ve notlar ölçüme bırakılır."""
import gzip
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.izler import stream
from .bag import signal,combine
from .dosya import save
from .hazirla import A1,HERE,RUN,PAIR,require,read


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    samples=read(HERE/"hedefler.json")["samples"]
    pairs=read(PAIR/"girdiler.json")["pairs"]
    cache=read(RUN/"girdiler.json")
    lex=cache["lex"]
    prior={r["address"]:r for r in stream(RUN/"izler.jsonl.gz")}
    require(samples.keys()==prior.keys() and set(samples.values())==pairs.keys()
            and cache["positions"]==len(prior)==807 and cache["cached"]==len(lex),"P512 girdi")
    tick("P512 pencereleri ve kişi çiftlerinde bağımsız ek ipucu")
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n") as fp:
        for a,raw in samples.items():
            prev=prior[a]
            words,i=prev["window"],prev["index"]
            require(words[i]==prev["raw"]==raw and raw in lex,a)
            cue=signal(words,i,pairs[raw],lex)
            old={k:prev[k] for k in ("person","proximity","attachment","adverb","right","offset")}
            output=combine(old,cue)
            fp.write(key(dict(address=a,raw=raw,before=old,**cue,**output))+"\n")
    save(out/"girdiler.json",dict(phase="P513",source_run=RUN.name,positions=len(samples),
        forms=len(pairs),neighbors=cache["neighbors"],cached=len(lex),applied=False))
