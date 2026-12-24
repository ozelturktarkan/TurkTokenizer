"""İkinci geçiş. Önceki kararlar ve kaynaklar yalnız kapatılmış izlerle karşılaştırılır."""
import csv
import json
from .cozum import MODES
from .hazirla import HERE, LEDGER, RUN, SCOPE, focus, lines, read, require, subset, write


def compare(row,trace,baseline,source,note,others,group):
    obs=trace["trace"]
    heads={v["key"]:v for v in obs["heads"]}
    left,old=source
    require(old in heads and left in obs["owners"],"Kaynak yolları")
    ref=heads[old]
    case=note["case"]
    admissible=sorted(k for k,v in heads.items() if v["case"]==case)
    personal=obs["modes"]["person"]
    joint=[p for p in personal if p[1] in admissible]
    alternatives=[]
    for l,k in personal:
        h=heads[k]
        delta=[f for f in ("lemma","root","person","case") if h[f]!=ref[f]]
        # Kişi dışındaki bütün olayları ve geçiş türlerini de karşılaştır.
        def without_person(path):
            lemma,pos,events,end=json.loads(path)
            if len([a for a,_ in events if a.startswith("POSS_")])==1:
                events=[[("POSS" if a.startswith("POSS_") else a),b] for a,b in events]
            return [lemma,pos,events,end]
        alternatives.append(dict(pair=[l,k],delta=delta,case_match=k in admissible,
            person_only=l==left and delta==["person"] and without_person(old)==without_person(k)))
    i,j=row["i"],row["j"]
    tokens=[t["raw"] for t in row["tokens"]]
    return dict(addresses=row["addresses"],group=group,phrase=note["phrase"],
                sentence=" ".join(tokens),note=note,reference=source,ref_head=ref,
                source_person_match=ref["person"]==obs["owners"][left],
                source_case_match=old in admissible,p441=baseline["modes"]["form"],
                p441_match=personal==baseline["modes"]["form"],
                other_p424_heads=others,scope=obs["scope"],gaps=obs["gaps"],
                right=tokens[j+1:j+1+len(obs["following"])],following=obs["following"],
                parallel=obs["possible_acc_parallel"],modes=obs["modes"],alternatives=alternatives,
                counts=dict(nouns=len(heads),case=len(admissible),person=len(personal),joint=len(joint)),
                case_candidates=admissible,joint=joint,applied=False)


def totals(rows):
    out=dict(all=len(rows))
    for tag in ("review","control"):
        group=[r for r in rows if r["group"]==tag]
        out[tag]=dict(n=len(group),source_person=sum(r["source_person_match"] for r in group),
            source_case=sum(r["source_case_match"] for r in group),
            same_p441=sum(r["p441_match"] for r in group),
            person_only=sum(any(a["person_only"] for a in r["alternatives"]) for r in group),
            parallel=sum(r["parallel"] for r in group),
            case_reduces=sum(r["counts"]["case"]<r["counts"]["nouns"] for r in group),
            extra_case_reduces=sum(r["counts"]["joint"]<r["counts"]["person"] for r in group))
    out["modes"]={}
    for name in (*MODES,"joint"):
        def choices(r):
            return r["joint"] if name=="joint" else r["modes"][name]
        controls=[r for r in rows if r["group"]=="control"]
        review=[r for r in rows if r["group"]=="review"]
        out["modes"][name]=dict(held=sum(not choices(r) for r in rows),
            one=sum(len(choices(r))==1 for r in rows),many=sum(len(choices(r))>1 for r in rows),
            preserved=sum(r["reference"] in choices(r) for r in controls),
            conflicts=sum(bool(choices(r)) and r["reference"] not in choices(r) for r in review))
    return out


def summarize(out,checks):
    by_sid,changes=focus()
    raw=read(HERE/"girdiler.json")
    cards={r["address"]:r for r in read(HERE/"baglam_notlari.json")["items"]}
    base={tuple(r["addresses"]):r for r in read(RUN/"odak.json")["train"]}
    refs={r["address"]:r for r in subset(LEDGER,by_sid)}
    prior={r["sid"]:r for r in lines(SCOPE) if r["sid"] in by_sid}
    rows=[]
    for row,trace in zip(raw,lines(out/"izler.jsonl"),strict=True):
        ids=tuple(row["addresses"])
        sid=ids[0].split("/")[0]
        i,j=row["i"],row["j"]
        old=base[ids]
        pair=[refs[a]["gold_key"] for a in ids]
        require(trace["addresses"]==row["addresses"] and old["source"]==pair and
                old["signature"]==row["signature"]==trace["signature"],ids)
        alternatives=[dict(index=e["j"],raw=row["tokens"][e["j"]]["raw"],state=e["tk"],
                           reasons=e["reasons"]) for e in prior[sid]["edges"] if e["i"]==i and e["j"]!=j]
        rows.append(compare(row,trace,old,pair,cards[ids[1]],alternatives,
                            "review" if ids in changes else "control"))
    obj=dict(phase="P442",agent_draft=True,applied=False,automatic_acceptance=False,
             source_run=RUN.name,items=[r for r in rows if r["group"]=="review"])
    write(out/"oneriler.json",obj)
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t=csv.writer(f,delimiter="\t",lineterminator="\n")
        t.writerow(["Sol","Sağ","Grup","Öbek","Sınır","Ad yolları","Hâl varsayımı","Kişi",
                    "Kesişim","Kaynak kişi","Kaynak hâl","Beklenen hâl","P441 ile aynı",
                    "Yalnız kişi değişimi mümkün","Sağ kaynak anahtarı","Sağ adaylar","Bağlam notu","Cümle"])
        for r in rows:
            h=r["ref_head"]
            t.writerow([*r["addresses"],r["group"],r["phrase"],r["scope"],*r["counts"].values(),
                        h["person"],h["case"],r["note"]["case"],int(r["p441_match"]),
                        int(any(a["person_only"] for a in r["alternatives"])),h["key"],
                        " | ".join(p[1] for p in r["modes"]["person"]),r["note"]["note"],r["sentence"]])
    return dict(phase="P442",source_run=RUN.name,checks=checks,totals=totals(rows),rows=rows,
                independent_evaluation=False,agent_draft=True,applied=False)
