"""Etiketsiz geçiş. Tüm cümlede biçim adaylarını tara, sonra ayrı eski çifti kontrol et."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p443_sen_se_uzak_bas.izler import load, aligned
from .hazirla import HERE, ARCHIVES, read, lines, require
from .nitele import scan_units


def units_for(row,cache):
    units=[]
    for i,t in enumerate(row["tokens"]):
        keys=[]
        if t["state"]=="word":
            hit=cache.get(t["raw"])
            require(hit and hit["complete"] is True and len(hit["keys"])==t["count"],t["raw"])
            keys=hit["keys"]
        units.append(dict(raw=t["raw"],state=t["state"],keys=keys,address=f"P445/{row['id']}/{i}"))
    return units


def controls(out,rules):
    group=read(HERE/"ayri_kontrol.json")
    require(not group["include_in_main"],"Kontroller ana kümeye giremez")
    rows=[]
    for r in group["items"]:
        units=[dict(raw=w,keys=u["keys"],state="word",address=f"P445/{r['id']}/{i}")
               for i,(w,u) in enumerate(zip(r["words"],r["units"],strict=True))]
        traces=scan_units(rules,units)
        after={x["index"]:x["modes"]["joint"]["kept"] for x in traces}
        for p in r["pairs"]:
            i,j,l,h=p
            kept=l in after.get(i,units[i]["keys"]) and h in after.get(j,units[j]["keys"])
            rows.append(dict(code=r["id"],pair=p,kept=kept,observed=sorted(after),applied=False))
    require(len(rows)==6,"Altı eski çift")
    (out/"kontroller.json").write_text(json.dumps(dict(rows=rows,include_in_main=False,
          source_run=group["source_run"],applied=False),ensure_ascii=False,indent=2)+"\n",encoding="utf8")


def scan(out,tick):
    inputs=read(HERE/"girdiler.json")
    rules=Rules()
    needed={v["raw"] for row in inputs for v in row["tokens"] if v["state"]=="word"}
    cache={}
    for name,_ in ARCHIVES.values():
        for r in lines(HERE.parent/name/"onbellek.jsonl"):
            x=r["record"]
            if r["raw"] in needed and x["search_complete"] is True:
                cache[r["raw"]]=dict(keys=sorted({p["key"] for p in x["paths"]}),complete=True)
    tick(f"Eski arşivlerden {len(cache)} yazım. Kalan {len(needed-cache.keys())} yazım için TRAIN önbelleği")
    if needed-cache.keys():
        cache.update(load(needed-cache.keys(),tick))
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for row in inputs:
            units=units_for(row,cache)
            if all(t["state"]=="word" for t in units):
                require(aligned([t["raw"] for t in units]),row["id"])
            marks=scan_units(rules,units)
            f.write(json.dumps(dict(id=row["id"],units=units,traces=marks),ensure_ascii=False)+"\n")
    tick("Ana izler kapandı. G07, T08 ve T33 için ayrı denetim")
    controls(out,rules)
