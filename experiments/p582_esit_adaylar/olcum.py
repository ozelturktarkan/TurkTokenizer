"""Karar izi kapandıktan sonra adayları, kaynakları ve korumaları denetle."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import effect, UNCHANGED
from experiments.p578_tum_adaylar.kural import difference, path
from experiments.p579_baglam_ve_koruma.olcum import identity
from .hazirla import RUN, POOL, prev, PROTECT, GROUPS, TABLES, require, read, rows, stream
from .izler import ARMS, batches, views, seal, signature

FIELDS = ("address","panel","raw","context","reference","a1","subset","shadow_hit","P185_state",
          "p571_state","bucket","phrase_id","p578_group","p580_group","kosul_state","kosul_choice",
          "kosul_ids","kosul_effect")


def cohorts(saved):
    review = read(prev.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p582"]
    parts = review["remaining_331"]
    old = {r["address"]:r for r in rows(POOL/"kararlar.tsv.gz")}
    require(len(saved)==28450 and old.keys()==saved.keys(),"P578 ve P581 kapsamı")
    expected = {a for a,r in old.items() if int(r["top_ties"] or 0)>1}
    require(Counter(old[a]["why"] for a in expected)=={"eşit kanıt":13318,
            "bitişik ikileme ayrı kontrol":33,"önceki ek seçim sabit":23},"P578 eşitlik ve koruma")
    focus = {a:g for g,addresses in plan["groups"].items() for a in addresses}
    physical = {a:g for g,addresses in plan["physical"].items() for a in addresses}
    require(Counter(focus.values())==GROUPS and set(focus)==set(plan["focus"])==set(parts["tied"])
            and Counter(physical.values())==dict(distinct=173,same_ids=2,multiple=3)
            and physical.keys()==focus.keys() and len(expected)==13374 and focus.keys()<=expected,
            "P581 dört grup ve fiziksel ayrım")
    require({a for a,r in saved.items() if r["kosul_state"]=="wrong"}==
            {a for addresses in parts.values() for a in addresses},"331 eski yanlış kabul")
    for a in expected:
        r,b = old[a],saved[a]
        require(identity(r,"ek")==identity(b,"kosul") and r["reference"]==b["reference"]
                and int(r["top_ties"])>1,a+" P578 taban ve eşitlik")
        if a in focus:
            require(b["kosul_state"]=="wrong" and b["a1"]=="present" and r["ref_rank"]=="1"
                    and r["ref_supported"]=="True" and int(r["ref_ties"])>1
                    and difference(path(b["kosul_choice"]),path(b["reference"]))==focus[a],
                    a+" P581 fark ve kaynak")
    guards = dict(correct={a for a,r in saved.items() if r["kosul_state"]=="correct"},
                  blocks={a for a,r in saved.items() if r["P185_state"]=="wrong" and r["kosul_state"]=="bpe"},
                  history={a for a,r in saved.items() if r["subset"] in ("original","additional")
                           and r["shadow_hit"]=="True"},
                  prior57=set(review["cumulative57"]),last8=set(review["gains"]["kosul"]),
                  spared2=set(review["losses_prevented"]),human_phrase={review["control"]},
                  behind=set(parts["behind"]),same2=set(parts["same_ids"]),prior=set(parts["prior"]),
                  gaps=set(parts["gaps"]),repeats={a for a,r in saved.items() if r["phrase_id"]},
                  shared=set(plan["physical"]["same_ids"]),multiple=set(plan["physical"]["multiple"]))
    require({k:len(v) for k,v in guards.items()}==PROTECT and guards["last8"]<=guards["prior57"]<=guards["correct"]
            and guards["spared2"]|guards["human_phrase"]<=guards["correct"]
            and Counter(saved[a]["kosul_state"] for a in guards["history"])==dict(correct=484,bpe=5),
            "P581 koruma grupları")
    return focus,physical,expected,guards


def details(row,trace,prior,web_ids,table):
    a = row["address"]
    key = row["reference"]
    scores = {x["key"]:x for x in trace["scores"]}
    choices = prior["choices"]
    keys = {x["key"]:x for x in choices}
    require(key in scores and scores.keys()=={x["key"] for x in choices if x["grade"]==prior["grade"]}
            and prior["key"]==row["kosul_choice"] and trace["key"]==prior["key"], a+" lider adaylar")
    paths = keys[key]["paths"]
    kind = "same_ids" if prior["base_ids"] in paths else "multiple" if len(paths)>1 else "distinct"
    require(kind==row["physical"] and paths and (web_ids is None or web_ids in paths),a+" kaynak kimliği")
    row.update(ref_support=scores[key]["score"],ref_reason=scores[key]["reason"],ref_paths=paths)
    for x in choices:
        k = x["key"]
        m = scores.get(k)
        table.append(dict(address=a,group=row["group"],raw=row["raw"],key=k,base=k==prior["key"],
                          reference=k==key,paths=x["paths"],old_grade=x["grade"],old_reason=x["reason"],
                          tied=bool(m),support=m["score"] if m else "",reason=m["reason"] if m else "",
                          stable=trace["stable"],dar=k==row["dar_choice"],genis=k==row["genis_choice"]))


def measure(out,tag,data,tick,saved,focus,physical,expected,candidates,audit):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P582 kapalı kararlar")
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,pool,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynaklar, eşit adaylar ve koruma grupları")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P582 iz sırası")
        outputs = views(base,line["trace"])
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" kapalı kimlikler")
        compact = {k:archived_web(v) for k,v in outputs.items()} if panel=="P225" else {}
        lookup = {(d["start"],d["end"]):(d,pool[j]) for j,d in line["trace"].items()}
        require(len(lookup)==len(line["trace"]),sid+" tekil birimler")
        audit["motor_ties"] += len(lookup)
        for w in refs[panel].pop(sid):
            loc = w["start"],w["end"]
            a = address(panel,sid,*loc)
            b = saved.pop(a)
            d,prior = lookup.pop(loc,(None,None))
            require(b["raw"]==w["raw"] and b["panel"]==panel and bool(d)==(a in expected),a+" P578 eşitliği")
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            st,_,key,ids,_ = snapshot(states["kosul"])
            require((st,key,ids)==identity(b,"kosul"),a+" P581 seçim ve kimlikleri")
            row = {k:b[k] for k in FIELDS}
            row.update(target=a in focus,group=focus.get(a,""),physical=physical.get(a,""),tie=bool(d),
                       ref_support="",ref_reason="",ref_paths="")
            for name in ("stable","lock","level","tied","alt","ids","strength","mode","reason","left","right"):
                row[name] = d[name] if d else ""
            if d:
                audit["aligned_ties"] += 1
                if d["lock"]:
                    require(not d["arms"],a+" korunan eşitlik")
                    audit["locked"] += 1
                    audit["target_locked"] += int(a in focus)
                require(d["key"]==key and len(d["scores"])==d["tied"]>1,a+" karar izi")
                if not d["stable"]:
                    audit["unstable"] += 1
            for arm in ARMS:
                cur = states[arm]
                delta = effect(states["kosul"],cur)
                if d:
                    require((delta!=UNCHANGED)==(arm in d["arms"]),a+" "+arm+" kapalı etki")
                    if arm in d["arms"]:
                        require(cur["route"]==states["kosul"]["route"]=="MORPH" and cur["choice"]==d["alt"]
                                and cur["ids"]==d["ids"]!=states["kosul"]["ids"],a+" fiziksel yol")
                st,_,key2,ids2,_ = snapshot(cur)
                row.update({arm+"_state":st,arm+"_choice":key2,arm+"_ids":ids2,arm+"_effect":delta})
            if a in focus:
                details(row,d,prior,w["full_ids"] if panel=="P225" else None,candidates)
            yield row
        for trace,_ in lookup.values():
            for arm in trace["arms"]:
                audit[arm+"_unaligned"] += 1
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            audit["aligned_ties"]==len(expected),"P582 tüm kaynak konumları")


def summarize(rr,guards,audit,arm):
    col = arm+"_effect"
    changed = [r for r in rr if r[col]!=UNCHANGED]
    counts = Counter(r[col] for r in changed)
    marked = {r["address"] for r in changed}
    kept = {k:len(s-marked) for k,s in guards.items()}
    totals = Counter(r[arm+"_state"] for r in rr)
    outside = sum(not r["target"] for r in changed)
    target_gains = sum(r["target"] and r[col]=="kazanım" for r in changed)
    unaligned = audit[arm+"_unaligned"]
    require(totals==dict(correct=22078+counts["kazanım"]-counts["kayıp"],
                         wrong=331-counts["kazanım"]+counts["kayıp"],bpe=4634,unknown=1297,split=110),
            arm+" tam durum sayımı")
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in changed if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in changed if r["panel"]==p)) for p in ("DEV","P225")}
    return dict(gains=counts["kazanım"],losses=counts["kayıp"],target_gains=target_gains,
                outside=outside,other_wrong=counts["farklı yanlış"],other=counts["diğer değişim"],
                kept=kept,totals=dict(totals),panels=panels,unaligned=unaligned,
                preservation=kept==PROTECT and not counts["farklı yanlış"] and not counts["diğer değişim"]
                             and not unaligned and not outside)


def evaluate(out,tag,data,tick):
    saved = {x["address"]:x for x in rows(RUN/"kararlar.tsv.gz")}
    focus,physical,expected,guards = cohorts(saved)
    candidates,audit = [],Counter()
    rr = list(measure(out,tag,data,tick,saved,focus,physical,expected,candidates,audit))
    require(Counter(r["kosul_state"] for r in rr)==dict(correct=22078,wrong=331,bpe=4634,
            unknown=1297,split=110),"P581 tabanı")
    targets = [r for r in rr if r["target"]]
    ties = [r for r in rr if r["tie"]]
    require(Counter(r["group"] for r in targets)==GROUPS and len(ties)==13374
            and audit["locked"]==56 and audit["target_locked"]==2
            and sum(x["reference"] for x in candidates)==178,"P582 dört grup ve kaynak adayı")
    summary = {k:summarize(rr,guards,audit,k) for k in ARMS}
    groups = []
    for name,n in GROUPS.items():
        members = [r for r in targets if r["group"]==name]
        for arm in ARMS:
            c = Counter(r[arm+"_effect"] for r in members)
            require(c["kazanım"]+c["farklı yanlış"]+c[UNCHANGED]==n,name+" etkiler")
            groups.append(dict(group=name,arm=arm,total=n,gains=c["kazanım"],other_wrong=c["farklı yanlış"],
                               held=c[UNCHANGED],shared=sum(r["physical"]=="same_ids" for r in members),
                               multiple=sum(r["physical"]=="multiple" for r in members)))
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    lost = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_178.tsv":targets,"esitlikler.tsv.gz":ties,
              "tek_farkli_173.tsv":[r for r in targets if r["physical"]=="distinct"],
              "degisimler.tsv":changed,"kayiplar.tsv":lost}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_178.tsv.gz",candidates)
    write_table(out/"gruplar.tsv",groups)
    return summary,groups,dict(audit)
