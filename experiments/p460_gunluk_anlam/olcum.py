"""Kararlar kapandıktan sonra 11 + 8 konumu ve P459 kayıtlarını karşılaştır."""
from collections import Counter
import csv
from .anlam import MODES,LOG,MEASURE,WAIT,OUT,FREQ
from .hazirla import HERE,RUN,PREV,lines,read,write,require


def aggregate(rows):
    result={}
    for mode in MODES:
        counts=Counter(r["stages"][mode]["sense"] for r in rows)
        result[mode]={sense:counts[sense] for sense in (LOG,MEASURE,FREQ,WAIT,OUT)}
        require(sum(result[mode].values())==len(rows),mode)
    return result


def table(rows):
    yield ["grup","baş_adresi","sol_adresi","sol","baş","sayı_bağlamı","P459_ortak","P459_geniş",
           *MODES,"ortak_gerekçe","kararı_değiştiren_cümleler","sıklık","koşut_ad","sayılan_ad",
           "farklı_hâl","karşıt_sayı","eşgüdüm","işlem"]
    for r in rows:
        p=r["pair"]
        yield [r["group"],p["position"],p["left"],r["left_raw"],r["raw"],p["quantity"],
               r["prior_common"],r["prior_wide"],*(r["stages"][m]["sense"] for m in MODES),
               r["stages"]["ortak"]["reason"]," ".join(r["changed"]),
               *(" ".join(r["evidence"][k]) for k in ("siklik","kosut_ad","sayilan_ad","farkli_hal","karsit_sayi")),
               p["parallel"],p["action"]]


def summarize(out,checks):
    target=read(HERE/"hedefler.json")
    prior={t["position"]:t for t in lines(RUN/"izler.jsonl")}
    review=read(PREV/"kosu_incelemesi.json")
    side=read(RUN/"kontroller.json")
    data=list(lines(out/"izler.jsonl"))
    ts={t["position"]:t for t in data}
    require(len(ts)==len(data)==len(prior)==1220 and ts.keys()==prior.keys(),"İzler")
    for k,t in ts.items():
        old=prior[k]
        require(t["kept"]==old["kept"] and t["scope"]==old["scope"] and t["outer"]==old["outer"]
                and t["prior_common"]==old["common"] and not t["applied"] and not old["applied"],k)
    require({k for k,t in ts.items() if t["assessment"]}==set(target["items"]),"19 konum")
    rows=[]
    for k,q in target["items"].items():
        a=ts[k]["assessment"]
        l=q["left"]
        require(a["pair"]["left"]==l and q["source"] in ts[k]["kept"] and q["left_source"] in ts[l]["kept"],k)
        old=prior[k]["modes"]
        rows.append(dict(position=k,group=q["group"],raw=q["raw"],left_raw=q["left_raw"],
                         prior_common=old["ortak"]["branch"],prior_wide=old["genis"]["branch"],
                         prior_sensitive=review["position_inventory"][k]["sensitivity"],
                         **a))
    events={k:t["context"] for k,t in ts.items() if t["context"]}
    probes=target["evidence_groups"]
    counted=[probes["quantified"][0]]
    probes_by_kind={FREQ:probes["frequency"],"kosut_ad":probes["nominal_parallel"],"sayilan_ad":counted}
    observed={kind:{key:events.get(key,{}).get("kind") for key in group} for kind,group in probes_by_kind.items()}
    group_ids={"ana":target["focus"],"karsilastirma":target["comparison"],
               "onceki_ortak":target["keep_common"],"onceki_ek":target["wide_added"],"onceki_acik":target["open_wide"]}
    groups={name:aggregate([r for r in rows if r["position"] in ids]) for name,ids in group_ids.items()}
    focus={r["position"]:r for r in rows if r["group"]=="ana"}
    require(len(focus)==11 and len(rows)==19 and set(focus)==set(target["focus"]),"Ana grup")
    effects={m:sorted(k for k,r in focus.items() if r["stages"][m]["sense"]!=r["stages"]["ortak"]["sense"])
             for m in MODES if m!="ortak"}
    changes={k:r["changed"] for k,r in focus.items() if r["changed"]}
    prior_sensitivity={m:sorted(set(focus)&set(review["sensitive_positions"][m]))for m in ("ortak","genis")}
    prior_frequency={m:sorted(set(focus)&{k for a in probes["frequency"]
                         for k in review["support_by_sentence"][m].get(a.split("/")[0],[])})for m in ("ortak","genis")}
    links={sid:sorted(k for k,r in focus.items() if sid in r["changed"])
           for sid in target["related_texts"][0]}
    pair_mask={k:r["removed"]["kosut_haric"] for k,r in focus.items()}
    technical=sorted(k for k,r in focus.items() if r["stages"]["ortak"]["sense"]==LOG)
    stats=dict(groups=groups,affected=effects,changed=changes,paired_sids=links,paired_mask=pair_mask,
               prior_sensitive=prior_sensitivity,prior_frequency=prior_frequency,events=events,
               probes=observed,applied=False)
    require(all(v["physical"] and len(v["previous"])==3 and set(v["previous"])<=set(ts[k]["kept"])
                for k,v in side["numeric"].items()),"Sayı üçlüleri")
    controls=dict(prior=side,prior_rerun=False,kept=1220,checks=checks,applied=False,
                  preserved_common=target["keep_common"],prior_pairs=target["keep_pairs"],
                  prior_extra=target["wide_added"],prior_open=target["open_wide"])
    totals=dict(targets=19,main=11,comparison=8,records=84,traces=len(ts),
                technical=technical,main_stages=groups["ana"],other_stages=groups["karsilastirma"],
                sensitive=len(changes),prior_common=len(target["keep_common"]),
                protected_extras=len(side["extras"]),outer=sum(r["outer_ok"] for r in side["separate"]))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as handle:
        csv.writer(handle,delimiter="\t").writerows(table(rows))
    write(out/"kontroller.json",controls)
    write(out/"karsilastirma.json",stats)
    return dict(phase="P460",checks=checks,totals=totals,rows=rows,controls=controls,comparison=stats,
                agent_draft=True,independent_evaluation=False,semantic_gold=False,applied=False,
                training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
