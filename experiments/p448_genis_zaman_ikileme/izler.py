"""İlk geçişte yalnız ham metin, kararlı sınırlar ve P21 adayları vardır."""
import json
from context_p21 import prepare_text, MORPH_KINDS
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p443_sen_se_uzak_bas.izler import load
from .hazirla import HERE,read,require
from .bag import scan_sentence


def candidates(plans,lock,tick):
    needed={p.text[u.start:u.end] for p in plans.values() for u in p.units if u.kind in MORPH_KINDS}
    bank=load(needed,tick)
    missing=sorted(needed-bank.keys())
    tick(f"{len(bank)} önbellek yazımı, {len(missing)} ek yazım için sabit P21")
    if missing:
        from typed_candidates_p21 import Analyzer
        engine=Analyzer()
        require(engine.manifest()==lock["native_manifest"],"Donmuş P21 sağlayıcısı")
        for word in missing:
            r=engine.candidates(word)
            require(r["raw"]==word and type(r["search_complete"]) is bool,word)
            bank[word]=dict(origin="p21",complete=r["search_complete"],
                            keys=sorted({p["key"] for p in r["paths"]}))
    return bank


def scan(out,lock,tick):
    texts=read(HERE/"girdiler.json")
    plans={code:prepare_text(text) for code,text in texts.items()}
    bank=candidates(plans,lock,tick)
    rules=Rules()
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for n,(code,p) in enumerate(plans.items(),1):
            units=[]
            for u in p.units:
                if u.kind=="LAYOUT":
                    continue
                raw=p.text[u.start:u.end]
                hit=bank[raw] if u.kind in MORPH_KINDS else None
                units.append(dict(address=f"P448/{code}/{u.start}",raw=raw,start=u.start,end=u.end,
                                  kind=u.kind,group=u.group,index=u.index,origin=hit["origin"] if hit else None,
                                  complete=bool(hit and hit["complete"]),keys=hit["keys"] if hit else []))
            records=scan_sentence(rules,p.text,units)
            f.write(json.dumps(dict(code=code,units=units,traces=records),ensure_ascii=False)+"\n")
            if n%10==0:
                tick(f"İki yönlü aday taraması · {n}/{len(plans)} kayıt")
