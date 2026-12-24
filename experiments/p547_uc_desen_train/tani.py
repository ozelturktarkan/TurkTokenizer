"""Koşutluk ve tekrar ipuçlarını geriye dönük açıkla. Kararı değiştirmez."""
from experiments.p546_ortak_baglam.baglam import SOFT,BOUND,CASES,lower,window
from .hazirla import FOCUS,require


def info(w):
    return dict(raw=w.raw,complete=w.complete,count=len(w.paths),
        cases=[t for t in CASES if w.has(t)],finite=w.finite(),
        dik=any(p.end=="NOUN" and p.chain[-3:]==(("PART_DIK","NOUN"),("POSS_3_PLUR","-"),
                ("CASE_ACC","-")) for p in w.paths))


def edge(ctx,u,side):
    items=[x for x in ctx.units if x.kind!="LAYOUT"]
    i=items.index(u)
    while 0<=i+side<len(items):
        i+=side
        if items[i].group!=u.group:
            return "korunan aralık ("+items[i].kind+")"
    return "cümle sonu" if side>0 else "cümle başı"


def cutoff(seq,visible,soft,end):
    if len(visible)==len(seq):
        return end
    x=seq[len(visible)]
    why=("eksik arama" if not x.complete else "öbek sınırı" if not soft and x.form in BOUND
         else "noktalama veya simge")
    return why+" · "+x.raw


def parallel(right,end):
    seq=window(right,True)
    if not seq:
        return cutoff(right,seq,True,end)
    if seq[0].form not in SOFT:
        return "İlk komşu koşutluk sınırı taşımıyor · "+seq[0].raw
    missing=[]
    for j,w in enumerate(seq[1:12],1):
        if w.form in SOFT:
            return "İkinci bağlaç veya ayraçta durdu · "+w.raw
        if info(w)["dik"]:
            preds=[t.raw for t in window(seq[j+1:j+4]) if t.finite()]
            if preds:
                return "Koşutluk bulundu · "+w.raw+" → "+preds[0]
            missing.append(w.raw)
    if missing:
        return "Yakın çekimli yüklem doğrulanmadı · "+", ".join(missing)
    return "Koşut aday bulunamadı · "+("12 birim sınırı" if len(seq)>=12 else cutoff(right,seq,True,end))


def repeated(raw,left,right,le,re):
    l,r=window(left),window(right)
    hit=next((i for i,w in enumerate(l[:9])if w.form==lower(raw)),None)
    if hit is None:
        return "Sol tekrar bulunamadı · "+("9 birim sınırı" if len(l)>=9 else cutoff(left,l,False,le))
    if not hit:
        return "İki tekrar arasında öbek yok"
    if len(r)<2:
        return "Sağ öbek çok kısa · "+cutoff(right,r,False,re)
    if not info(l[0])["cases"]:
        return "Soldaki son sözcüğün hâli doğrulanmadı · "+l[0].raw
    same=[]
    for j,t in enumerate(r[:8]):
        for tag in CASES:
            if l[0].has(tag) and t.has(tag):
                same.append(t.raw)
                if any(v.finite()for v in r[j+1:]):
                    return "İki öbek ve yüklem doğrulandı · "+tag
    if same:
        return "Eş hâl var, ardından çekimli yüklem doğrulanmadı · "+", ".join(same)
    return "Sağ öbekte eş hâl doğrulanmadı · "+("8 birim sınırı" if len(r)>=8 else cutoff(right,r,False,re))


def describe(raw,left,right,d,ctx,u):
    tests={item["rule"]for item in d["links"]}
    if not tests.intersection(("B","D")):
        return {}
    le="10 birim sınırı" if len(left)==10 else edge(ctx,u,-1)
    re="15 birim sınırı" if len(right)==15 else edge(ctx,u,1)
    return dict(left=[info(w)for w in left],right=[info(w)for w in right],
        left_edge=le,right_edge=re,parallel=parallel(right,re),repeated=repeated(raw,left,right,le,re),
        observed=d["facts"],full_proposal=d["proposal"],full_links=d["links"])


def focus_rows(records,rows):
    focus={}
    by={w["address"]:w for w in rows}
    for k in FOCUS:
        w=by[k]
        diag=records[k]["diagnostic"]
        require(diag and diag["observed"]==records[k]["decision"]["facts"],k+" tanı")
        field="repeated" if w["raw"]=="ister" else "parallel"
        focus[k]=dict(raw=w["raw"],context=w["context"],P185=w["P185"],P546=w["P546"],P547=w["P547"],
                      reference=w["reference"],finding=diag[field],trace=diag)
    return focus


def markdown(focus):
    lines=["# P547 · Üç açık bağlam","",
           "P546’nın koşutluk ve bağlaç incelemeleri tanı için izlendi. P547’nin üç desenine eklenmedi.",
           "Komşular hedeften dışarı doğru sıralı. Bir komşuda aday bulunması, o adayın seçildiğini göstermiyor.",""]
    for k,t in focus.items():
        v=t["trace"]
        lines+=[f"## {t['raw']}","",t["context"],"",t["finding"],"",
            "| Yön | Sözcük | Aday | Arama tam | Hâl | -DIK ve çoğul iyelik ve belirtme | Çekimli fiil |",
            "|---|---|---:|---|---|---|---|"]
        for side,name in [("left","Sol"),("right","Sağ")]:
            for w in v[side]:
                yn=lambda x:"evet" if x else "hayır"
                values=[name,w["raw"].replace("|","/"),str(w["count"]),yn(w["complete"]),
                        ", ".join(w["cases"]) or "—",yn(w["dik"]),yn(w["finite"])]
                lines.append("| "+" | ".join(values)+" |")
        lines+=["","Sol uç · "+v["left_edge"],"","Sağ uç · "+v["right_edge"],""]
        for name in ("P185","P546","P547","reference"):
            lines.append("- "+("Kaynak" if name=="reference" else name)+" · `"+t[name]+"`")
        lines+=["","Adres · "+k,""]
    return "\n".join(lines)
