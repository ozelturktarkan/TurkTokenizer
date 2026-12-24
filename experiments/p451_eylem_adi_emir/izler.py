"""Ham cümlelerin her birini aynı dondurulmuş P21 havuzuyla tara."""
import json
from context_p21 import prepare_text, MORPH_KINDS
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import HERE,read,require
from .bag import scan_document
from collections import defaultdict
from experiments.p448_genis_zaman_ikileme.izler import candidates


def scan(out,lock,tick):
    entries=read(HERE/"girdiler.json")
    texts={c:r['text'] for c,r in entries.items()}
    plans={code:prepare_text(text) for code,text in texts.items()}
    bank=candidates(plans,lock,tick)
    rules=Rules()
    docs=defaultdict(list)
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for n,(code,p) in enumerate(plans.items(),1):
            units=[]
            for u in p.units:
                if u.kind=="LAYOUT":
                    continue
                raw=p.text[u.start:u.end]
                hit=bank[raw] if u.kind in MORPH_KINDS else None
                units.append(dict(address=f"P451/{code}/{u.start}",raw=raw,start=u.start,end=u.end,
                                  kind=u.kind,group=u.group,index=u.index,origin=hit["origin"] if hit else None,
                                  complete=bool(hit and hit["complete"]),keys=hit["keys"] if hit else []))
            docs[entries[code]["doc"]].append(dict(code=code,units=units,**entries[code]))
        done=0
        for batch in docs.values():
            for result in scan_document(rules,sorted(batch,key=lambda v:v["order"])):
                f.write(json.dumps(result,ensure_ascii=False)+"\n")
                done+=1
                if done%10==0 or done==len(entries):
                    tick(f"K08 · {done}/{len(entries)} metin")
        require(done==len(entries),"Tarama boyutu")
