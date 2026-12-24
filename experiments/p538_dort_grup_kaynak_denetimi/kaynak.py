"""P538 · Kaynak ile öneriyi yalnız kapanmış karar izlerinde karşılaştır."""
from collections import Counter
import json
from .bag import BASE,PARTS,AXES
from .hazirla import require


def diagnose(a,row,key,part,notes):
    facts=row["facts38"]
    ctx=facts["context"]
    options=facts["options"]
    ref=[v for v in options if v["key"]==key]
    require(len(ref)==1 and AXES[PARTS.index(part)]==ref[0]["axis"] and row[BASE]!=[key],
            a+" kaynağın öneri geçmişi")
    v=ref[0]
    def match(k):
        return int(row[k]==[key])
    selected=match("ek38")
    changed=int(row[BASE]!=row["ek38"])
    note=notes.get(a,("","diğer odak",""))
    return dict(address=a,raw=row["raw"],branch=row["branch"],group=part,context=row["context"],
        review=note[1],agent_note=note[2],question=int(a in notes),reference=key,baseline=row[BASE][0],
        narrow=row["dar38"][0],joint=row["ek38"][0],wide=row["genis38"][0],
        before=match(BASE),tight=match("dar38"),selected=selected,broad=match("genis38"),
        changed=changed,fixed=selected,lost=0,wrong_again=changed-selected,
        axis=v["axis"],proposed=v["proposed"],level=v["level"],prior=facts["prior"],
        evidence=v["reason"],reason=row["rule38"]["ek38"]["reason"],
        stage=("eşleşti" if selected else "eşitlik" if v["level"]>=2 and row["rule38"]["ek38"]["tied"]
               and v["level"]==row["rule38"]["ek38"]["level"] else "rakip üstün" if v["level"]>=2
               else "önceki karar" if v["proposed"]>v["level"] else "geniş öneri" if v["level"] else "kanıt yetersiz"),
        governors=json.dumps(ctx["governs"],ensure_ascii=False),blocks=json.dumps(ctx["blockers"],ensure_ascii=False),
        head=json.dumps(ctx["linked_head"],ensure_ascii=False),distance=ctx["distance"])


def counts(rows,by="group"):
    require(Counter(r["group"] for r in rows)==dict(zip(PARTS,(16,91,124,79))) and
            sum(r["question"] for r in rows)==152 and not any(r["before"] for r in rows),
            "310 uyuşmazlık ve kaynak incelemesi")
    result=[]
    for g in PARTS if by=="group" else sorted({z[by] for z in rows}):
        part=[z for z in rows if z[by]==g]
        result.append(dict(group=g,n=len(part),**{k:sum(z[k] for z in part) for k in
                      ("question","before","tight","selected","broad","fixed","lost","changed","wrong_again")},
                      remaining=len(part)-sum(z["selected"] for z in part),
                      eligible=sum(z["level"]>=2 for z in part),
                      withheld=sum(z["level"]<z["proposed"] for z in part)))
    return result
