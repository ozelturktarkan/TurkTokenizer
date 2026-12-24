"""İzlerden sonra adres, tam yol ve teknik çatı karşılaştırması."""
import csv
import json
from .hazirla import HERE,RUN,read,write,lines,require
from .bag import MODES


def unit(x,start,raw):
    return next((v for v in x["units"] if v["start"]==start and v["raw"]==raw),None)


def compare(code,q,x):
    t=next((r for r in x["traces"] if r["start"]==q["start"]),None)
    target=unit(x,q["start"],q["raw"])
    anchor=unit(x,q["head_start"],q["head"])
    pool=target["keys"] if target and target["complete"] else []
    hkeys=anchor["keys"] if anchor and anchor["complete"] else []
    aligned=bool(target and anchor and t)
    modes={}
    for m in MODES:
        record=t["modes"][m] if t else None
        w=record["witness"] if record else None
        keys=record["compatible"] if record else []
        kept=record["kept"] if record else pool
        address=bool(w and w["start"]==q["head_start"] and w["raw"]==q["head"])
        supported=bool(address and q["head_key"] in w["keys"])
        link=bool(record and record["branches"]==["K13.6"])
        compatible=q["preserving"] in keys
        modes[m]=dict(witness=w,link=link,address=address,head_supported=supported,
            joint=bool(link and supported and compatible),wrong=link and not address,
            compatible=keys,kept=kept,technical=compatible,all_converbs=bool(link and keys==q["converbs"]),
            lost=[k for k in q["converbs"] if k in pool and k not in kept],
            preferred=None if q["voice_gap"] else q["preferred"] in keys,
            unique_preferred=None if q["voice_gap"] else keys==[q["preferred"]],
            unique=len(keys)==1)
    return dict(code=code,question=q,aligned=aligned,target_complete=bool(target and target["complete"]),
                archive_same=pool==q["archived_keys"],original_present=q["original"] in pool,
                technical_present=q["preserving"] in pool,head_present=q["head_key"] in hkeys,
                modes=modes,applied=False)


def design(code,q,x):
    u=unit(x,q["start"],q["raw"])
    t=next((t for t in x["traces"] if t["start"]==q["start"]),None)
    available=bool(u and u["complete"] and any(
        json.loads(k)[2][-1:]==[["CONV_MADAN" if q["other_suffix"] else "CONV_MAKSIZIN","ADV"]]
        for k in u["keys"]))
    modes={}
    for m in MODES:
        b=t["modes"][m] if t else None
        w=b["witness"] if b else None
        if q["other_suffix"]:
            ok=not x["traces"]
        elif q["head"] is None:
            ok=bool(t and t["valid"] and not w and not b["branches"] and b["kept"]==u["keys"])
        else:
            ok=bool(w and (w["start"],w["raw"])==(q["head_start"],q["head"]) and b["branches"]==["K13.6"])
        modes[m]=dict(witness=w,match=bool(available and ok),linked=bool(b and b["branches"]))
    return dict(code=code,question=q,available=available,modes=modes)


def counts(rows,m):
    scores=[r["modes"][m] for r in rows]
    result={k:sum(v[k] is True for v in scores) for k in
            ("link","address","head_supported","joint","wrong","technical","all_converbs",
             "preferred","unique_preferred","unique")}
    result.update(n=len(rows),deferred=len(rows)-result["link"],
        preference_n=sum(v["preferred"] is not None for v in scores),
        lost=sum(len(v["lost"]) for v in scores),
        failed=[r["code"] for r in rows if not r["modes"][m]["joint"]])
    return result


def summary_counts(rows,designs):
    scopes={"all":rows}
    for tag,test in (("inner0",lambda q:q["inner"]==0),("inner1",lambda q:q["inner"]==1),
                     ("finite",lambda q:q["finite"]),("nonfinite",lambda q:not q["finite"]),
                     ("other_texts",lambda q:not q["shared"])):
        scopes[tag]=[r for r in rows if test(r["question"])]
    groups={label:{m:counts(batch,m) for m in MODES} for label,batch in scopes.items()}
    controls={m:dict(n=len(designs),matched=sum(r["modes"][m]["match"] for r in designs),
                failed=[r["code"] for r in designs if not r["modes"][m]["match"]],
                false_links=[r["code"] for r in designs if r["question"]["head"] is None and r["modes"][m]["linked"]])
              for m in MODES}
    inventory={k:sum(r[k] for r in rows) for k in
               ("aligned","archive_same","original_present","technical_present","head_present")}
    return dict(groups=groups,controls=controls,inventory=inventory)


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    texts=read(HERE/"girdiler.json")
    data={x["code"]:x for x in lines(out/"izler.jsonl")}
    require(len(data)==38 and set(data)==set(goal["items"])|set(goal["controls"]),"38 metin")
    rows=[compare(c,q,data[c]) for c,q in goal["items"].items()]
    controls=[design(c,q,data[c]) for c,q in goal["controls"].items()]
    shared=next(r for r in rows if r["question"]["shared"])
    current=data[shared["code"]]["units"]
    old=next(x["units"] for x in lines(RUN/"izler.jsonl") if x["code"]=="S15")
    fields=("raw","start","end","kind","group","index","complete","keys")
    same=len(current)==len(old) and all(all(a[k]==b[k] for k in fields) for a,b in zip(current,old))
    s15=goal["shared_witness"]
    agreement={}
    for m,v in shared["modes"].items():
        w=v["witness"]
        agreement[m]=bool(same and v["joint"] and w["start"]==s15["start"] and
                          shared["question"]["head_key"] in s15["keys"])
    overlap=dict(code=shared["code"],source="P449 S15",prior=s15,units_same=same,agreement=agreement)
    extra=[dict(code=c,start=t["start"]) for c,x in data.items() for t in x["traces"]
           if t["start"]!=(goal["items"].get(c) or goal["controls"].get(c))["start"]]
    totals=summary_counts(rows,controls)
    write(out/"kontroller.json",dict(phase="P450",design=controls,overlap=overlap,
          include_design_in_main=False,applied=False))
    write(out/"karsilastirma.json",dict(phase="P450",rows=rows,extra=extra,applied=False))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        tab=csv.writer(f,delimiter="\t",lineterminator="\n")
        tab.writerow(["Kod","INNER","Adres","Biçim","Koşul","Arşiv öbeği","Beklenen baş","Önerilen baş",
            "Kanıt","Baş adresi uydu","Baş anahtarı desteklendi","Birlikte","K13.6","Zarf-fiil yolu sayısı",
            "Kök ve çatı korundu","Tercih mevcut","Tercih tek","Çatı eksiği","Eski anahtar mevcut","Cümle"])
        for r in rows:
            q=r["question"]
            for m,b in r["modes"].items():
                w=b["witness"] or {}
                tab.writerow([r["code"],q["inner"],q["position"],q["raw"],m,q["predicate"],q["head"],
                    w.get("raw"),w.get("kind"),b["address"],b["head_supported"],b["joint"],b["link"],
                    len(b["compatible"]),b["technical"],b["preferred"],b["unique_preferred"],
                    q["voice_gap"],r["original_present"],texts[r["code"]]])
    return dict(phase="P450",source_run=RUN.name,totals=totals,rows=rows,checks=checks,design=controls,
                overlap=overlap,extra=extra,agent_draft=True,independent_evaluation=False,applied=False)
