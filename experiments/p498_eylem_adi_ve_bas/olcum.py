"""Kaynak çiftlerinin tamamı yalnız izler kaydedildikten sonra açılır."""
from experiments.p497_ortak_dal_denetimi.olcum import summarize as panel
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import RUN,REFERENCE,lines,read,require
from .bag import views
from .dosya import save
from .izler import specifications

MODES=("eylem","ucuncu","birlikte","kesisim")


def summarize(out,checks):
    # Aynı P496 paneli ve aynı kesişim yordamı. Eski dosyalara yazmaz.
    result=panel(out,checks)
    result.update(phase="P498",source_run=RUN.name)
    totals=result["totals"]
    cmp=result["comparison"]
    previous=read(RUN/"result.json")
    old={v["position"]:v for v in previous["rows"] if v["split"]=="TRAIN"}
    now={v["position"]:v for v in result["rows"] if v["split"]=="TRAIN"}
    refs=read(REFERENCE)["items"]
    require(set(now)==set(old) and len(refs)==5,"Adres envanteri")
    specs=specifications()
    report=[]
    detail_rows=[]
    k08=[]
    for r in lines(out/"izler.jsonl"):
        if "K08.2" not in r["branches"]:
            continue
        pos=r["position"]
        d=r.get("detail")
        k08.append([pos,r["raw"],r["package"],r["state"],len(r["branches"]["K08.2"]),
                    len(d["plain"]) if d else 0,len(r["paths"]),len(now[pos]["paths"])])
        if not d:
            continue
        ref=refs[pos]
        require(r["raw"]==ref["raw"] and ref["source_available"],pos)
        source=(ref["source"],ref["anchor_source"])
        same=d["anchor"]==ref["anchor"] and d["head"]==ref["anchor_raw"]
        subsets=views(d,now[pos]["paths"],specs)
        scores={}
        for mode,pairs in subsets.items():
            scores[mode]=dict(targets=len({k for k,h in pairs}),heads=len({h for k,h in pairs}),
                              pairs=len(pairs),match=bool(same and source in pairs))
        own=set(subsets["birlikte"])
        cross={ (k,h) for k,_ in own for _,h in own }-own
        kept=set(subsets["kesisim"])
        outside=sorted({k for k,h in own}-{k for k,h in kept})
        for kind,owner,k,anchor,h in d["pairs"]:
            detail_rows.append([pos,kind,owner,k,anchor,h,owner==pos and same and (k,h)==source,
                                owner==pos and (k,h) in kept])
        report.append(dict(position=pos,raw=r["raw"],anchor=d["anchor"],head=d["head"],
                  before=old[pos]["state"],after=now[pos]["state"],issues=d["issues"],peer=d["peer"],
                  scope_open=d["scope_open"],risks=d["risks"],scores=scores,not_shared=outside,
                  same_head=same,avoided=len(cross),source_before=ref["source"] in old[pos]["paths"],
                  source_after=ref["source"] in now[pos]["paths"]))
    require({x["position"]for x in report}==set(refs),"Beş öbek")
    counts={m:{k:sum(v["scores"][m][k] for v in report) for k in ("match","pairs","targets","heads")}
            for m in MODES}
    t=dict(focus=len(report),traces=len(k08),positions=len({r[0] for r in k08}),modes=counts,
        source_before=sum(v["source_before"] for v in report),source_after=sum(v["source_after"] for v in report),
        source_lost=sum(v["source_before"] and not v["source_after"] for v in report),
        recovered=sum(v["before"]=="iz uyuşmazlığı" and bool(now[v["position"]]["paths"]) for v in report),
        blocked=sum(bool(v["issues"]) for v in report),scope_open=sum(v["scope_open"] for v in report),
        avoided=sum(v["avoided"] for v in report),not_shared=sum(len(v["not_shared"]) for v in report),
        rows_with_peers=len(detail_rows),other_unchanged=sum(now[k]==old[k] for k in now if k not in refs),
        changed_links=sum(a!=b for a,b in zip(cmp["pairs"],previous["comparison"]["pairs"])))
    totals["reading"]=t
    cmp["readings"]=report
    save(out/"karsilastirma.json",cmp)
    tsv(out/"okumalar.tsv",["adres","yazım","baş","P497","P498","eylem_çifti","üçüncü_çifti",
        "birlikte_çifti","kesişim_çifti","kaynak_eylem","kaynak_üçüncü","kaynak_birlikte","kaynak_kesişim",
        "önlenen_çapraz","kesişim_dışı","açık_kapsam","eş","riskler","uyarılar"],
        [[v["position"],v["raw"],v["head"],v["before"],v["after"],
          *(v["scores"][m]["pairs"] for m in MODES),*(v["scores"][m]["match"] for m in MODES),
          v["avoided"],v["not_shared"],v["scope_open"],v["peer"],v["risks"],v["issues"]] for v in report])
    tsv(out/"ciftler.tsv",["hedef","okuma","sol_adres","sol_yol","sağ_adres","sağ_yol","kaynak_çifti","kesişim"],detail_rows)
    tsv(out/"k08.tsv",["adres","yazım","paket","durum","eylem","eksiz","öneri","ortak"],k08)
    return result
