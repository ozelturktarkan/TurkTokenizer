"""Yalnız P558'in kapanmış dokuz dosyasından eksik sonuç ve raporu kur."""
from collections import Counter
from experiments.p543_kontrollu_a3.dosya import read,table,save,digest,require,atomic
from .hazirla import HERE,FLAGS,OUTPUTS,prev,arch,ROLES


def resume(out,tag,info):
    src=HERE/"runs"/info["run"]
    prior=info["preparation"]
    require(src!=out and src.parent==HERE/"runs" and info["resume"]=="report_only" and
            not (src/"receipt.json").exists() and read(src/"run.json")["preparation"]==prior,
            "P558 ilk koşu")
    for name in OUTPUTS:
        if name in ("sonuclar.json","SONUC.md"):
            continue
        require(digest(src/name)==info["files"][name],name)
        if name!="egitim_taslagi.json":
            atomic(out/name,(src/name).read_bytes())
    draft=read(src/"egitim_taslagi.json")
    plan=read(HERE/"plan.json")
    require(draft["preparation"]==prior and draft["components"]==plan["components"] and
            all(digest(out/k)==v for k,v in draft["files"].items()),"İlk taslak")
    provenance=dict(run=src.name,preparation=prior,reused_files=9,scan_repeated=False)
    draft.update(preparation=tag,recovery=provenance)
    save(out/"egitim_taslagi.json",draft)
    def numeric(name,text):
        return [{k:(v if k in text else int(v)) for k,v in row.items()} for row in table(out/name)]
    rows=numeric("roller.tsv",{"role"})
    inner=numeric("ic_referans.tsv",{"role","group"})
    controls=table(out/"korumalar.tsv")
    require(len(rows)==5 and {r["role"] for r in rows}==set(ROLES) and
            len(inner)==15 and len(controls)==len({w["address"] for w in controls}),"Kaydedilmiş roller")
    totals=Counter()
    for r in rows:
        role=r["role"]
        original=plan["roles"][role]
        require(all(r[k]==original[k] for k in original.keys() & r.keys()),role)
        totals.update({k:v for k,v in original.items() if k!="role"})
        for k in ("reserved_sentences","protected_examples","draft_fit","draft_rows"):
            totals[k]+=r[k]
        if role in arch.ROLES:
            require(r["gate_pool"]==draft["a2"]["pools"][role] and
                    r["gate_pool"]+r["gate_regression"]+r["gate_unknown"]==r["eligible"],role+" A2")
            totals["stage_"+role]=r["gate_pool"]
            totals["stage_regression"]+=r["gate_regression"]
            totals["stage_unknown"]+=r["gate_unknown"]
        else:
            totals["stage_unused"]+=r["eligible"]
    totals["helper"]=draft["a3"]["helper_draft"]
    require(totals["draft_fit"]==draft["a3"]["natural"] and totals["draft_rows"]==draft["a3"]["candidate_rows"]
            and totals["eligible"]==295907 and totals["examples"]==210096,"P558 kapsamı")
    ready=all(draft["a2"]["pools"].values()) and totals["draft_fit"]>0
    return dict(phase="P558",preparation=tag,components=draft["components"],roles=rows,
                counts=dict(totals),protected=len(controls),blocked_sentences=totals["reserved_sentences"],
                inner=inner,nonempty_pools=ready,replay=read(prev.HERE/"kosu_incelemesi.json")["replay"],
                recovery=provenance,**FLAGS)
