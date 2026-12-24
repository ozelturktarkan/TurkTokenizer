"""Ham cümlelerin her birini aynı dondurulmuş P21 havuzuyla tara."""
import json
from context_p21 import prepare_text, MORPH_KINDS
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import HERE,read,require
from .bag import scan_sentence
from experiments.p448_genis_zaman_ikileme.izler import candidates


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
                units.append(dict(address=f"P450/{code}/{u.start}",raw=raw,start=u.start,end=u.end,
                                  kind=u.kind,group=u.group,index=u.index,origin=hit["origin"] if hit else None,
                                  complete=bool(hit and hit["complete"]),keys=hit["keys"] if hit else []))
            records=scan_sentence(rules,p.text,units)
            f.write(json.dumps(dict(code=code,units=units,traces=records),ensure_ascii=False)+"\n")
            if n%10==0 or n==len(plans):
                tick(f"K13.6 eylem bağları · {n}/{len(plans)} kayıt")
