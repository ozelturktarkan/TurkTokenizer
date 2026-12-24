"""Kaynak ve inceleme grubu, yalnız kararlar diske yazıldıktan sonra okunur."""
from collections import Counter
import json
from .bag import BASE, WIDE, OLD, PARTS
from .hazirla import require


def diagnose(a,row,key,part,notes):
    title=notes[a]
    require(title["review_group"]==part and key in row["candidates"],a+" odak ve aday")
    def hit(k):
        return int(row[k]==[key])
    before=hit(BASE)
    joint=hit("ek39")
    facts=row["facts39"]
    option=next(iter(facts["options"]),{})
    require((hit(OLD),before,hit(WIDE))==((0,1,1),(1,0,0),(0,0,1),(1,1,0))[PARTS.index(part)],
            a+" önceki seçimler")
    return dict(address=a,raw=row["raw"],branch=row["branch"],group=part,context=row["context"],
        role=title["review_role38"],note=title["review_note38"],reference=key,
        old=row[OLD][0],baseline=row[BASE][0],wide38=row[WIDE][0],joint=row["ek39"][0],
        previous=hit(OLD),before=before,wide=hit(WIDE),tight=hit("dar39"),selected=joint,
        broad=hit("genis39"),alternative=hit("ihtiyat39"),
        changed=int(row[BASE]!=row["ek39"]),fixed=int(joint>before),lost=int(before>joint),
        axis=option.get("axis",""),level=option.get("level",""),shadow=int(option.get("shadow",False)),
        evidence=option.get("reason",facts["status"]),reason=row["rule39"]["ek39"]["reason"],
        witnesses=json.dumps(facts["context"],ensure_ascii=False,separators=(",",":")),
        disagreement=" | ".join(row["signals39"]))


def counts(rows):
    require(Counter(r["group"] for r in rows)==dict(zip(PARTS,(31,2,15,11))) and
            sum(r["before"] for r in rows)==42 and sum(r["wide"] for r in rows)==46 and
            sum(r["previous"] for r in rows)==13,"59 önceki karar")
    result=[]
    for g in PARTS:
        part=[z for z in rows if z["group"]==g]
        result.append(dict(group=g,n=len(part),**{k:sum(z[k] for z in part) for k in
                      ("previous","before","wide","tight","selected","broad","alternative","fixed","lost","changed")}))
    return result
