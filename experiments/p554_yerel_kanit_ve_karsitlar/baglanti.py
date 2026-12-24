"""Kapanan kararlar için P553 karşılaştırması ve ayrı karşıt grupları."""
import json
from experiments.p543_kontrollu_a3.dosya import export
from experiments.p552_takdirde_bag_ve_tur.baglanti import evaluate as measure,counts,type_counts
from .hazirla import PREV,RUN,LEDGER,NATURAL,read,table,stream,require


def classify(out,data):
    prev={w["address"]:w for w in table(RUN/"takdirde_21.tsv")}
    old={w["address"]:w for w in table(RUN/"tur_18.tsv")}
    saved=set(read(PREV/"kosu_incelemesi.json")["recovered_by_arm"]["retry"])
    all_d={**data["train"],**data["added"]}
    rows=[]
    for w in table(out/"takdirde_21.tsv"):
        k=w["address"]
        d=all_d[k]
        p=prev[k]
        b=d.get("retry")
        v=d["proof"]
        gold=w["gold"]
        group="önceki üç" if not b else "koruma" if k in saved else "hedef" if p["outer_ref"] else "eksilti"
        require(p["selected"]==d["base"] and p["gold"]==gold and p["outer_address"]==w["prior_address"]
                and w["prior_path"]==p["outer_path"] and w["selected"]==d["selected"],k+" P553 seçimi")
        if b:
            require(b["base"]==old[k]["retry"] and b["first"]==old[k]["later"]
                 and b["proof"]==v and b["extra"]==d["extra"],k+" iki başlangıç")
        trace=d["scope"] or {}
        rows.append(dict(address=k,group=group,phrase=w["phrase"],context=w["context"],
                  local=w["local_raw"],local_address=w["local_address"],local_path=w["local_path"],
                  predicate=w["outer_raw"],outer_address=w["outer_address"],outer_path=w["outer_path"],
                  abstained=w["abstained"],rule=v["rule"],reason=v["why"] if not d["extra"] else d["decision_note"],
                  extra=str(d["extra"]),root_count=str(len(v["roots"])),roots=" / ".join(v["roots"]),
                  direct=str(len(v["simple"])),objects=str(len(v["objects"])),
                  unavailable=" / ".join(d["neighbors"][i-1]for i in v["unknown"]),
                  previous=p["selected"],first=d["first"],selected=d["selected"],gold=gold,
                  historical=b["first"] if b else "",prior_retry=b["base"] if b else "",
                  retry=b["selected"] if b else "",link_unchanged=str(trace==d["previous_scope"])))
    return rows


def probe_rows(data,reference):
    rows=[]
    for code,r in data["probes"].items():
        if code==NATURAL:
            require(r["adj"]==reference,"Doğal karşıtın kaynak yolu")
        s=r["scope"] or {}
        rows.append(dict(code=code,group=r["group"],raw=r["raw"],context=r["context"],edit=r["edit"],
          initial_adj=r["adj"],prior=r["previous"],selected=r["selected"],initial_noun=r["noun"],
          prior_noun=r["noun_previous"],selected_noun=r["noun_selected"],additional=str(r["extra"]),
          rule=r["rule"],reason=r["why"],local=str(s.get("local",0)),outer=str(s.get("outer",0)),
          source=reference if code==NATURAL else "",kept=str(r["adj"]==r["selected"])))
    return rows


def adj_rows(out):
    rows=[]
    for label,name,ref,prior,new in (("TRAIN","kontrol_146.tsv","gold","P553","selected"),
                                    ("panel","panel_515.tsv","reference","P553","proposal")):
        for w in table(out/name):
            g=w[ref]
            if w[prior]!=g or (label=="panel" and w["before"]!="True"):
                continue
            if json.loads(g)[-1]!="ADJ" or "PART_DIK" not in g:
                continue
            ok=w[new]==g if label=="TRAIN" else w["preserved"]==w["cold_preserved"]=="True"
            rows.append(dict(address=w["address"],group=w.get("panel",label),raw=w["raw"],gold=g,
                         previous=w[prior],selected=w[new],rebuilt=w.get("cold",""),kept=str(ok)))
    return rows


def stats(rows,probes,adj):
    def subset(g):
        return [r for r in rows if r["group"]==g]
    target,guard,ellipsis=subset("hedef"),subset("koruma"),subset("eksilti")
    require(len(target)==2 and len(guard)==15 and len(ellipsis)==1 and len(subset("önceki üç"))==3,
            "2 + 15 + 1 + 3")
    ell=ellipsis[0]
    extra=[w for w in rows if w["retry"]]
    dashed=next(w for w in rows if w["phrase"]=="istedikleri takdirde")
    def group_count(group):
        return dict(n=len(group),kept=sum(v["kept"]=="True" for v in group))
    return dict(target_hits=sum(w["retry"]==w["gold"]for w in target),
       first_kept=sum(w["selected"]==w["gold"]for w in extra),
       saved=sum(w["retry"]==w["prior_retry"]==w["gold"]for w in guard),
       gained=[w["address"] for w in extra if w["retry"]==w["gold"]!=w["prior_retry"]],
       lost=[w["address"]for w in extra if w["prior_retry"]==w["gold"]!=w["retry"]],
       unresolved=[w["address"]for w in extra if w["retry"]!=w["gold"]],
       ellipsis_held=ell["abstained"]=="True" and not ell["predicate"] and ell["retry"]==ell["prior_retry"],
       ellipsis_recovered=ell["retry"]==ell["gold"],
       protected_adj=dashed["selected"]==dashed["previous"]==dashed["gold"] and json.loads(dashed["gold"])[-1]=="ADJ",
       same_trace=sum(w["link_unchanged"]=="True"for w in rows),
       adj={g:group_count([w for w in adj if w["group"]==g])for g in ("TRAIN","DEV","P225")},
       probes={g:group_count([w for w in probes if w["group"]==g])for g in ("TRAIN","tasarım","kanıt çıkarımı")},
       probe_switches=[v["code"] for v in probes if v["kept"]!="True"],
       new_probe_switches=[v["code"]for v in probes if v["additional"]=="True" and v["kept"]!="True"],
       probe_changes=[v["code"]for v in probes if v["prior"]!=v["selected"] or v["prior_noun"]!=v["selected_noun"]])


def evaluate(out,data,controls):
    result=measure(out,data,controls)
    rows=classify(out,data)
    ref=next(w for w in stream(LEDGER) if w["address"]==NATURAL)
    require(ref["raw"]==data["probes"][NATURAL]["raw"] and ref["complete"],"Doğal karşıt")
    probes=probe_rows(data,ref["gold_key"])
    adj=adj_rows(out)
    export(out/"kanit_21.tsv",rows)
    for g,name in (("hedef","hedef_2.tsv"),("koruma","koruma_15.tsv"),("eksilti","eksilti_1.tsv")):
        export(out/name,[r for r in rows if r["group"]==g])
    export(out/"karsit_9.tsv",probes)
    export(out/"sifat_fiil_110.tsv",adj)
    result["decisions"]=stats(rows,probes,adj)
    result["natural_ref"]=ref["gold_key"]
    return result


def verify_rows(out,data,focus):
    rows=table(out/"kanit_21.tsv")
    probes=table(out/"karsit_9.tsv")
    adj=table(out/"sifat_fiil_110.tsv")
    require(len(rows)==21 and rows==classify(out,data) and len(probes)==9 and
            probes==probe_rows(data,focus["natural_ref"]) and adj==adj_rows(out),"Kayıtlar")
    for g,name in (("hedef","hedef_2.tsv"),("koruma","koruma_15.tsv"),("eksilti","eksilti_1.tsv")):
        require(table(out/name)==[v for v in rows if v["group"]==g],name)
    x=stats(rows,probes,adj)
    require(x==focus["decisions"] and [x["adj"][g]["n"]for g in ("TRAIN","DEV","P225")]==[100,8,2] and
            [x["probes"][g]["n"]for g in ("TRAIN","tasarım","kanıt çıkarımı")]==[1,4,4],"Karşıt paydaları")
    require(x["first_kept"]==focus["types"]["first_kept"] and focus["types"]["base_retry"]==15 and
            x["target_hits"]+x["saved"]+int(x["ellipsis_recovered"])==focus["types"]["retry_recovered"]
            and focus["all"]["old_paths"]==20,"Geri kazanım ve erteleme")
