"""Yalnız kapalı izler üzerinde kaynakla karşılaştırma ve kimlik denetimi."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import effect, UNCHANGED
from experiments.p579_baglam_ve_koruma.olcum import identity
from experiments.p587_dort_grup.olcum import FIELDS
from .hazirla import RUN, prev, PROTECT, BASE, FOCUS, TABLES, ARMS, require, read, rows, stream
from .izler import batches, views, seal, signature
from .kural import Word


def cohorts(saved):
    plan = read(prev.HERE/"kosu_incelemesi.json")["proposed_p588"]
    def select(test):
        return {a for a,b in saved.items() if test(b)}
    focus = set(plan["focus"])
    require(len(saved)==28450 and Counter(r["ipucu_state"] for r in saved.values())==BASE
            and Counter(saved[a]["panel"] for a in focus)==dict(DEV=80,P225=29)
            and len({(saved[a]["panel"],saved[a]["sentence"]) for a in focus})==104
            and focus==select(lambda b:Word(b["raw"]).form=="ile")
            and Counter(saved[a]["ipucu_state"] for a in focus)==FOCUS, "P587 ile kapsamı")
    gains = select(lambda b:b["ipucu_effect"]=="kazanım")
    lost = select(lambda b:b["ipucu_effect"]=="kayıp")
    wrong = focus & select(lambda b:b["ipucu_state"]=="wrong")
    triggers = set(plan["trigger"])
    require(gains==set(plan["gains"]) and gains&focus==set(plan["ile_gains"])
            and lost==set(plan["losses"]) and len(lost)==1 and lost<wrong==set(plan["ile_remaining"])
            and len(triggers)==2 and lost<triggers<=((focus&gains)|lost),"P587 kazanımları ve kaybı")
    correct = select(lambda b:b["ipucu_state"]=="correct")
    guards = dict(correct=correct, gains=gains,
                  blocks=select(lambda b:b["P185_state"]=="wrong" and b["ipucu_state"]=="bpe"),
                  history=select(lambda b:b["shadow_hit"]=="True" and b["subset"] in ("original","additional")),
                  ile_gains=focus&gains, ile_correct=focus&correct,
                  ile_bpe=focus&select(lambda b:b["ipucu_state"]=="bpe"),
                  ne_alaka=select(lambda b:b["ne_alaka"]=="True"),
                  gaps=select(lambda b:b["a1"]=="absent" and b["ipucu_state"]=="wrong"))
    require({k:len(s) for k,s in guards.items()}==PROTECT and guards["ne_alaka"]==set(plan["ne_alaka"])
            and guards["ne_alaka"]<gains<correct and
            Counter(saved[a]["ipucu_state"] for a in guards["history"])==dict(correct=484,bpe=5),
            "P587 koruma adresleri")
    special = dict(lost=lost, other=wrong-lost, interval=triggers)
    return focus,guards,special


def measure(out,data,tick,saved,focus,candidates,unmatched,audit):
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,systems,archive,pool,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynak, fiziksel yollar ve korumalar")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P588 iz sırası")
        trace = line["trace"]
        outputs = views(systems["ipucu"],trace)
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" kapalı kimlikler")
        compact = {k:archived_web(v) for k,v in outputs.items()} if panel=="P225" else {}
        lookup = {(d["start"],d["end"]):j for j,d in archive.items()}
        require(len(lookup)==len(archive) and trace.keys()<=archive.keys(),sid+" kabul birimleri")
        audit["accepted"] += len(archive)
        for w in refs[panel].pop(sid):
            loc = w["start"],w["end"]
            a = address(panel,sid,*loc)
            b = saved.pop(a)
            j = lookup.pop(loc,None)
            d = trace.get(j)
            require(b["raw"]==w["raw"] and b["panel"]==panel
                    and (j is not None)==(b["ipucu_state"] in ("correct","wrong","unknown"))
                    and bool(d)==(a in focus and j is not None),a+" kabul hizası")
            audit["aligned"] += int(j is not None)
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            base = states["p587"]
            state,_,key,ids,_ = snapshot(base)
            require((state,key,ids)==identity(b,"ipucu"),a+" P587 ek ipucu doğrulaması")
            row = {k:b[k] for k in FIELDS}
            for f in ("state","choice","ids","effect"):
                row["p586_"+f] = b["p586_"+f]
                row["yerel_"+f] = b["yerel_"+f]
                row["p587_"+f] = b["ipucu_"+f]
            row.update(target=a in focus,p587_reason=b["ipucu_reason"],
                       family=d["family"] if d else "BPE" if a in focus else "")
            for name in ("suspect","parallel","head","hint_left","hint_right","passive",
                         "left","right","left_keys","right_keys","hints_left","hints_right"):
                row[name] = d[name] if d else ""
            for arm in ARMS:
                cur = states[arm]
                delta = effect(base,cur)
                vote = d["decisions"][arm] if d else {}
                require((delta!=UNCHANGED)==bool(vote.get("arms")),a+" "+arm+" kapalı etki")
                st,_,key2,ids2,_ = snapshot(cur)
                if delta!=UNCHANGED:
                    require(cur["route"]==base["route"]=="MORPH" and cur["choice"]==vote["alt"]
                            and cur["ids"]==vote["ids"]!=base["ids"] and
                            (st,key2,ids2)==identity(b,"p586"),a+" P586 fiziksel yolu")
                row.update({arm+"_state":st,arm+"_choice":key2,arm+"_ids":ids2,arm+"_effect":delta,
                            arm+"_reason":vote.get("reason","BPE sabit" if a in focus else "")})
            if d:
                paths = {x["key"]:x["paths"] for x in pool[j]["choices"]}
                require(paths==d["paths"] and key==d["key"] and d["raw"]==w["raw"] and
                        d["prior"]==b["p586_choice"] and b["reference"] in paths and
                        (panel!="P225" or w["full_ids"] in paths[b["reference"]]),a+" kaynak adayı")
                for k,seq in paths.items():
                    candidates.append(dict(address=a,key=k,paths=seq,reference=k==b["reference"],
                                           p586=k==d["prior"],p587=k==key,ad=k==row["ad_choice"],
                                           denge=k==row["denge_choice"]))
            yield row
        for loc,j in lookup.items():
            rec = dict(address=address(panel,sid,*loc),raw=archive[j]["raw"],key=systems["ipucu"][int(j)]["chosen"])
            for arm in ARMS:
                rec[arm] = outputs[arm][int(j)]!=systems["ipucu"][int(j)]
                audit[arm+"_unaligned"] += int(rec[arm])
            unmatched.append(rec)
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            (audit["accepted"],audit["aligned"],len(unmatched))==(23708,23706,2),"P588 kaynak kapsamı")


def summarize(rr,guards,special,arm,audit):
    col = arm+"_effect"
    changed = [r for r in rr if r[col]!=UNCHANGED]
    counts = Counter(r[col] for r in changed)
    changed_ids = {r["address"] for r in changed}
    kept = {k:len(s-changed_ids) for k,s in guards.items()}
    totals = Counter(r[arm+"_state"] for r in rr)
    focus = Counter(r[arm+"_state"] for r in rr if r["target"])
    outside = sum(not r["target"] for r in changed)
    unaligned = audit[arm+"_unaligned"]
    net = counts["kazanım"]-counts["kayıp"]
    require(totals==dict(BASE,correct=BASE["correct"]+net,wrong=BASE["wrong"]-net),arm+" toplamlar")
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in changed if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in changed if r["panel"]==p)) for p in ("DEV","P225")}
    cases = {k:[{f:r[f] for f in ("address","context","reference","p587_state",arm+"_state",
                                  arm+"_effect",arm+"_reason")} for r in rr if r["address"] in s]
             for k,s in special.items()}
    recovered = cases["lost"][0][col]=="kazanım"
    safe = (kept==PROTECT and not counts["farklı yanlış"] and not counts["diğer değişim"]
            and not outside and not unaligned)
    return dict(gains=counts["kazanım"],losses=counts["kayıp"],recovered=recovered,
                outside=outside,other_wrong=counts["farklı yanlış"],other=counts["diğer değişim"],
                kept=kept,totals=dict(totals),panels=panels,unaligned=unaligned,focus=dict(focus),
                cases=cases,preservation=safe,goal_met=safe and recovered)


def evaluate(out,tag,data,tick):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P588 kapalı kararlar")
    saved = {r["address"]:r for r in rows(RUN/"kararlar.tsv.gz")}
    focus,guards,special = cohorts(saved)
    candidates,unmatched,audit = [],[],Counter()
    rr = list(measure(out,data,tick,saved,focus,candidates,unmatched,audit))
    targets = [r for r in rr if r["target"]]
    require(len(targets)==109 and len(candidates)==424 and sum(z["reference"] for z in candidates)==106
            and all(len({r["address"] for r in candidates if r[k]})==106 for k in ("p586","p587",*ARMS))
            and all(r["family"]=="aralık" for r in targets if r["address"] in special["interval"]),
            "P588 iki aralık kararı ve 424 aday")
    summary = {k:summarize(rr,guards,special,k,audit) for k in ARMS}
    groups = []
    for family in sorted({r["family"] for r in targets}):
        members = [r for r in targets if r["family"]==family]
        for arm in ARMS:
            c = Counter(r[arm+"_effect"] for r in members)
            groups.append(dict(family=family,arm=arm,total=len(members),gains=c["kazanım"],
                               losses=c["kayıp"],held=c[UNCHANGED],suspect=sum(bool(r["suspect"]) for r in members)))
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    lost = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_109.tsv":targets,"degisimler.tsv":changed,"kayiplar.tsv":lost}
    for k,name in (("lost","eski_kayip.tsv"),("other","diger_uyusmazlik.tsv"),("interval","aralik_2.tsv")):
        tables[name] = [r for r in targets if r["address"] in special[k]]
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_424.tsv",candidates)
    write_table(out/"hizasiz_2.tsv",unmatched)
    write_table(out/"gruplar.tsv",groups)
    return summary,groups,dict(audit)
