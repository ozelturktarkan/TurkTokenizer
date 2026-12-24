"""Kapanmış kararları kaynakla karşılaştırır. Hiçbir bilgi seçime geri iletilmez."""
from collections import Counter
from .bag import BASE, PARTS, PART_BY_AXIS, pools, axis
from .hazirla import require


def diagnose(address,row,key,part):
    old,weak,allowed=pools(row)
    kind=axis(key,row["branch"],old,weak)
    require(key in allowed and key not in row[BASE] and PART_BY_AXIS[kind]==part,
            address+" kaynak yolu ve grup")
    found=[z for z in row["facts36"]["options"] if z["key"]==key]
    require(len(found)<=1 and all(z["axis"]==kind for z in found),address+" öneri")
    z=found[0] if found else {}
    level=z.get("level",0)
    selected=row["ek36"]==[key]
    require(not selected or level>0,address+" seçim")
    stage=("eşleşti" if selected else "seçimde elendi" if level else
           "yalnız inceleme" if found else "öneri dışında")
    return dict(address=address,raw=row["raw"],branch=row["branch"],group=part,axis=kind,
                context=row["context"],reference=key,prior=row[BASE][0],in_candidates=1,permitted=1,
                proposed=int(bool(found)),eligible=int(level>0),level=level,stage=stage,
                evidence=z.get("reason","Uygun öneri kuralı yok"),single=int(row[kind]==[key]),
                narrow=int(row["dar36"]==[key]),selected=int(selected),choice=row["ek36"][0],
                reason=row["rule36"]["ek36"]["reason"])


def counts(rows):
    require(Counter(r["group"] for r in rows)==dict(zip(PARTS,(37,93,139,94))),"363 yol")
    return [dict(group=g,n=len(items),**{k:sum(v[k] for v in items)
               for k in ("proposed","eligible","single","narrow","selected")})
            for g in PARTS for items in [[v for v in rows if v["group"]==g]]]
