"""Arşivlenmiş P446 izleri ve ayrı kontrol metinleri. Beklenti dosyasını okumaz."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p443_sen_se_uzak_bas.izler import load
from experiments.p446_tarz_niteleme.bag import local
from .hazirla import HERE,read,write,require
from .bag import compare_all


def initial(rules,units):
    return [dict(index=t["index"],event=t["event"],context=t["modes"]["joint"])
            for t in local(rules,units)]


def separate(out,rules):
    controls=read(HERE/"ayri_kontrol.json")
    require(not controls["include_in_main"],"Kontrol grubu")
    result=[]
    for r in controls["items"]:
        units=[dict(raw=w,state="word",keys=v["keys"],address=f"{r['id']}/{i}")
               for i,(w,v) in enumerate(zip(r["words"],r["units"],strict=True))]
        marks=compare_all(rules,units,initial(rules,units))
        kept={t["index"]:t["modes"]["joint"]["kept"] for t in marks}
        for pair in r["pairs"]:
            i,j,l,h=pair
            ok=l in kept.get(i,units[i]["keys"]) and h in kept.get(j,units[j]["keys"])
            result.append(dict(code=r["id"],pair=pair,kept=ok,observed=sorted(kept),applied=False))
    require(len(result)==6,"Altı eski çift")
    write(out/"kontroller.json",dict(rows=result,include_in_main=False,source_run=controls["source_run"],applied=False))


def scan(out,tick):
    data=read(HERE/"girdiler.json")
    rules=Rules()
    needed={v["raw"] for r in data.values() for v in r.get("tokens",[]) if v["state"]=="word"}
    tick(f"Altı ayrı emir ve istek cümlesi için {len(needed)} TRAIN yazımı")
    bank=load(needed,tick)
    tick("P446 kayıtları ve yeni kontroller · dört koşul")
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for sid,r in data.items():
            if "base" in r:
                units=r["units"]
                base=r["base"]
            else:
                units=[]
                for i,v in enumerate(r["tokens"]):
                    keys=[]
                    if v["state"]=="word":
                        hit=bank.get(v["raw"])
                        require(hit and hit["complete"] and len(hit["keys"])==v["count"],sid)
                        keys=hit["keys"]
                    units.append(dict(raw=v["raw"],state=v["state"],keys=keys,address=f"{sid}/{i}"))
                base=initial(rules,units)
            traces=compare_all(rules,units,base)
            f.write(json.dumps(dict(sid=sid,units=units,traces=traces),ensure_ascii=False)+"\n")
    tick("Ana izler kapandı. Altı eski çift ayrı denetleniyor")
    separate(out,rules)
