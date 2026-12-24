"""Bağ düzeyinde birleştirme, kontrol ayrımı ve döküm."""
import csv
import json
from collections import Counter
from .hazirla import HERE, P428, P429, STAGES, lines, read, require
from .kanit import index, identity, merge, stats, counts, LABELS


def save(path, obj):
    path.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())


def collect_controls(ids):
    a,b,c,d,e,f = [read(p/"kontroller.json") for p in STAGES]
    require(a==b=={k:v for k,v in c.items() if k!="regression"} and not a["rescored"]
            and d["inherited"]==c and e["inherited"]==d and f["inherited"]==e
            and a["reserved"]==ids["reserved"], "Kontrol zinciri")
    base = index(read(P428/"karsilastirma.json")["targets"])
    comp = [index(g) for g in (read(P429)["targets"],c["regression"],d["comparison"],
                               e["regression"],f["regression"])]
    require(all(x.keys()==base.keys() for x in comp) and
            list(base)==list(map(tuple,ids["regression"])), "29 kontrol")
    require(index(a["anchors"]).keys()<=index(a["carried"]).keys() and
            len(index(a["carried"]+a["source"]+list(base.values())))==143, "143 ilgeç bağı")
    controls = []
    for key,p in base.items():
        q,r,s,t,u = [x[key] for x in comp]
        identity(p,q)
        kept = [v for v in p["sites"] if v["kept"]["BAGLAM"]]
        require(p["states"]["BAGLAM"]==q["previous"] and p["words"]==q["words"]
                and kept==q["retained_sites"] and q["evidence"]==r["evidence"] and
                [[v["index"],v["kept"]["BAGLAM"]] for v in kept]==r["verbs"],"P428–P430")
        controls.append(merge(q,s,t,u,control=True))
    return dict(regression=controls,previous=a)


def clean(s):
    s = str(s).replace("\t"," ").replace("\r"," ").replace("\n"," ")
    return "'"+s if s.lstrip().startswith(("=","+","-","@")) else s


def scan(out,tick):
    ids = read(HERE/"adresler.json")
    controls = collect_controls(ids)
    save(out/"kontroller.json",controls)
    tick("P428’in yüklem izleri ve 29 kontrol doğrulandı")
    first,*rest = [index(lines(path/"baglar.jsonl")) for path in STAGES[2:]]
    require(len(first)==3532 and all(r.keys()==first.keys() for r in rest), "P430–P433 kapsamı")
    old = controls["previous"]
    excluded = set(sum(ids["reserved"].values(),[]))
    for case in (controls["regression"],old["source"],old["carried"],old["retained"]):
        require(not first.keys() & index(case).keys(),"Kontrol örtüşmesi")
    require(not excluded & {v for pair in first for v in pair}, "P417")
    alerts = []
    with (out/"baglar.jsonl").open("w",encoding="utf8",newline="\n") as f, \
         (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as g:
        t = csv.writer(g,delimiter="\t")
        t.writerow(["sol","baş","belge","imza","sıra_1","sıra_2","eski","tamlayan","tamlanan","bağlam",
                    "uygun","iyelik_adayı","rakip","uyarı","tür","karşı_kanıt","adıl_nesne","yerel_fiilimsi",
                    "geniş_fiilimsi","yerel_iyelik","uzak_iyelik","sol_rakip","yüklem_adayları","ma_emir","grup","gözlem"])
        for key,b in first.items():
            r = merge(b,*(x[key] for x in rest))
            if r["alert"]:
                alerts.append(r["addresses"])
            f.write(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n")
            v,m = r["verbal"],r["nominal"]["flags"]
            t.writerow([clean(w) for w in [*key,r["document"],r["signature"],*r["slot"],r["previous"],
                r["owner"],r["head"],r["context"],r["counter"]["eligible"],len(r["right"]["possessive"]),
                r["right"]["flags"]["ANY"],r["alert"],r["role"],r["counter"]["signal"]["joint"],bool(v["objects"]),
                v["flags"]["LOCAL"],v["flags"]["EXTENDED"],m["LOCAL"],m["LATER"],m["OWNER_ALT"],
                ", ".join(t["raw"] for t in r["finite"]), any(t["vn_imp"] for t in r["finite"]),
                r["group"],LABELS[r["group"]]]])
    require(alerts==ids["alerts"],"34 uyarı")


def profile(r):
    return {k:r[k] for k in ("addresses","signature","slot","group","context","finite")}


def summarize(out,checks):
    rows = list(lines(out/"baglar.jsonl"))
    controls = read(out/"kontroller.json")["regression"]
    alerts = [r for r in rows if r["alert"]]
    objects = [r for r in rows if r["verbal"]["objects"]]
    claim = [r for r in objects if r["verbal"]["flags"]["EXTENDED"]]
    extra = [r for r in claim if not r["alert"]]
    local = [r for r in rows if not r["alert"] and r["nominal"]["flags"]["LOCAL"]]
    require(not {r["signature"] for r in rows}&{r["signature"] for r in controls}, "İçerik örtüşmesi")
    seen = {}
    for r in rows:
        key = (r["signature"],*r["slot"])
        require(seen.setdefault(key,r["group"])==r["group"],"Tekrarlı bağda farklı gözlem")
    groups = {k:stats([r for r in rows if r["group"]==k]) for k in LABELS}
    detail = dict(alerts=list(map(profile,alerts)),pronouns=list(map(profile,objects)),
                  background_local=list(map(profile,local)),controls=list(map(profile,controls)))
    save(out/"karsilastirma.json",detail)
    return dict(phase="P434",agent_draft=True,applied=False,training_applied=False,independent_evaluation=False,
        totals=stats(rows),checks=checks,groups=groups,previous=dict(Counter(r["previous"] for r in rows)),
        nonordinal=sum(r["slot"]!=[r["i"],r["j"]] for r in rows),alerts=stats(alerts),
        eligible=sum(r["counter"]["eligible"] for r in rows),
        any_rival=sum(r["right"]["flags"]["ANY"] for r in rows),
        counter=sum(r["counter"]["signal"]["joint"] for r in alerts),
        objects=len(objects),extended=len(claim),predicate=sum(r["verbal"]["flags"]["PREDICATE"] for r in claim),
        extra=len(extra),extra_local=sum(r["verbal"]["flags"]["LOCAL"] for r in extra),
        single=sum(len(r["finite"])==1 for r in alerts if r["group"]=="verb_alt"),
        vn_imp=sum(any(t["vn_imp"] for t in r["finite"]) for r in alerts if r["group"]=="verb_alt"),
        controls=counts(controls),held=sum(r["previous"]=="defer" for r in controls),
        ctrl_alerts=sum(r["alert"] for r in controls),detail=detail)
