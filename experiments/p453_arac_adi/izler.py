"""P21'in donmuş adaylarını kullan. Hedef ve grup bilgisi bu geçişe girmez."""
import json
from context_p21 import prepare_text,MORPH_KINDS
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import HERE,A1,CACHE,DELTA,read,lines,require
from .bag import evaluate


def load(words,lock,tick):
    bank={}
    sizes=read(HERE/"preparation.json")["inventory"]["cache"]
    for origin,file in (("parent",CACHE),("delta",DELTA)):
        n=0
        for row in lines(file):
            n+=1
            word=row["raw"]
            if word in words and (origin=="parent" or word in bank):
                bank[word]=(origin,row)
        require(n==sizes[origin],origin)
        tick(f"{origin} · {n} kayıt")
    missing=sorted(words-bank.keys())
    tick(f"{len(bank)} önbellek yazımı, {len(missing)} ek yazım")
    if missing:
        from typed_candidates_p21 import Analyzer
        engine=Analyzer()
        require(engine.manifest()==lock["native_manifest"],"P21 aday sağlayıcısı")
        for raw in missing:
            bank[raw]=("p21",engine.candidates(raw))
    return bank


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    texts=read(HERE/"girdiler.json")
    plans={sid:prepare_text(text) for sid,text in texts.items()}
    words={text.text[u.start:u.end] for text in plans.values() for u in text.units if u.kind in MORPH_KINDS}
    bank=load(words,lock,tick)
    rules=Rules()
    require(len(rules.controls)==55,"P416 kontrolleri")
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for n,(sid,plan) in enumerate(plans.items(),1):
            units=[]
            paths=[]
            for u in plan.units:
                if u.kind=="LAYOUT":
                    continue
                raw=plan.text[u.start:u.end]
                word=u.kind in MORPH_KINDS
                origin,row=bank[raw] if word else (None,None)
                choices=row["paths"] if word else []
                if word:
                    require(raw==row["raw"] and type(row["search_complete"]) is bool,raw)
                units.append(dict(address=f"{sid}/{len(units)}",start=u.start,end=u.end,raw=raw,
                                  word=word,group=u.group,origin=origin,complete=word and row["search_complete"],
                                  keys=sorted({p["key"] for p in choices})))
                paths.append(choices)
            require(plan.text==texts[sid]==" ".join(u["raw"] for u in units),sid)
            traces=[evaluate(rules,units,i,paths[i]) for i,u in enumerate(units) if u["word"]]
            f.write(json.dumps(dict(sid=sid,units=units,traces=traces),ensure_ascii=False)+"\n")
            if n%20==0 or n==len(plans):
                tick(f"K19.1 · {n}/{len(plans)} cümle kaydı")
