"""P583 kararları kayda geçtikten sonra kaynak ve kontrollerle karşılaştır."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import effect, UNCHANGED
from experiments.p579_baglam_ve_koruma.olcum import identity
from .hazirla import RUN, prev, GROUPS, PROTECT, TABLES, require, read, rows, stream
from .izler import ARMS, batches, views, seal, signature


def cohorts(saved):
    report = read(prev.HERE/"kosu_incelemesi.json")
    plan = report["proposed_p583"]
    parts = report["remaining_309"]
    wins,losses = set(plan["extra_gains"]),set(plan["losses"])
    group = {a:g for g,addresses in plan["groups"].items() for a in addresses}
    focus = set(plan["focus"])
    require(len(saved)==28450 and len(wins)==12 and len(losses)==15 and Counter(group.values())==GROUPS
            and focus==set(group)==wins|losses and len(focus)==27 and not wins&losses,"P582 üç grup")
    require(focus=={a for a,b in saved.items() if identity(b,"dar")!=identity(b,"genis")}
            and wins=={a for a in focus if saved[a]["dar_state"]=="wrong" and saved[a]["genis_state"]=="correct"}
            and losses=={a for a in focus if saved[a]["dar_state"]=="correct" and saved[a]["genis_state"]=="wrong"}
            and wins<=set(parts["tied"]),"P582 dar ve geniş farkları")
    require(len({a.rsplit("/",1)[0] for a in focus})==21 and
            len({a.rsplit("/",1)[0] for a in losses})==plan["loss_sentences"]==9,"P582 cümle sayıları")
    require(set(plan["groups"]["gain_only"])<=wins and set(plan["groups"]["loss_only"])<=losses,
            "Önceki dayanaklar")
    earlier = read(prev.prev.HERE/"kosu_incelemesi.json")
    guards = dict(correct={a for a,r in saved.items() if r["dar_state"]=="correct"},
                  blocks={a for a,r in saved.items() if r["P185_state"]=="wrong" and r["dar_state"]=="bpe"},
                  history={a for a,r in saved.items() if r["subset"] in ("original","additional")
                           and r["shadow_hit"]=="True"},
                  prior79=set(report["cumulative79"]),last22=set(report["gains"]["dar"]),
                  outside=set(saved)-focus,rest144=set(parts["tied"])-wins,
                  behind=set(parts["behind"]),same2=set(parts["same_ids"]),prior=set(parts["prior"]),
                  gaps=set(parts["gaps"]),repeats={a for a,r in saved.items() if r["phrase_id"]},
                  human_phrase={earlier["control"]})
    require({k:len(v) for k,v in guards.items()}==PROTECT and guards["last22"]<=guards["prior79"]<=guards["correct"]
            and losses<=guards["correct"] and not guards["prior79"]&focus
            and Counter(saved[a]["dar_state"] for a in guards["history"])==dict(correct=484,bpe=5),
            "P582 koruma grupları")
    return guards,wins,losses,group


def measure(out, tag, data, tick, saved, group):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P583 kapalı kararlar")
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,prior,_,_ in batches(data):
        if panel!=last:
            tick(panel+" · P581, P582 ve iki P583 kolu karşılaştırılıyor")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P583 karar sırası")
        outputs = views(prior,line["trace"])
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" P583 kimlikleri")
        compact = {k:archived_web(v) for k,v in outputs.items()} if panel=="P225" else {}
        lookup = {(d["start"],d["end"]):d for d in line["trace"].values()}
        require(len(lookup)==len(line["trace"]),sid+" tekil konum")
        for w in refs[panel].pop(sid):
            loc = w["start"],w["end"]
            a = address(panel,sid,*loc)
            b,d = saved.pop(a),lookup.pop(loc,None)
            require(w["raw"]==b["raw"] and panel==b["panel"] and bool(d)==(a in group),a+" P582 kapsamı")
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            for k in prior:
                st,_,key,ids,_ = snapshot(states[k])
                require((st,key,ids)==identity(b,k),a+" "+k+" önceki çözümleme")
            if d:
                require(d["key"]==b["dar_choice"] and d["alt"]==b["genis_choice"]
                        and d["ids"]==states["genis"]["ids"] and (d["family"]=="yer")==(group[a]=="mixed"),
                        a+" P582 alternatif ve aile")
            row = dict(b)
            row["p582_group"] = row.pop("group")
            row["p582_target"] = row.pop("target")
            row.update(target=bool(d),group=group.get(a,""),sentence=sid)
            for field in ("family","reason","left_keys","right_keys"):
                row["p583_"+field] = d[field] if d else ""
            for k in ARMS:
                active = bool(d and k in d["arms"])
                cur = states[k]
                delta = effect(states["dar"],cur)
                require(snapshot(cur)==snapshot(states["genis"] if active else states["dar"]) and
                        active==(delta!=UNCHANGED) and (not active or d),a+" "+k+" P583 seçim")
                st,_,key,ids,_ = snapshot(cur)
                row.update({k+"_state":st,k+"_choice":key,k+"_ids":ids,k+"_effect":delta})
            yield row
        require(not lookup,sid+" hizalanmayan P583 kararı")
    require(not saved and not any(refs.values()) and next(logs,None) is None,"P583 kaynak kapsamı")


def summarize(rr,guards,wins,losses,mixed,arm):
    col = arm+"_effect"
    changed = {r["address"] for r in rr if r[col]!=UNCHANGED}
    added = {r["address"] for r in rr if r[col]=="kazanım"}
    lost = {r["address"] for r in rr if r[col]=="kayıp"}
    kept = {k:len(group-changed) for k,group in guards.items()}
    totals = Counter(r[arm+"_state"] for r in rr)
    require(added<=wins and lost<=losses and changed==added|lost and
            totals==dict(correct=22100+len(added)-len(lost),wrong=309-len(added)+len(lost),
                         bpe=4634,unknown=1297,split=110),arm+" P583 sayımı")
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in rr if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in rr if r["panel"]==p)) for p in ("DEV","P225")}
    return dict(gain_sentences=len({a.rsplit("/",1)[0] for a in added}),
                loss_sentences=len({a.rsplit("/",1)[0] for a in lost}),
                gains=len(added),losses=len(lost),spared=len(losses-lost),missed=len(wins-added),
                mixed_gains=len(added&mixed),mixed_losses=len(lost&mixed),other_gains=len(added-mixed),
                outside=len(changed&guards["outside"]),totals=dict(totals),kept=kept,panels=panels,
                preservation=kept==PROTECT,full_target=kept==PROTECT and added==wins)


def tally(subset,arm):
    col = arm+"_effect"
    wins = sum(r["genis_effect"]=="kazanım" for r in subset)
    risks = len(subset)-wins
    lost = sum(r[col]=="kayıp" for r in subset)
    return dict(arm=arm,positions=len(subset),sentences=len({(r["panel"],r["sentence"]) for r in subset}),
                opportunities=wins,gains=sum(r[col]=="kazanım" for r in subset),risks=risks,losses=lost,
                spared=risks-lost)


def evaluate(out,tag,data,tick):
    saved = {x["address"]:x for x in rows(RUN/"kararlar.tsv.gz")}
    guards,wins,losses,group = cohorts(saved)
    rr = list(measure(out,tag,data,tick,saved,group))
    require(Counter(r["dar_state"] for r in rr)==dict(correct=22100,wrong=309,bpe=4634,
            unknown=1297,split=110),"P582 dar tabanı")
    focus = [r for r in rr if r["target"]]
    places = [r for r in focus if r["group"]=="mixed"]
    mixed = {r["address"] for r in places}
    require(len(focus)==27 and len(mixed)==13 and len(mixed&wins)==2 and
            all(r["genis_effect"]==("kazanım" if r["address"] in wins else "kayıp") for r in focus),
            "P583 hedef ve yer grubu")
    summary = {k:summarize(rr,guards,wins,losses,mixed,k) for k in ARMS}
    require(all(r["ertele_effect"]==UNCHANGED for r in places) and
            all(r["ertele_effect"]==r["baglam_effect"] for r in focus if r["group"]!="mixed"),
            "Kollar yalnız yer kararında ayrılabilir")
    groups = [dict(group=g,**tally([r for r in focus if r["group"]==g],k)) for g in GROUPS for k in ARMS]
    sentences = []
    for panel,sid in sorted({(r["panel"],r["sentence"]) for r in focus}):
        part = [r for r in focus if (r["panel"],r["sentence"])==(panel,sid)]
        for k in ARMS:
            sentences.append(dict(panel=panel,sentence=sid,words=[r["raw"] for r in part],**tally(part,k)))
    require(len(sentences)==42,"21 cümle ve iki kol")
    for k,v in summary.items():
        for field in ("gains","losses","spared"):
            require(sum(x[field] for x in groups if x["arm"]==k)==v[field]==
                    sum(x[field] for x in sentences if x["arm"]==k),k+" "+field)
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    lost = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_27.tsv":focus,"degisimler.tsv":changed,"kayiplar.tsv":lost,
              "ek_kazanim_12.tsv":[r for r in focus if r["address"] in wins],
              "eski_kayip_15.tsv":[r for r in focus if r["address"] in losses],"yer_13.tsv":places}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group_rows in tables.items():
        write_table(out/name,group_rows,list(rr[0]))
    write_table(out/"gruplar.tsv",groups)
    write_table(out/"cumleler.tsv",sentences)
    return summary,groups,focus
