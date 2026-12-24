"""Etiketlerden bağımsız erteleme işaretlerinin maliyetini kapanmış izde say."""
from collections import Counter
import json
from experiments.p520_yinelemeli_denetim.olcum import GAP
from experiments.p521_dort_dal_uyumu.bag import FOUR
from .hazirla import require
from .bag import BASE

POLICIES=("P538","P539","yerel","geçmiş")
ADDRESS_COLS="address raw branch context status ek38 ek39 ek39_state signals39".split()


def ratio(n,d):
    return round(100*n/d,4) if d else None


def category(policy,flags,status,source_status):
    hold=(policy=="yerel" and "yeni karar ayrılığı" in flags) or (policy=="geçmiş" and bool(flags))
    if status in ("doğru","yanlış","ölçülemedi"):
        cat=("correct" if status=="doğru" else "wrong" if status=="yanlış"
             else "gap" if source_status in GAP else "unknown")
        return ("held_" if hold else "")+cat
    require(not flags,"Tek öneri dışında erteleme işareti")
    return {"çoklu":"multi","çelişki":"clash","sessiz":"silent"}[status]


def evaluate(rows):
    """Ana dallardaki tek öneriler sabit tutulur. Her satır tam bir kez sınıflanır."""
    sums={(scope,k):Counter() for scope in ("ana",*FOUR,"çok aday","tek aday") for k in POLICIES}
    for row in rows:
        flags=json.loads(row["signals39"])
        for k in POLICIES:
            c=sums["ana",k]
            d=sums[row["branch"],k]
            status=row[(BASE if k=="P538" else "ek39")+"_state"]
            name=category(k,flags,status,row["status"])
            c[name]+=1
            d[name]+=1
            if row["status"] in {"unique","multiple"} and status in {"doğru","yanlış"}:
                scope="tek aday" if row["status"]=="unique" else "çok aday"
                sums[scope,k][name]+=1
    result=[]
    for (scope,k),c in sums.items():
        n=sum(c.values())
        single=c["correct"]+c["wrong"]+c["gap"]+c["unknown"]
        kept=c["correct"]+c["wrong"]
        scored=kept+c["held_correct"]+c["held_wrong"]
        withheld=sum(c["held_"+t] for t in ("correct","wrong","gap","unknown"))
        require(single+withheld+c["multi"]+c["clash"]+c["silent"]==n,scope)
        if scope=="ana":
            require((n,scored,single+withheld,c["multi"],c["clash"])==(11613,7632,7669,3933,11),
                    k+" erteleme paydası")
        result.append(dict(scope=scope,policy=k,n=n,scored=scored,kept_scored=kept,
           correct=c["correct"],wrong=c["wrong"],gap=c["gap"],unknown=c["unknown"],
           held=withheld,held_correct=c["held_correct"],held_wrong=c["held_wrong"],
           held_gap=c["held_gap"],held_unknown=c["held_unknown"],
           multi=c["multi"],clash=c["clash"],silent=c["silent"],
           agreement_pct=ratio(c["correct"],kept),coverage_pct=ratio(kept,scored),
           raw_correct_pct=ratio(c["correct"],scored),retained_single_pct=ratio(single,n)))
    return result
