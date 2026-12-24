"""Önceden kaydedilen işaretleri ölç. Hiçbir seçim veya BPE kapısı burada değiştirilmez."""
from collections import Counter
import json
from experiments.p520_yinelemeli_denetim.olcum import GAP
from .bag import MODES, BASE, POLICIES
from .hazirla import PARTS, require


def pct(x,y):
    return round(100*x/y,4) if y else None


def held(tier,policy):
    return policy!=POLICIES[0] and tier>=4-POLICIES.index(policy)


def evaluate(rows):
    scopes=("ana","K16.2","odak","çok aday","tek aday",*PARTS)
    counts={(scope,m,p):Counter() for scope in scopes for m in MODES for p in POLICIES}
    risks={}
    tickets=[]
    for row in rows:
        rules=json.loads(row["rule40"])
        use=["ana"]
        if row["branch"]=="K16.2":
            use.append("K16.2")
        if row["comparison"]:
            use.extend(("odak",row["comparison"]))
        base=row[BASE+"_state"]
        if base in ("doğru","yanlış"):
            use.append("çok aday" if row["status"]=="multiple" else "tek aday")
        for mode in MODES:
            gate=rules.get(mode,{})
            tier=gate.get("tier",0)
            value=row[mode+"_state"]
            hit=value=="doğru"
            miss=value=="yanlış"
            gap=value=="ölçülemedi"
            if gate:
                require(hit or miss or gap,row["address"])
                risk=risks.setdefault((mode,gate["signal"],gate["role"]),Counter())
                risk.update(n=1,correct=int(hit),wrong=int(miss),unscored=int(gap),
                            fixed=int(hit and base=="yanlış"),lost=int(miss and base=="doğru"))
            if tier:
                tickets.append(dict(address=row["address"],raw=row["raw"],context=row["context"],
                    group=row["comparison"] or "aday eksiği",mode=mode,tier=tier,signal=gate["signal"],
                    policies=" | ".join(p for p in POLICIES if held(tier,p)),baseline=base,state=value,
                    choice=row[mode],gold=row["gold"],protected=int(base=="doğru")))
            for policy in POLICIES:
                hold=held(tier,policy)
                cat=("correct" if hit else "wrong" if miss else "gap" if gap and row["status"] in GAP
                     else "unknown" if gap else {"çoklu":"multi","çelişki":"clash","sessiz":"silent"}[value])
                for scope in use:
                    c=counts[scope,mode,policy]
                    c[("held_" if hold else "")+cat]+=1
                    c["n"]+=1
                    c["baseline_hits"]+=int(base=="doğru")
                    c["protected_kept"]+=int(base=="doğru" and hit and not hold)
                    c["fixed_kept"]+=int(base=="yanlış" and hit and not hold)
                    c["new_wrong_kept"]+=int(base=="doğru" and miss and not hold)
                    c["protected_held"]+=int(base=="doğru" and hold)
                    c["fixed_held"]+=int(base=="yanlış" and hit and hold)
    scenarios=[]
    for (scope,m,p),c in counts.items():
        kept=c["correct"]+c["wrong"]
        scored=kept+c["held_correct"]+c["held_wrong"]
        total_held=c["held_correct"]+c["held_wrong"]+c["held_gap"]+c["held_unknown"]
        require(kept+total_held+sum(c[x] for x in ("gap","unknown","multi","clash","silent"))==c["n"]
                and c["protected_kept"]+c["fixed_kept"]==c["correct"]
                and c["baseline_hits"]==c["protected_kept"]+c["new_wrong_kept"]+c["protected_held"],m+" "+scope)
        cols=("n correct wrong held_correct held_wrong gap unknown held_gap held_unknown multi clash silent "
              "baseline_hits protected_kept fixed_kept new_wrong_kept protected_held fixed_held").split()
        scenarios.append(dict(scope=scope,mode=m,policy=p,scored=scored,kept_scored=kept,held=total_held,
            **{k:c[k] for k in cols},agreement_pct=pct(c["correct"],kept),coverage_pct=pct(kept,scored),
            raw_correct_pct=pct(c["correct"],scored),held_mismatch_pct=pct(c["held_wrong"],scored-kept),
            wrong_capture_pct=pct(c["held_wrong"],c["held_wrong"]+c["wrong"])))
    bins=[dict(mode=m,signal=s,role=k,**dict(c)) for (m,s,k),c in sorted(risks.items())]
    return scenarios,tickets,bins
