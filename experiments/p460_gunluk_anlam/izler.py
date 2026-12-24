"""Yalnız kayıtlı biçim adayları ve öbek sınırlarıyla anlam izlerini çıkar."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import HERE,BASE,RUN,PREVIOUS_RUN,A1,require,read,lines
from .anlam import prepare,assess


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    data=read(HERE/"girdiler.json")
    records=list(lines(BASE))
    prior={r["position"]:r for r in lines(RUN/"izler.jsonl")}
    old=read(PREVIOUS_RUN/"kontroller.json")
    blocked=(set(Rules().controls)|set(old["remaining"])|{r["position"] for r in old["separate"]}
             |{old["genitive"]["position"]})
    require(len(blocked)==109 and len(records)==len(data)==84 and len(prior)==1220,"Kayıtlar")
    # Karar koduna P459'un seçimi, ölçüm tablosu veya dayanak adresleri aktarılmaz.
    shapes={k:{f:t[f] for f in ("active","left","branches")} for k,t in prior.items()}
    index=prepare(records,shapes,blocked)
    _,events,pairs=index
    require(set(pairs)=={k for k,t in prior.items() if t["active"]},"Öbek konumları")
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for n,r in enumerate(records,1):
            require(data[r["sid"]]==" ".join(u["raw"] for u in r["units"]),r["sid"])
            for u in r["units"]:
                if not u["word"]:
                    continue
                k=u["address"]
                t=prior[k]
                require(t["kept"]==u["keys"] and not t["applied"],k)
                q=assess(pairs[k],index) if k in pairs else None
                row=dict(position=k,raw=u["raw"],kept=u["keys"],applied=False,
                         scope=t["scope"],outer=t["outer"],prior_common=t["common"],
                         context=events.get(k),assessment=q)
                f.write(json.dumps(row,ensure_ascii=False)+"\n")
            if n%20==0 or n==len(records):
                tick(f"Anlam ve dayanaklar · {n}/{len(records)} cümle kaydı")
