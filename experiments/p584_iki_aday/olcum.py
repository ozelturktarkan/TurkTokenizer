"""Karar izi kapandıktan sonra adayları, kaynakları ve korumaları denetle."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import effect, UNCHANGED
from experiments.p578_tum_adaylar.kural import difference, path
from experiments.p579_baglam_ve_koruma.olcum import identity
from .hazirla import RUN, prev, PROTECT, GROUPS, TABLES, require, read, rows, stream
from .izler import ARMS, batches, views, seal, signature

FIELDS = ("address","panel","sentence","raw","context","reference","a1","subset","shadow_hit",
          "P185_state","p571_state","bucket","phrase_id","p578_group","p580_group","p582_group",
          "physical","tied","lock","level","baglam_state","baglam_choice","baglam_ids","baglam_effect")


def cohorts(saved):
    review = read(prev.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p584"]
    parts = review["remaining_297"]
    expected = {a for a,r in saved.items() if r["tied"]=="2"}
    focus = {a:g for g,addresses in plan["groups"].items() for a in addresses}
    require(len(saved)==28450 and len(expected)==6299 and Counter(focus.values())==GROUPS
            and set(focus)==set(plan["focus"])==expected & set(parts["tied"])
            and len({a.rsplit("/",1)[0] for a in focus})==50
            and Counter(saved[a]["panel"] for a in focus)==dict(DEV=18,P225=34),"P583 ilk sırayı paylaşan iki aday")
    require({a for a,r in saved.items() if r["baglam_state"]=="wrong"}==
            {a for addresses in parts.values() for a in addresses},"297 eski yanlış kabul")
    for a,g in focus.items():
        b = saved[a]
        require(b["baglam_state"]=="wrong" and b["a1"]=="present"
                and difference(path(b["baglam_choice"]),path(b["reference"]))==g,a+" ilk fark ve kaynak")
    guards = dict(correct={a for a,r in saved.items() if r["baglam_state"]=="correct"},
                  blocks={a for a,r in saved.items() if r["P185_state"]=="wrong" and r["baglam_state"]=="bpe"},
                  history={a for a,r in saved.items() if r["subset"] in ("original","additional")
                           and r["shadow_hit"]=="True"},
                  prior91=set(review["cumulative91"]),last12=set(review["gains"]["baglam"]),
                  spared15=set(review["losses_prevented"]),comparison=set(plan["comparison"]),
                  locked=set(plan["locked"]),shared=set(plan["shared"]),behind=set(parts["behind"]),
                  same2=set(parts["same_ids"]),prior=set(parts["prior"]),gaps=set(parts["gaps"]),
                  repeats={a for a,r in saved.items() if r["phrase_id"]})
    require({k:len(v) for k,v in guards.items()}==PROTECT and guards["last12"]<=guards["prior91"]<=guards["correct"]
            and guards["spared15"]<=guards["correct"]
            and Counter(saved[a]["baglam_state"] for a in guards["history"])==dict(correct=484,bpe=5),
            "P583 koruma grupları")
    require(set(focus)|guards["comparison"]==set(parts["tied"]) and len(set(parts["tied"]))==144
            and all(3<=int(saved[a]["tied"])<=28 for a in guards["comparison"])
            and guards["locked"]=={a for a in focus if saved[a]["lock"]}
            and guards["shared"]=={a for a in focus if saved[a]["physical"]=="same_ids"}
            and set(plan["eligible"])==set(focus)-guards["locked"]-guards["shared"]
            and len(set(plan["eligible"]))==49,"52 hedef, 92 karşılaştırma ve 49 farklı yol")
    return focus,expected,guards


def details(row,d,prior,web_ids,table):
    a = row["address"]
    key = row["reference"]
    scores = {x["key"]:x for x in d["scores"]}
    leaders = {z["key"]:z for z in prior["scores"]}
    require(len(scores)==2 and scores.keys()==leaders.keys() and key in scores and
            all(z["paths"]==leaders[k]["paths"] for k,z in scores.items()),a+" iki lider")
    paths = scores[key]["paths"]
    require(len(paths)==1 and (web_ids is None or web_ids in paths) and
            (row["physical"]=="same_ids")==(row["baglam_ids"]==pack(paths[0])),a+" kaynak kimliği")
    row.update(ref_support=scores[key]["score"],ref_reason=scores[key]["reason"],ref_paths=paths)
    for k,x in scores.items():
        table.append(dict(address=a,group=row["group"],raw=row["raw"],key=k,base=k==d["key"],
                          base_in_pair=d["base_in_pair"],reference=k==key,paths=x["paths"],
                          level=prior["level"],p582_score=leaders[k]["score"],p582_reason=leaders[k]["reason"],
                          support=x["score"],reason=x["reason"],hold=d["hold"],
                          dar=k==row["dar_choice"],genis=k==row["genis_choice"]))


def measure(out,tag,data,tick,saved,focus,expected,candidates,audit):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P584 kapalı kararlar")
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,saved_ties,_,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynaklar, eşit adaylar ve koruma grupları")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P584 iz sırası")
        outputs = views(base,line["trace"])
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" kapalı kimlikler")
        compact = {k:archived_web(v) for k,v in outputs.items()} if panel=="P225" else {}
        lookup = {(d["start"],d["end"]):(d,saved_ties[j]) for j,d in line["trace"].items()}
        require(len(lookup)==len(line["trace"]),sid+" tekil birimler")
        audit["motor_ties"] += len(lookup)
        for w in refs[panel].pop(sid):
            loc = w["start"],w["end"]
            a = address(panel,sid,*loc)
            b = saved.pop(a)
            d,prior = lookup.pop(loc,(None,None))
            require(b["raw"]==w["raw"] and b["panel"]==panel and bool(d)==(a in expected),a+" ikili eşitlik")
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            st,_,key,ids,_ = snapshot(states["baglam"])
            require((st,key,ids)==identity(b,"baglam"),a+" P583 seçim ve kimlikleri")
            row = {k:b[k] for k in FIELDS}
            row.update(target=a in focus,group=focus.get(a,""),pair=bool(d),
                       eligible=a in focus and not b["lock"] and b["physical"]=="distinct",
                       ref_support="",ref_reason="",ref_paths="")
            for name in ("alt","ids","strength","mode","reason","hold","left","right","parallel",
                         "base_score","base_reason","base_in_pair","scores"):
                row[name] = d[name] if d else ""
            if d:
                audit["aligned_ties"] += 1
                require(d["key"]==key and len(d["scores"])==prior["tied"]==2,a+" karar izi")
                audit["held_pairs"] += bool(d["hold"])
                audit["outside_pair"] += not d["base_in_pair"]
            for arm in ARMS:
                cur = states[arm]
                delta = effect(states["baglam"],cur)
                require((delta!=UNCHANGED)==bool(d and arm in d["arms"]),a+" "+arm+" kapalı etki")
                if delta!=UNCHANGED:
                    require(cur["route"]==states["baglam"]["route"]=="MORPH" and cur["choice"]==d["alt"]
                            and cur["ids"]==d["ids"]!=states["baglam"]["ids"],a+" fiziksel yol")
                st,_,key2,ids2,_ = snapshot(cur)
                row.update({arm+"_state":st,arm+"_choice":key2,arm+"_ids":ids2,arm+"_effect":delta})
            if a in focus:
                details(row,d,prior,w["full_ids"] if panel=="P225" else None,candidates)
            yield row
        require(not lookup,sid+" tüm çiftler hizalı")
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            audit["motor_ties"]==audit["aligned_ties"]==len(expected),"P584 tüm kaynak konumları")


def summarize(rr,guards,arm):
    col = arm+"_effect"
    changed = [r for r in rr if r[col]!=UNCHANGED]
    counts = Counter(r[col] for r in changed)
    marked = {r["address"] for r in changed}
    kept = {k:len(s-marked) for k,s in guards.items()}
    totals = Counter(r[arm+"_state"] for r in rr)
    outside = sum(not r["target"] for r in changed)
    target_gains = sum(r["target"] and r[col]=="kazanım" for r in changed)
    eligible_gains = sum(r["eligible"] and r[col]=="kazanım" for r in changed)
    require(totals==dict(correct=22112+counts["kazanım"]-counts["kayıp"],
                         wrong=297-counts["kazanım"]+counts["kayıp"],bpe=4634,unknown=1297,split=110),
            arm+" tam durum sayımı")
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in changed if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in changed if r["panel"]==p)) for p in ("DEV","P225")}
    return dict(gains=counts["kazanım"],losses=counts["kayıp"],target_gains=target_gains,
                outside=outside,other_wrong=counts["farklı yanlış"],other=counts["diğer değişim"],
                kept=kept,totals=dict(totals),panels=panels,eligible_gains=eligible_gains,
                preservation=kept==PROTECT and not counts["farklı yanlış"] and not counts["diğer değişim"]
                             and not outside)


def evaluate(out,tag,data,tick):
    saved = {x["address"]:x for x in rows(RUN/"kararlar.tsv.gz")}
    focus,expected,guards = cohorts(saved)
    candidates,audit = [],Counter()
    rr = list(measure(out,tag,data,tick,saved,focus,expected,candidates,audit))
    require(Counter(r["baglam_state"] for r in rr)==dict(correct=22112,wrong=297,bpe=4634,
            unknown=1297,split=110),"P583 tabanı")
    targets = [r for r in rr if r["target"]]
    ties = [r for r in rr if r["pair"]]
    require(Counter(r["group"] for r in targets)==GROUPS and len(ties)==6299
            and sum(r["eligible"] for r in targets)==49 and sum(not r["base_in_pair"] for r in targets)==3
            and len(candidates)==104 and sum(x["reference"] for x in candidates)==52,
            "P584 dört grup, iki lider ve kaynak adayı")
    summary = {k:summarize(rr,guards,k) for k in ARMS}
    groups = []
    for name,n in GROUPS.items():
        members = [r for r in targets if r["group"]==name]
        for arm in ARMS:
            c = Counter(r[arm+"_effect"] for r in members)
            require(c["kazanım"]+c["farklı yanlış"]+c[UNCHANGED]==n,name+" etkiler")
            groups.append(dict(group=name,arm=arm,total=n,gains=c["kazanım"],other_wrong=c["farklı yanlış"],
                               held=c[UNCHANGED],eligible=sum(r["eligible"] for r in members)))
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    lost = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_52.tsv":targets,"ikili_6299.tsv.gz":ties,
              "tek_farkli_49.tsv":[r for r in targets if r["eligible"]],
              "degisimler.tsv":changed,"kayiplar.tsv":lost}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_104.tsv",candidates)
    write_table(out/"gruplar.tsv",groups)
    return summary,groups,dict(audit)
