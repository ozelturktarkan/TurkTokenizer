"""Kural izleri kapandıktan sonra 28.450 kararı ve dört ölçüm grubunu karşılaştır."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import effect, UNCHANGED
from experiments.p579_baglam_ve_koruma.olcum import identity
from experiments.p587_dort_grup.olcum import FIELDS
from .hazirla import RUN, prev, PROTECT, BASE, GROUPS, CANDIDATES, TABLES, ARMS, require, read, rows, stream
from .izler import batches, views, seal, signature
from .kural import Word


def category(b):
    p,q = Word(b["raw"],b["ad_choice"]), Word(b["raw"],b["reference"])
    if p.pos==q.pos=="NOUN":
        return "noun"
    if p.pos==q.pos=="VERB":
        return "verb"
    return "noun_rival" if "NOUN" in (p.pos,q.pos) else "other"


def cohorts(saved):
    plan = read(prev.HERE/"kosu_incelemesi.json")["proposed_p589"]
    def select(test):
        return {a for a,b in saved.items() if test(b)}
    focus = {a:k for k,s in plan["groups"].items() for a in s}
    wrong = select(lambda b:b["ad_state"]=="wrong")
    require(len(saved)==28450 and Counter(r["ad_state"] for r in saved.values())==BASE
            and Counter(focus.values())==GROUPS and set(focus)==set(plan["focus"])
            and Counter(saved[a]["panel"] for a in focus)==dict(DEV=49,P225=32)
            and len({(saved[a]["panel"],saved[a]["sentence"]) for a in focus})==79
            and all(category(saved[a])==k and saved[a]["a1"]=="present" for a,k in focus.items()),
            "P588 dört hedef grubu")
    guards = dict(correct=select(lambda b:b["ad_state"]=="correct"),
                  gains=select(lambda b:b["p587_effect"]=="kazanım"),
                  recovered=select(lambda b:b["ad_effect"]=="kazanım"),
                  blocks=select(lambda b:b["P185_state"]=="wrong" and b["ad_state"]=="bpe"),
                  history=select(lambda b:b["shadow_hit"]=="True" and b["subset"] in ("original","additional")),
                  gaps={a for a in wrong if saved[a]["a1"]=="absent"},
                  shared=set(plan["shared"]),multiple=set(plan["multiple"]),repeats=set(plan["repeats"]))
    require({k:len(s) for k,s in guards.items()}==PROTECT and
            all(guards[k]==set(plan[k]) for k in ("gains","recovered","gaps"))
            and guards["gains"]|guards["recovered"]<=guards["correct"] and
            Counter(saved[a]["ad_state"] for a in guards["history"])==dict(correct=484,bpe=5)
            and wrong==set(focus).union(*(guards[k] for k in ("gaps","shared","multiple","repeats"))),
            "P588 korumaları ve 204 yanlış kabul")
    notes = {x["address"]:x["source_note"] for x in rows(prev.RUN/"kaynak_inceleme.tsv")
             if x["address"] in focus}
    case = set(plan["ile_remaining"])
    require(set(notes)==set(plan["source_review"]) and len(notes)==13 and len(case)==1
            and case=={a for a in focus if saved[a]["raw"]=="ile"}, "Kaynak incelemeleri ve ile")
    return focus,guards,notes,case


def details(row,d,p,web_ids,candidates):
    a,ref = row["address"],row["reference"]
    scores = {x["key"]:x for x in d["scores"]}
    require(ref in scores and d["key"] in scores and len(scores)==len(p["choices"]),a+" aday kapsamı")
    paths = scores[ref]["paths"]
    require(len(paths)==1 and pack(paths[0])!=row["p588_ids"] and
            (web_ids is None or web_ids==paths[0]),a+" tek ve farklı kaynak yolu")
    row.update(ref_paths=paths,ref_local=scores[ref]["local"],ref_wide=scores[ref]["wide"])
    for x in p["choices"]:
        k = x["key"]
        z = scores[k]
        require(x["paths"]==z["paths"],a+" P578 adayı")
        candidates.append(dict(address=a,group=row["group"],raw=row["raw"],key=k,paths=z["paths"],
                               reference=k==ref,p588=k==d["key"],dar=k==row["dar_choice"],
                               genis=k==row["genis_choice"],local=z["local"],local_reason=z["local_reason"],
                               wide=z["wide"],wide_reason=z["wide_reason"],lock=d["lock"]))


def measure(out,data,tick,saved,focus,notes,candidates,unmatched,audit):
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,archive,pool,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynak, dört grup ve korumalar")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P589 iz sırası")
        trace = line["trace"]
        outputs = views(base,trace)
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" kapalı kimlikler")
        compact = {k:archived_web(v) for k,v in outputs.items()} if panel=="P225" else {}
        lookup = {(d["start"],d["end"]):j for j,d in trace.items()}
        require(len(lookup)==len(trace) and trace.keys()==archive.keys(),sid+" kabul birimleri")
        audit["accepted"] += len(trace)
        for w in refs[panel].pop(sid):
            loc = w["start"],w["end"]
            a = address(panel,sid,*loc)
            b = saved.pop(a)
            j = lookup.pop(loc,None)
            d = trace.get(j)
            require(b["raw"]==w["raw"] and b["panel"]==panel and
                    bool(d)==(b["ad_state"] in ("correct","wrong","unknown")),a+" kabul hizası")
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            state,_,key,ids,_ = snapshot(states["p588"])
            require((state,key,ids)==identity(b,"ad"),a+" P588 özel ad doğrulaması")
            row = {k:b[k] for k in FIELDS}
            for f in ("state","choice","ids","effect"):
                row["p587_"+f] = b["p587_"+f]
                row["p588_"+f] = b["ad_"+f]
            row.update(target=a in focus,group=focus.get(a,""),source_note=notes.get(a,""),
                       ref_paths="",ref_local="",ref_wide="")
            for name in ("lock","left","right","left_keys","right_keys","hints_left","hints_right"):
                row[name] = d[name] if d else ""
            if d:
                require(d["key"]==key and d["raw"]==b["raw"],a+" P588 iz ve kaynak hizası")
                audit["aligned"] += 1
            for arm in ARMS:
                cur = states[arm]
                delta = effect(states["p588"],cur)
                vote = d["decisions"][arm] if d else {}
                if state!="split":
                    require((delta!=UNCHANGED)==bool(vote.get("arms")),a+" "+arm+" kapalı etki")
                if d and delta!=UNCHANGED:
                    require(cur["route"]==states["p588"]["route"]=="MORPH" and cur["choice"]==vote["alt"]
                            and cur["ids"]==vote["ids"]!=states["p588"]["ids"],a+" fiziksel yol")
                st,_,key2,ids2,_ = snapshot(cur)
                row.update({arm+"_state":st,arm+"_choice":key2,arm+"_ids":ids2,arm+"_effect":delta})
                row.update({arm+"_"+f:vote.get(f,"") for f in ("mode","reason","alt","strength")})
            if a in focus:
                details(row,d,pool[j],w["full_ids"] if panel=="P225" else None,candidates)
            yield row
        for loc,j in lookup.items():
            rec = dict(address=address(panel,sid,*loc),raw=trace[j]["raw"],key=base[int(j)]["chosen"])
            for arm in ARMS:
                rec[arm] = outputs[arm][int(j)]!=base[int(j)]
                audit[arm+"_unaligned"] += int(rec[arm])
            unmatched.append(rec)
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            (audit["accepted"],audit["aligned"],len(unmatched))==(23708,23706,2),"P589 kaynak kapsamı")


def summarize(rr,guards,arm,audit):
    col = arm+"_effect"
    changed = [r for r in rr if r[col]!=UNCHANGED]
    counts = Counter(r[col] for r in changed)
    kept = {k:len(s-{r["address"] for r in changed}) for k,s in guards.items()}
    totals = Counter(r[arm+"_state"] for r in rr)
    outside = sum(not r["target"] for r in changed)
    unaligned = audit[arm+"_unaligned"]
    net = counts["kazanım"]-counts["kayıp"]
    require(totals==dict(BASE,correct=BASE["correct"]+net,wrong=BASE["wrong"]-net),arm+" toplamlar")
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in changed if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in changed if r["panel"]==p)) for p in ("DEV","P225")}
    safe = (kept==PROTECT and not counts["farklı yanlış"] and not counts["diğer değişim"]
            and not outside and not unaligned)
    return dict(gains=counts["kazanım"],losses=counts["kayıp"],net=net,
                target_gains=sum(r["target"] and r[col]=="kazanım" for r in changed),
                review_gains=sum(bool(r["source_note"]) and r[col]=="kazanım" for r in changed),
                outside=outside,other_wrong=counts["farklı yanlış"],other=counts["diğer değişim"],
                kept=kept,totals=dict(totals),panels=panels,unaligned=unaligned,preservation=safe)


def evaluate(out,tag,data,tick):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P589 kapalı kararlar")
    saved = {r["address"]:r for r in rows(RUN/"kararlar.tsv.gz")}
    focus,guards,notes,case = cohorts(saved)
    candidates,unmatched,audit = [],[],Counter()
    rr = list(measure(out,data,tick,saved,focus,notes,candidates,unmatched,audit))
    targets = [r for r in rr if r["target"]]
    require(Counter(r["group"] for r in targets)==GROUPS and Counter(c["group"] for c in candidates)==CANDIDATES
            and all(Counter(r["address"] for r in candidates if r[k])==Counter(list(focus))
                    for k in ("reference","p588",*ARMS)), "P589 hedefler ve 574 aday")
    summary = {k:summarize(rr,guards,k,audit) for k in ARMS}
    groups = []
    for group,n in GROUPS.items():
        members = [r for r in targets if r["group"]==group]
        for arm in ARMS:
            c = Counter(r[arm+"_effect"] for r in members)
            require(c["kazanım"]+c["farklı yanlış"]+c[UNCHANGED]==n,group+" etkiler")
            groups.append(dict(group=group,arm=arm,total=n,gains=c["kazanım"],
                               other_wrong=c["farklı yanlış"],held=c[UNCHANGED]))
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    lost = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    special = [r for r in targets if r["address"] in case]
    for arm in ARMS:
        summary[arm]["ile"] = {f:special[0][arm+"_"+f] for f in ("state","choice","effect","reason")}
    tables = {"kararlar.tsv.gz":rr,"inceleme_81.tsv":targets,"degisimler.tsv":changed,"kayiplar.tsv":lost,
              "kaynak_inceleme_13.tsv":[r for r in targets if r["source_note"]],"yasa_ile.tsv":special}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_574.tsv",candidates)
    write_table(out/"hizasiz_2.tsv",unmatched)
    write_table(out/"gruplar.tsv",groups)
    return summary,groups,dict(audit)
