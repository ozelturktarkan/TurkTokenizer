"""Kapanan izlerden kaynak rolü, ek yolu ve pencere tekrarlarını ayır."""
from collections import defaultdict
from experiments.p521_dort_dal_uyumu.bag import parse
from experiments.p521_dort_dal_uyumu.olcum import pack
from .bag import MODES, BASE, reading, ADJ
from .hazirla import require, PARTS


def difference(key,target):
    if key==target:
        return "aynı"
    v,w=parse([key,target])
    if v.lemma!=w.lemma or v.pos!=w.pos:
        return "kök veya başlangıç türü"
    if v.tags==w.tags:
        return "aynı ek adları, farklı tür"
    return "ek dizisi"


def diagnose(a,r,key,part):
    require(key in r["candidates"],a+" kaynak adayı")
    f=r["facts41"]
    ctx=f["context"]
    before,trial,chosen=r[BASE][0],r["ek40"][0],r["ek41"][0]
    source=reading(parse([key])[0])
    return dict(address=a,raw=r["raw"],context=r["context"],group=part or "karşılaştırma",
        baseline=before,trial=trial,selected=chosen,reference=key,before=f["before"],
        trial_role=f["trial"],selected_role=reading(parse([chosen])[0]),source_role=source,
        base_difference=difference(before,key),trial_difference=difference(trial,key),
        selected_difference=difference(chosen,key),decision_difference=difference(before,trial),
        same_role_derivation=int(f["before"]==source==ADJ and difference(before,key)=="kök veya başlangıç türü"),
        level=f["level"],reason=f["reason"],old_reason=r["rule40"]["ek40"]["reason"],
        **{k+"_hit":int(r[k]==[key]) for k in MODES},
        **{name:int(ctx[name]) for name in ("mixed_first","ambiguous_predicate","plural_aor","indirect",
                "pronoun_head","relational_head","verb_first","anchored")},
        old_signal=r["rule40"][BASE]["signal"],old_tier=r["rule40"][BASE]["tier"],
        proof=pack(ctx),paths=pack(r["candidates"]))


def windows(rows):
    # Çakışan pencereleri sıra bağımsız kesirli say. İlk satırı temsilci seçme.
    blocks=defaultdict(list)
    for row in rows:
        blocks[row["context"]].append(row)
    result=[]
    for text,items in blocks.items():
        result.append(dict(context=text,n=len(items),addresses=pack([b["address"] for b in items]),
                    groups=pack(sorted({b["group"] for b in items})),references=len({b["reference"] for b in items}),
                    **{m:sum(b[m+"_hit"] for b in items)/len(items) for m in MODES}))
    return result


def signals(rows):
    """Eski P540 uyarılarını dondur. Kapsam maliyetini aynı adreslerde ölç."""
    result=[]
    for group,part in [("puanlı gelecek",rows),("odak",[b for b in rows if b["group"] in PARTS]),
                       ("karşılaştırma",[b for b in rows if b["group"] not in PARTS])]:
        for k in MODES:
            for cut in (4,3,2,1):
                keep=[b for b in part if b["old_tier"]<cut]
                hold=[b for b in part if b["old_tier"]>=cut]
                right=sum(b[k+"_hit"] for b in keep)
                hit=sum(b[k+"_hit"] for b in hold)
                result.append(dict(scope=group,mode=k,min_tier=cut,n=len(part),kept=len(keep),
                    correct=right,wrong=len(keep)-right,held_correct=hit,held_wrong=len(hold)-hit,
                    held_new=sum(b[k+"_hit"] and not b[BASE+"_hit"] for b in hold),
                    protected_kept=sum(b[BASE+"_hit"] and b[k+"_hit"] for b in keep),
                    coverage_pct=round(100*len(keep)/len(part),4),
                    agreement_pct=round(100*right/len(keep),4) if keep else None,
                    fixed_pct=round(100*right/len(part),4)))
    return result
