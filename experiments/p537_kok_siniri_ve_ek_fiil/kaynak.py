"""28 adresi yalnız izler kapandıktan sonra değerlendir."""
from collections import Counter
import json
from .bag import BASE,BROAD,PARTS
from .hazirla import require


def diagnose(a,row,key,part,scored):
    facts=row["facts37"]
    ctx=facts["context"]
    options=facts["options"]
    def match(k):
        return int(scored and row[k]==[key])
    require(not scored or key in row["candidates"],a+" puanlanabilir yol")
    return dict(address=a,raw=row["raw"],branch=row["branch"],group=part,context=row["context"],
        scored=int(scored),reference=key or "",baseline=row[BASE][0],wide=row[BROAD][0],
        narrow=row["dar37"][0],joint=row["ek37"][0],alternative=row["yorum37"][0],
        before=match(BASE),broad=match(BROAD),tight=match("dar37"),selected=match("ek37"),
        shadow=match("yorum37"),changed=int(row[BASE]!=row["ek37"]),
        fixed=int(match("ek37")>match(BASE)),lost=int(match("ek37")<match(BASE)),
        witness_count=len(ctx["witnesses"]),parallel=int(ctx["parallel"]),
        reason=row["rule37"]["ek37"]["reason"],
        evidence=json.dumps(options,ensure_ascii=False,separators=(",",":")))


def counts(rows):
    require(Counter(r["group"] for r in rows)==dict(zip(PARTS,(10,5,10,3))) and
            sum(r["scored"] for r in rows)==27 and sum(r["before"] for r in rows)==6 and
            sum(r["broad"] for r in rows)==17,"28 adres ve 27 puanlanabilir kaynak")
    result=[]
    for g in PARTS:
        part=[z for z in rows if z["group"]==g]
        result.append(dict(group=g,n=len(part),**{k:sum(z[k] for z in part) for k in
                      ("scored","before","broad","tight","selected","shadow","fixed","lost","changed")}))
    return result
