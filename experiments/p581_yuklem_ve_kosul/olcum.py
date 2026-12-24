"""P581 kararları kayda geçtikten sonra kaynak ve kontrollerle karşılaştır."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import effect, UNCHANGED
from experiments.p579_baglam_ve_koruma.olcum import identity
from experiments.p580_zayif_kanit.olcum import groups as old_groups
from .hazirla import RUN, prev, PROTECT, TABLES, require, read, rows, stream
from .izler import ARMS, batches, views, seal, signature


def cohorts(saved):
    report = read(prev.HERE/"kosu_incelemesi.json")
    plan = report["proposed_p581"]
    focus, extra = set(plan["focus"]),set(plan["separate_control"])
    mixed, clean = set(plan["mixed"]),set(plan["gain_only"])
    wins, losses = set(report["gains"]["dar"]),set(report["losses"]["dar"])
    require(len(saved)==28450 and (len(focus),len(extra),len(mixed),len(clean),len(wins),len(losses))
            ==(10,1,3,7,8,2) and focus==mixed|clean==wins|losses and not focus&extra
            and losses<=mixed and clean<=wins,"P580 sekiz kazanım, iki kayıp ve ayrı kontrol")
    require(focus=={a for a,b in saved.items() if identity(b,"baglam")!=identity(b,"dar")}
            and focus|extra=={a for a,b in saved.items() if identity(b,"baglam")!=identity(b,"genis")}
            and wins=={a for a,b in saved.items() if b["dar_effect"]=="kazanım"}
            and losses=={a for a,b in saved.items() if b["dar_effect"]=="kayıp"},"P580 adresleri")
    for a in extra:
        r = saved[a]
        require(r["raw"]=="insan" and r["genis_effect"]=="kayıp" and r["baglam_state"]=="correct",
                a+" insan kaynakları kontrolü")
    groups = {k:{r["address"] for r in rr} for k,rr in old_groups(list(saved.values())).items()}
    groups.update(human_phrase=extra,outside=set(saved)-focus)
    require({k:len(s) for k,s in groups.items()}==PROTECT,"P579 koruma kümeleri")
    return groups, wins, losses, mixed


def measure(out, tag, data, tick, saved, guards, wins, losses, mixed):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P581 kapalı kararlar")
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,prior,_,_ in batches(data):
        if panel!=last:
            tick(panel+" · P579, P580 ve iki P581 kolu karşılaştırılıyor")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P581 karar sırası")
        outputs = views(prior,line["trace"])
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" P581 kimlikleri")
        compact = {k:archived_web(v) for k,v in outputs.items()} if panel=="P225" else {}
        lookup = {(d["start"],d["end"]):d for d in line["trace"].values()}
        require(len(lookup)==len(line["trace"]),sid+" tekil konum")
        for w in refs[panel].pop(sid):
            loc = w["start"],w["end"]
            a = address(panel,sid,*loc)
            b,d = saved.pop(a),lookup.pop(loc,None)
            focus = a in wins or a in losses
            control = a in guards["human_phrase"]
            require(w["raw"]==b["raw"] and panel==b["panel"] and bool(d)==(focus or control),
                    a+" P580 kapsamı")
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            for k in prior:
                st,_,key,ids,_ = snapshot(states[k])
                require((st,key,ids)==identity(b,k),a+" "+k+" önceki çözümleme")
            if d:
                require(d["narrow"]==focus and d["key"]==b["baglam_choice"] and d["alt"]==b["genis_choice"]
                        and d["ids"]==states["genis"]["ids"] and (d["family"]=="durum")== (a in mixed),
                        a+" P580 önerisi ve rolü")
            row = dict(b)
            row["p580_group"] = row.pop("group")
            row["p580_target"] = row.pop("target")
            row.update(target=focus,group="kazanım" if a in wins else "kayıp" if a in losses else
                       "kontrol" if control else "",mixed=a in mixed)
            for k in ("family","reason","frame","conditional","predicate","predicate_key","complete","right_keys"):
                row["p581_"+k] = d[k] if d else ""
            for k in ARMS:
                active = bool(d and k in d["arms"])
                cur = states[k]
                delta = effect(states["baglam"],cur)
                require(snapshot(cur)==snapshot(states["dar"] if active else states["baglam"]) and
                        active==(delta!=UNCHANGED) and (not active or focus),a+" "+k+" P581 seçim")
                st,_,key,ids,_ = snapshot(cur)
                row.update({k+"_state":st,k+"_choice":key,k+"_ids":ids,k+"_effect":delta})
            yield row
        require(not lookup,sid+" hizalanmayan P581 kararı")
    require(not saved and not any(refs.values()) and next(logs,None) is None,"P581 kaynak kapsamı")


def summarize(rr,guards,wins,losses,mixed,arm):
    col = arm+"_effect"
    changed = {r["address"] for r in rr if r[col]!=UNCHANGED}
    added = {r["address"] for r in rr if r[col]=="kazanım"}
    lost = {r["address"] for r in rr if r[col]=="kayıp"}
    kept = {k:len(group-changed) for k,group in guards.items()}
    totals = Counter(r[arm+"_state"] for r in rr)
    require(added<=wins and lost<=losses and changed==added|lost and
            totals==dict(correct=22070+len(added)-len(lost),wrong=339-len(added)+len(lost),
                         bpe=4634,unknown=1297,split=110),arm+" P581 sayımı")
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in rr if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in rr if r["panel"]==p)) for p in ("DEV","P225")}
    return dict(gains=len(added),losses=len(lost),spared=len(losses-lost),missed=len(wins-added),
                mixed_gains=len(added&mixed),mixed_losses=len(lost&mixed),other_gains=len(added-mixed),
                outside=len(changed&guards["outside"]),totals=dict(totals),kept=kept,panels=panels,
                preservation=kept==PROTECT,full_target=kept==PROTECT and added==wins)


def evaluate(out,tag,data,tick):
    saved = {x["address"]:x for x in rows(RUN/"kararlar.tsv.gz")}
    guards,wins,losses,mixed = cohorts(saved)
    rr = list(measure(out,tag,data,tick,saved,guards,wins,losses,mixed))
    require(Counter(r["baglam_state"] for r in rr)==dict(correct=22070,wrong=339,bpe=4634,
            unknown=1297,split=110),"P579 tabanı")
    summary = {k:summarize(rr,guards,wins,losses,mixed,k) for k in ARMS}
    focus = [r for r in rr if r["target"]]
    control = [r for r in rr if r["group"]=="kontrol"]
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    lost = [r for r in rr if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    require(len(focus)==10 and len(control)==1, "P581 on hedef ve bir kontrol")
    tables = {"kararlar.tsv.gz":rr,"inceleme_10.tsv":focus,"degisimler.tsv":changed,"kayiplar.tsv":lost,
              "kazanim_8.tsv":[r for r in focus if r["group"]=="kazanım"],
              "kayip_2.tsv":[r for r in focus if r["group"]=="kayıp"],
              "durum_degisim_3.tsv":[r for r in focus if r["mixed"]]}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    return summary,focus,control[0]
