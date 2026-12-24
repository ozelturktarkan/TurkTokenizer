"""Öneriler kapandıktan sonra konum, tam yol, kişi ve türü ayrı ölç."""
import json
from experiments.p543_kontrollu_a3.dosya import export
from experiments.p552_takdirde_bag_ve_tur.baglanti import evaluate as measure,locations,counts,type_counts
from experiments.p554_yerel_kanit_ve_karsitlar.baglanti import probe_rows
from .hazirla import PREV,RUN,TRAIN,LEDGER,NATURAL,read,table,stream,require


def references():
    rows=table(PREV/"soru_2.tsv")
    wanted={x[col] for x in rows for col in ("address","prior","particle")}
    sentences={addr.split("/")[0] for addr in wanted}
    sent={}
    for s in stream(TRAIN):
        if s["id"] in sentences:
            sent[s["id"]]=dict(id=s["id"],tokens=[dict(raw=w["raw"]) for w in s["tokens"]])
            if sent.keys()==sentences:
                break
    ledger={}
    for w in stream(LEDGER):
        if w["address"] in wanted:
            ledger[w["address"]]=w
            if ledger.keys()==wanted:
                break
    require(ledger.keys()==wanted and len(wanted)==6 and len(sent)==2,"İki soruda altı konum")
    refs={}
    for r in rows:
        k=r["address"]
        x,y,z=(ledger[r[f]]for f in ("address","prior","particle"))
        require(all(v["complete"] and v["gold_key"] for v in (x,y,z)) and
                y["raw"]==r["prior_raw"] and z["raw"]==r["particle_raw"] and
                y["gold_key"]==r["prior_reference"] and z["gold_key"]==r["particle_reference"],
                k+" P435 soru yolları")
        refs[k]=dict(row=r,raw=x["raw"],target=x["gold_key"],sentence=sent[k.split("/")[0]])
    return refs


def questions(data,refs):
    rows=[]
    for k,item in refs.items():
        ref=item["row"]
        explicit=k==NATURAL
        d=data["probes"][k] if explicit else data["added"][k]
        q=d["question"]
        s=d["scope"]
        old=d["previous_scope"]
        require(d["raw"]==item["raw"] and old and s and old["outer"]==int(ref["outer"])==0,
                k+" P554 soru sınırı")
        pos=locations(item["sentence"],k,d)
        y,z=ref["prior_reference"],ref["particle_reference"]
        p,m=q["previous"],q["particle"]
        host=pos.get(p,"")
        particle=pos.get(m,"")
        target=item["target"]
        if explicit:
            adj,noun=d["selected"],d["noun_selected"]
            base_adj,base_noun=d["previous"],d["noun_previous"]
        else:
            retry=d["retry"]
            adj,noun=retry["selected"],d["selected"]
            base_adj,base_noun=retry["base"],d["base"]
            require(retry["question"]==q and retry["scope"]==s and
                json.loads(retry["first"])[-1]=="ADJ" and json.loads(d["first"])[-1]=="NOUN",k+" iki giriş")
        particle_ok=bool(m and particle==ref["particle"] and d["neighbors"][m-1]==ref["particle_raw"] and
                         z in q["particle_keys"] and q["person"]==json.loads(z)[2][-1][0])
        prior_ok=bool(p and host==ref["prior"] and d["neighbors"][p-1]==ref["prior_raw"])
        predicate=pos.get(s["outer"],"")
        hit=bool(q["linked"] and prior_ok and predicate==ref["prior"] and y in s["outer_keys"] and
                 y in q["verb"] and particle_ok)
        abstained=not s["outer"] and not q["linked"]
        risk=bool(prior_ok and y in q["adp"] and q["imperative"])
        passed=hit if explicit else bool(abstained and risk and particle_ok and s["local"]==old["local"]
                                        and s["local_keys"]==old["local_keys"])
        rows.append(dict(address=k,group="çekimli soru" if explicit else "eksilti",context=ref["context"],
            raw=d["raw"],prior_raw=ref["prior_raw"],particle_raw=ref["particle_raw"],
            expected=ref["prior"] if explicit else "",actual=predicate,
            prior_address=host,particle_address=particle,person=q["person"],particle_ok=str(particle_ok),
            verb_ok=str(hit),abstained=str(abstained),adp_and_imperative=str(risk),passed=str(passed),
            local=d["neighbors"][s["local"]-1] if s["local"] else "",why=q["why"],
            prior_reference=y,particle_reference=z,target_reference=target,
            adj_prior=base_adj,adj_result=adj,noun_prior=base_noun,noun_result=noun,
            adj_hit=str(adj==target),noun_hit=str(noun==target),
            verb_keys=json.dumps(q["verb"],ensure_ascii=False),particle_keys=json.dumps(q["particle_keys"],ensure_ascii=False),
            adp_keys=json.dumps(q["adp"],ensure_ascii=False),imperative_keys=json.dumps(q["imperative"],ensure_ascii=False)))
    return rows


def adj_rows(out):
    rows=[]
    for label,name,ref,prior,new in (("TRAIN","kontrol_146.tsv","gold","P554","selected"),
                                    ("panel","panel_515.tsv","reference","P554","proposal")):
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


def protected(types):
    prev={w["address"]:w for w in table(RUN/"tur_18.tsv")}
    result=[]
    for w in types:
        p=prev[w["address"]]
        require(p["gold"]==w["gold"] and p["retry"]==w["base_retry"] and p["selected"]==w["base"]
                and p["later"]==w["later"] and p["first"]==w["first"],w["address"]+" P554 türü")
        if p["retry"]==p["gold"]:
            result.append(dict(address=w["address"],raw=w["raw"],previous=p["retry"],retry=w["retry"],
                               gold=p["gold"],kept=str(w["retry"]==p["gold"])))
    return result


def stats(data,rows,guards,probes,adj,main):
    by={v["group"]:v for v in rows}
    q,e=by["çekimli soru"],by["eksilti"]
    def kept(values):
        return sum(w["kept"]=="True" for w in values)
    dashed=next(w for w in main if w["phrase"]=="istedikleri takdirde")
    changed=lambda w:w["scope"]!=w["previous_scope"]
    items={**data["train"],**data["added"]}
    return dict(link_hit=q["verb_ok"]=="True",ellipsis_held=e["abstained"]=="True",
        protected_adj=dashed["selected"]==dashed["gold"] and json.loads(dashed["gold"])[-1]=="ADJ",
        protected_questions=sum(w["passed"]=="True" for w in rows),
        particle_paths=sum(w["particle_ok"]=="True"for w in rows),adp_and_imperative=e["adp_and_imperative"]=="True",
        natural_kept=q["adj_hit"]=="True",natural_from_noun=q["noun_hit"]=="True",
        ellipsis_from_adj=e["adj_hit"]=="True",ellipsis_first=e["noun_hit"]=="True",
        restored_kept=kept(guards),lost=[w["address"] for w in guards if w["kept"]!="True"],
        probes_kept=kept(probes),adj_kept=kept(adj),
        adj_by_group={g:kept([w for w in adj if w["group"]==g])for g in ("TRAIN","DEV","P225")},
        probes_changed=[w["code"] for w in probes if w["prior"]!=w["selected"] or w["prior_noun"]!=w["selected_noun"]],
        scope_changes=[k for k,d in items.items() if changed(d)],
        probe_scope_changes=[k for k,d in data["probes"].items() if changed(d)])


def evaluate(out,data,controls):
    result=measure(out,data,controls)
    refs=references()
    rows=questions(data,refs)
    probes=probe_rows(data,refs[NATURAL]["target"])
    guards=protected(table(out/"tur_18.tsv"))
    adj=adj_rows(out)
    for name,values in (("soru_2",rows),("koruma_17",guards),("karsit_9",probes),("sifat_fiil_110",adj)):
        export(out/(name+".tsv"),values)
    result["references"]=refs
    result["decisions"]=stats(data,rows,guards,probes,adj,table(out/"takdirde_21.tsv"))
    return result


def verify_rows(out,data,focus):
    rows,guards,probes,adj,main,types=[table(out/(f+".tsv")) for f in
        ("soru_2","koruma_17","karsit_9","sifat_fiil_110","takdirde_21","tur_18")]
    refs=focus["references"]
    require(len(rows)==2 and rows==questions(data,refs) and len(guards)==17 and guards==protected(types)
        and len(probes)==9 and probes==probe_rows(data,refs[NATURAL]["target"])
        and len(adj)==110 and adj==adj_rows(out),"Soru ve koruma tabloları")
    x=stats(data,rows,guards,probes,adj,main)
    require(x==focus["decisions"] and focus["types"]["base_retry"]==17 and
            x["restored_kept"]+int(x["ellipsis_from_adj"])==focus["types"]["retry_recovered"]
            and focus["all"]["old_paths"]==20,"Geri kazanım ve yüklem paydaları")
    require(all(v["adj_prior"]==v["adj_result"] and v["noun_prior"]==v["noun_result"] for v in rows)
            and all(w["base"]==w["selected"] and w["base_retry"]==w["retry"] for w in types),
            "Yalnız bağlantı ölçümünde tür değişti")
