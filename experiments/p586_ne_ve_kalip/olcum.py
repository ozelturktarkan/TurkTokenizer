"""Karar izi kapandıktan sonra adayları, kaynakları ve korumaları denetle."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import effect, UNCHANGED
from experiments.p579_baglam_ve_koruma.olcum import identity
from .hazirla import RUN, prev, PROTECT, GROUPS, TABLES, require, read, rows, stream
from .izler import ARMS, batches, views, seal, signature

FIELDS = ("address","panel","sentence","raw","context","reference","a1","subset","shadow_hit",
          "P185_state","p571_state","bucket","phrase_id","tied","p584_state","p584_choice","p584_ids")


def cohorts(saved):
    review = read(prev.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p586"]
    focus = {a for a,r in saved.items() if r["raw"].lower()=="ne"}
    lost = set(plan["losses"])
    gains = set(plan["gains"])
    old = {a for a,r in saved.items() if identity(r,"p584")!=identity(r,"genis")}
    require(len(saved)==28450 and focus==set(plan["ne"]) and
            Counter(saved[a]["raw"] for a in focus)==GROUPS and
            Counter(saved[a]["panel"] for a in focus)==dict(DEV=68,P225=14) and
            len({a.rsplit("/",1)[0] for a in focus})==74 and
            sum(bool(saved[a]["tied"]) for a in focus)==36,"82 ne ve 74 cümle")
    require(old==set(plan["focus"])==lost|gains and len(old)==21 and len(lost)==2 and
            lost=={a for a in old if saved[a]["genis_effect"]=="kayıp"} and
            gains=={a for a in old if saved[a]["genis_effect"]=="kazanım"} and lost<=focus and
            len(old&focus)==3,"P585 değişimleri")
    wrong = {a for a in focus if saved[a]["genis_state"]=="wrong"}
    guards = dict(correct={a for a,r in saved.items() if r["genis_state"]=="correct"},
                  blocks={a for a,r in saved.items() if r["P185_state"]=="wrong" and r["genis_state"]=="bpe"},
                  history={a for a,r in saved.items() if r["subset"] in ("original","additional")
                           and r["shadow_hit"]=="True"},
                  prior140=set(review["cumulative140"]),last19=gains,extra10=set(review["extra_gains"]),
                  conjunction=set(plan["new_conjunction"]),contrasts=set(plan["contrasts"]),
                  ne_correct={a for a in focus if saved[a]["genis_state"]=="correct"},
                  unknown={a for a in focus if saved[a]["genis_state"]=="unknown"},
                  source_review=set(plan["source_review"]),gaps=set(review["remaining_250"]["gaps"]))
    require({k:len(v) for k,v in guards.items()}==PROTECT and
            guards["extra10"]<=gains<=guards["prior140"]<=guards["correct"] and
            guards["conjunction"]==gains&focus and len(wrong)==6 and lost<=wrong and
            not guards["contrasts"]&focus and
            Counter(saved[a]["genis_state"] for a in guards["history"])==dict(correct=484,bpe=5),
            "P585 korumaları ve ne dağılımı")
    return focus,lost,wrong-lost,guards


def measure(out,tag,data,tick,saved,focus,lost,other,candidates,audit):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P586 kapalı kararlar")
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,prior,base,_,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynak ve karar karşılaştırması")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P586 iz sırası")
        outputs = views(base,line["trace"])
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" kapalı kimlikler")
        compact = {k:archived_web(v) for k,v in outputs.items()} if panel=="P225" else {}
        lookup = {(d["start"],d["end"]):d for d in line["trace"].values()}
        require(len(lookup)==len(line["trace"]),sid+" tekil birimler")
        audit["focus_sentences"] += bool(lookup)
        for w in refs[panel].pop(sid):
            loc = w["start"],w["end"]
            a = address(panel,sid,*loc)
            b = saved.pop(a)
            d = lookup.pop(loc,None)
            require(b["raw"]==w["raw"] and b["panel"]==panel and bool(d)==(a in focus),a+" ne kapsamı")
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            st,_,key,ids,_ = snapshot(states["p585"])
            require((st,key,ids)==identity(b,"genis"),a+" P585 seçim ve kimlikleri")
            row = {k:b[k] for k in FIELDS}
            row.update({"p585_"+f:b["genis_"+f] for f in ("state","choice","ids","effect")})
            row.update(target=a in focus,recover=a in lost,other_wrong=a in other,
                       p585_reason=b["reason"],p585_mode=b["mode"])
            for name in ("alt","ids","mode","family","wanted","reason","hint","left","right","left_keys","right_keys"):
                row[name] = d[name] if d else ""
            if d:
                audit["positions"] += 1
                require(d["key"]==key and d["old"]==b["p584_choice"] and
                        pack(d["old_ids"])==b["p584_ids"],a+" P584 ve P585 kararı")
                if b["a1"]=="present":
                    paths = d["candidates"][b["reference"]]
                    require(paths and (panel!="P225" or w["full_ids"] in paths),a+" kaynak adayının fiziksel yolu")
            for arm in ARMS:
                cur = states[arm]
                delta = effect(states["p585"],cur)
                require((delta!=UNCHANGED)==bool(d and arm in d["arms"]),a+" "+arm+" kapalı etki")
                if delta!=UNCHANGED:
                    require(cur["route"]==states["p585"]["route"]=="MORPH" and cur["choice"]==d["alt"]
                            and cur["ids"]==d["ids"]!=states["p585"]["ids"],a+" fiziksel yol")
                st,_,key2,ids2,_ = snapshot(cur)
                row.update({arm+"_state":st,arm+"_choice":key2,arm+"_ids":ids2,arm+"_effect":delta})
            if d:
                for k,paths in d["candidates"].items():
                    candidates.append(dict(address=a,raw=w["raw"],key=k,paths=paths,family=d["family"],
                         p584=k==d["old"],p585=k==key,kalip=k==row["kalip_choice"],baglam=k==row["baglam_choice"],
                         reference=(k==b["reference"] if b["a1"]=="present" else ""),reason=d["reason"]))
            yield row
        require(not lookup,sid+" bütün ne konumları hizalı")
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            audit["positions"]==82 and audit["focus_sentences"]==74,"P586 tüm kaynak konumları")


def summarize(rr,guards,lost,arm):
    col = arm+"_effect"
    changed = [r for r in rr if r[col]!=UNCHANGED]
    counts = Counter(r[col] for r in changed)
    marked = {r["address"] for r in changed}
    kept = {k:len(s-marked) for k,s in guards.items()}
    totals = Counter(r[arm+"_state"] for r in rr)
    outside = sum(not r["target"] for r in changed)
    recovered = sum(r["address"] in lost and r[col]=="kazanım" and identity(r,arm)==identity(r,"p584")
                    for r in changed)
    extra = sum(r["other_wrong"] and r[col]=="kazanım" for r in changed)
    require(totals==dict(correct=22159+counts["kazanım"]-counts["kayıp"],
                         wrong=250-counts["kazanım"]+counts["kayıp"],bpe=4634,unknown=1297,split=110)
            and recovered+extra==counts["kazanım"],arm+" durum ve geri kazanım")
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in changed if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in changed if r["panel"]==p)) for p in ("DEV","P225")}
    return dict(gains=counts["kazanım"],losses=counts["kayıp"],recovered=recovered,extra=extra,
                outside=outside,other_wrong=counts["farklı yanlış"],other=counts["diğer değişim"],
                kept=kept,totals=dict(totals),panels=panels,
                focus=dict(Counter(r[arm+"_state"] for r in rr if r["target"])),
                preservation=kept==PROTECT and not counts["farklı yanlış"] and not counts["diğer değişim"]
                             and not outside)


def evaluate(out,tag,data,tick):
    saved = {x["address"]:x for x in rows(RUN/"kararlar.tsv.gz")}
    focus,lost,other,guards = cohorts(saved)
    candidates,audit = [],Counter()
    rr = list(measure(out,tag,data,tick,saved,focus,lost,other,candidates,audit))
    require(Counter(r["p585_state"] for r in rr)==dict(correct=22159,wrong=250,bpe=4634,
            unknown=1297,split=110),"P585 tabanı")
    targets = [r for r in rr if r["target"]]
    require(Counter(r["raw"] for r in targets)==GROUPS and len(candidates)==507 and
            sum(c["reference"] is True for c in candidates)==77,"P586 ne adayları")
    summary = {k:summarize(rr,guards,lost,k) for k in ARMS}
    groups = []
    for field,labels in (("raw",GROUPS),("family",sorted({r["family"] for r in targets}))):
        for name in labels:
            members = [r for r in targets if r[field]==name]
            for arm in ARMS:
                c = Counter(r[arm+"_effect"] for r in members)
                groups.append(dict(field=field,group=name,arm=arm,total=len(members),gains=c["kazanım"],
                                   losses=c["kayıp"],held=c[UNCHANGED],other=len(members)-c[UNCHANGED]-c["kazanım"]-c["kayıp"]))
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    removed = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_82.tsv":targets,"degisimler.tsv":changed,"kayiplar.tsv":removed,
              "p585_degisiklik_21.tsv":[r for r in rr if r["address"] in (lost|guards["last19"])],
              "geri_alma_2.tsv":[r for r in targets if r["recover"]],
              "diger_yanlis_4.tsv":[r for r in targets if r["other_wrong"]]}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_507.tsv",candidates)
    write_table(out/"gruplar.tsv",groups)
    return summary,groups,dict(audit)
