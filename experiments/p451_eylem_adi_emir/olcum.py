"""Etiketler ve arşiv hedefleri yalnız iz dosyası kapandıktan sonra okunur."""
import csv
import json
from .bag import FLAGS,MODES
from .hazirla import HERE,RUN,lines,read,write,require


def locate(x,q):
    u=next((v for v in x["units"] if v["start"]==q["start"] and v["raw"]==q["raw"]),None)
    t=next((v for v in x["traces"] if u and v["start"]==q["start"]),None)
    pool=u["keys"] if u and u["complete"] else []
    return pool,t


def compare_point(got,want):
    return bool(got and all(got[k]==want[k] for k in ("code","start","raw")))


def evaluate(c,x,q):
    pool,t=locate(x,q)
    scores={}
    for m in MODES:
        s=t["modes"][m] if t else dict(role="absent",links=[],branches=[],compatible=[],supported=[],kept=pool)
        pick=s["links"][0] if len(s["links"])==1 else {}
        a=pick.get("anchor")
        addr=compare_point(a,q["anchor"])
        linked=bool(addr and q["anchor"]["key"] in a["keys"])
        other=q["negation"] or q["genitive"]
        e=pick.get("evidence")
        extra=None if not other else bool(compare_point(e,other) and other["key"] in e["keys"])
        role=s["role"]==q["role"]
        pref=q["preferred"] in s["supported"]
        exact=bool(role and linked and extra is not False and pref)
        scores[m]=dict(role=s["role"],branches=s["branches"],anchor=a,reason=pick.get("reason"),
            role_match=role,address=addr,head_key=linked,extra=extra,preferred_supported=pref,
            joint=exact,branch_joint=exact and bool(s["branches"]),wrong=not role and s["role"] not in ("defer","absent"),
            kept=s["kept"],supported=s["supported"],source_kept=q["original"] in s["kept"],
            preferred_kept=q["preferred"] in s["kept"],
            alternate_kept=None if not q["alternate"] else q["alternate"] in s["kept"],
            unique=exact and s["kept"]==[q["preferred"]])
    return dict(code=c,question=q,available=bool(t),original_available=q["original"] in pool,
                preferred_available=q["preferred"] in pool,alternate_available=q["alternate"] in pool
                if q["alternate"] else None,n=len(pool),modes=scores,applied=False)


def design(c,x,q):
    pool,t=locate(x,q)
    positive=any("TAM_IMP" in [e[0] for e in json.loads(k)[2]] and
                 "POLARITY_NEG" not in [e[0] for e in json.loads(k)[2]] for k in pool)
    modes={}
    for m in MODES:
        role=t["modes"][m]["role"] if t else "outside"
        ready=bool(t) if q["role"]!="outside" else positive
        modes[m]=dict(role=role,match=ready and q["role"]==role,
                      safe=not t or t["modes"][m]["kept"]==pool)
    return dict(code=c,question=q,available=bool(pool),modes=modes)


def counts(batch,m):
    seq=[r["modes"][m] for r in batch]
    result={k:sum(v[k] for v in seq) for k in ("role_match","address","head_key","preferred_supported",
          "joint","branch_joint","wrong","preferred_kept","source_kept","unique")}
    result.update(n=len(batch),deferred=sum(s["role"]=="defer" for s in seq),
                  absent=sum(s["role"]=="absent" for s in seq),
                  failed=[r["code"] for r in batch if not r["modes"][m]["joint"]],
                  excluded=[r["code"] for r in batch if r["original_available"] and not r["modes"][m]["source_kept"]],
                  lost=[r["code"] for r in batch if r["preferred_available"] and not r["modes"][m]["preferred_kept"]],
                  alt_lost=[r["code"] for r in batch if r["alternate_available"] and not r["modes"][m]["alternate_kept"]])
    return result


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    data=read(HERE/"girdiler.json")
    xs={v["code"]:v for v in lines(out/"izler.jsonl")}
    require(len(xs)==59 and set(xs)==set(data),"59 metin")
    rows=[evaluate(c,xs[c],q) for c,q in goal["items"].items()]
    controls=[design(c,xs[c],q) for c,q in goal["controls"].items()]
    batches={"all":rows,"branches":[r for r in rows if r["question"]["role"] in FLAGS]}
    for role in (*FLAGS,"object"):
        batches[role]=[r for r in rows if r["question"]["role"]==role]
    for group in ("ad","emir","olumsuz_ad"):
        batches[group]=[r for r in rows if r["question"]["group"]==group]
    groups={k:{m:counts(batch,m) for m in MODES} for k,batch in batches.items()}
    design_counts={m:dict(matched=sum(r["modes"][m]["match"] for r in controls),
                       failed=[r["code"] for r in controls if not r["modes"][m]["match"]]) for m in MODES}
    old=next(x for x in lines(RUN/"izler.jsonl") if x["code"]=="M10")
    current=next(r for r in rows if r["question"]["group"]=="olumsuz_ad")
    seq=xs[current["code"]]["units"]
    fields=("raw","start","end","kind","group","index","complete","keys")
    same=len(seq)==len(old["units"]) and all(all(v[k]==u[k] for k in fields) for u,v in zip(seq,old["units"]))
    overlap=dict(code=current["code"],prior="P450 M10",units_same=same)
    extras=[dict(code=c,start=t["start"],role=t["modes"]["joint"]["role"])
            for c,q in goal["items"].items() for t in xs[c]["traces"] if t["start"]!=q["start"]]
    totals=dict(groups=groups,design=design_counts,extra=len(extras),inventory={
        k:sum(r[k] is True for r in rows) for k in ("available","original_available","preferred_available","alternate_available")})
    write(out/"kontroller.json",dict(phase="P451",controls=controls,overlap=overlap,include_in_main=False,applied=False))
    write(out/"karsilastirma.json",dict(phase="P451",rows=rows,extras=extras,applied=False))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        tab=csv.writer(f,delimiter="\t",lineterminator="\n")
        tab.writerow(["Kod","Adres","Sözcük","Koşul","Beklenti","Karar","Dal","İşaret","Beklenen dayanak",
            "Bulunan dayanak","Adres uydu","Dayanak yolu","Ek bağ","Hedef desteklendi","Birlikte","Dal ve yollar",
            "Kaynak kaldı","Tercih kaldı","Alternatif kaldı","Kalan yol","Cümle"])
        for r in rows:
            q=r["question"]
            for m,v in r["modes"].items():
                tab.writerow([r["code"],q["position"],q["raw"],m,q["role"],v["role"],",".join(v["branches"]),
                    v["reason"],q["anchor"]["raw"],(v["anchor"] or {}).get("raw"),v["address"],v["head_key"],
                    v["extra"],v["preferred_supported"],v["joint"],v["branch_joint"],v["source_kept"],
                    v["preferred_kept"],v["alternate_kept"],len(v["kept"]),data[r["code"]]["text"]])
    return dict(phase="P451",source_run=RUN.name,totals=totals,rows=rows,checks=checks,controls=controls,
                overlap=overlap,extras=extras,agent_draft=True,independent_evaluation=False,applied=False)
