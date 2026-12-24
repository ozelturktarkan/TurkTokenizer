"""Karar izi kapandıktan sonra adayları, kaynakları ve korumaları denetle."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import effect, UNCHANGED
from experiments.p579_baglam_ve_koruma.olcum import identity
from .hazirla import RUN, prev, PROTECT, GROUPS, PHYSICAL, TABLES, require, read, rows, stream
from experiments.p578_tum_adaylar.kural import difference, path
from .izler import ARMS, batches, views, seal, signature

FIELDS = ("address","panel","sentence","raw","context","reference","a1","subset","shadow_hit",
          "P185_state","p571_state","bucket","phrase_id","tied")
LABELS = dict(tied="İlk sırada eşit",behind="Kaynak geride",same_ids="Eski ortak diziler",prior="Eski alternatifler")


def cohorts(saved):
    review = read(prev.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p587"]
    focus = {a:k for k,items in plan["groups"].items() for a in items}
    require(len(saved)==28450 and Counter(focus.values())==GROUPS and
            set(focus)==set(plan["focus"]) and len({a.rsplit("/",1)[0] for a in focus})==139
            and Counter(saved[a]["panel"] for a in focus)==dict(DEV=75,P225=72),"P586 hedef grupları")
    require(set(focus)=={a for a,b in saved.items() if b["baglam_state"]=="wrong" and b["a1"]=="present"}
            and set(plan["gaps"])=={a for a,b in saved.items() if b["baglam_state"]=="wrong" and b["a1"]=="absent"},
            "A1 kaynağı olan 147 ve eksik 98")
    ne = set(plan["ne_alaka"])
    require(len(ne)==1 and all(focus[a]=="behind" and saved[a]["raw"].lower()=="ne"
            and "[ne] alaka" in saved[a]["context"].lower() for a in ne),"Ne alaka konumu")
    guards = dict(correct={a for a,r in saved.items() if r["baglam_state"]=="correct"},
                  blocks={a for a,r in saved.items() if r["P185_state"]=="wrong" and r["baglam_state"]=="bpe"},
                  history={a for a,r in saved.items() if r["subset"] in ("original","additional")
                           and r["shadow_hit"]=="True"},
                  prior143=set(review["cumulative143"]),last5=set(plan["last5"]),prior19=set(plan["previous19"]),
                  ne_correct={a for a,r in saved.items() if r["raw"].lower()=="ne" and r["baglam_state"]=="correct"},
                  ne_unknown={a for a,r in saved.items() if r["raw"].lower()=="ne" and r["baglam_state"]=="unknown"},
                  gaps=set(plan["gaps"]),repeats={a for a,r in saved.items() if r["phrase_id"]})
    require({k:len(v) for k,v in guards.items()}==PROTECT and
            guards["last5"]|guards["prior19"]|guards["prior143"]<=guards["correct"] and
            not guards["gaps"]&focus.keys() and
            Counter(saved[a]["baglam_state"] for a in guards["history"])==dict(correct=484,bpe=5),
            "P586 koruma adresleri")
    return focus,ne,guards


def physical(paths,ids):
    if any(pack(p)==ids for p in paths):
        return "shared"
    return "multiple" if len(paths)>1 else "distinct"


def review_note(row,d,prior):
    """Yalnız kapalı kararlar ölçülürken kaynakla yeniden okunacak örnekleri işaretle."""
    if row["address"] in prior:
        return "P585 kaynak incelemesi"
    src,base = path(row["reference"]),path(d["key"])
    if base.pos=="VERB" and base.end=="ADJ" and src.end=="NOUN" and base.root==src.root and base.tags==src.tags:
        return "Sıfat-fiil ile adlaşma için sağ başı kontrol et"
    if "POSS_2_SING" in src.tags and "POSS_3_SING" in base.tags:
        return "İkinci kişi için açık tamlayan var mı?"
    if "TAM_IMP" in src.tags and base.pos=="PROPN":
        return "Özel ad ve emir"
    if row["phrase_id"] or d["lock"]=="ikileme kontrolü":
        return "İkilemenin iki parçasını birlikte incele"
    if src.pos=="PRON" and base.pos=="DET" and d["right_keys"] and d["right_keys"][0]:
        return "Gösterme zamiri veya ad belirleyicisi"
    return ""


def details(row,d,p,web_ids,table,prior):
    a,ref = row["address"],row["reference"]
    scores = {s["key"]:s for s in d["scores"]}
    require(ref in scores and d["key"] in scores,a+" aday kapsamı")
    paths = scores[ref]["paths"]
    require(paths and (web_ids is None or web_ids in paths),a+" kaynak yolu")
    row.update(physical=physical(paths,row["p586_ids"]),ref_paths=paths,ref_grade=scores[ref]["grade"],
               ref_local=scores[ref]["local"],ref_hint=scores[ref]["hint"],
               source_note=review_note(row,d,prior),first_diff=difference(path(d["key"]),path(ref)))
    for x in p["choices"]:
        k = x["key"]
        z = scores[k]
        require(x["paths"]==z["paths"] and x["grade"]==z["grade"],a+" aday ve puan")
        table.append(dict(address=a,group=row["group"],raw=row["raw"],key=k,paths=x["paths"],
                          p586=k==d["key"],reference=k==ref,old_grade=x["grade"],old_reason=x["reason"],
                          local=z["local"],local_reason=z["local_reason"],hint=z["hint"],
                          hint_reason=z["hint_reason"],lock=d["lock"],yerel=k==row["yerel_choice"],
                          ipucu=k==row["ipucu_choice"]))


def measure(out,tag,data,tick,saved,focus,ne,candidates,unmatched,audit):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P587 kapalı kararlar")
    prior = set(read(prev.prev.HERE/"kosu_incelemesi.json")["proposed_p586"]["source_review"])
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,pool,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynak, fiziksel yollar ve korumalar")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P587 iz sırası")
        outputs = views(base,line["trace"])
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" kapalı kimlikler")
        compact = {k:archived_web(v) for k,v in outputs.items()} if panel=="P225" else {}
        lookup = {(d["start"],d["end"]):(d,pool[j]) for j,d in line["trace"].items()}
        require(len(lookup)==len(line["trace"]),sid+" tekil birimler")
        audit["accepted"] += len(lookup)
        for w in refs[panel].pop(sid):
            loc = w["start"],w["end"]
            a = address(panel,sid,*loc)
            b = saved.pop(a)
            d,p = lookup.pop(loc,(None,None))
            require(b["raw"]==w["raw"] and b["panel"]==panel and
                    bool(d)==(b["baglam_state"] in {"correct","wrong","unknown"}),a+" kabul hizası")
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            state,_,key,ids,_ = snapshot(states["p586"])
            require((state,key,ids)==identity(b,"baglam"),a+" P586 seçim ve kimlikleri")
            row = {k:b[k] for k in FIELDS}
            row.update({"p586_"+f:b["baglam_"+f] for f in ("state","choice","ids","effect")})
            row.update(target=a in focus,group=focus.get(a,""),ne_alaka=a in ne,physical="",ref_paths="",
                       ref_grade="",ref_local="",ref_hint="",source_note="",first_diff="")
            for name in ("lock","hints","left","right","left_keys","right_keys","hints_left","hints_right"):
                row[name] = d[name] if d else ""
            if d:
                require(d["key"]==key and d["raw"]==b["raw"],a+" kapalı seçim")
                audit["aligned"] += 1
                audit["locked"] += bool(d["lock"])
            for arm in ARMS:
                cur = states[arm]
                delta = effect(states["p586"],cur)
                vote = d["decisions"][arm] if d else {}
                if state!="split":
                    require((delta!=UNCHANGED)==bool(vote.get("arms")),a+" "+arm+" kapalı etki")
                if d and delta!=UNCHANGED:
                    require(cur["route"]==states["p586"]["route"]=="MORPH" and cur["choice"]==vote["alt"]
                            and cur["ids"]==vote["ids"]!=states["p586"]["ids"],a+" fiziksel yol")
                st,_,key2,ids2,_ = snapshot(cur)
                row.update({arm+"_state":st,arm+"_choice":key2,arm+"_ids":ids2,arm+"_effect":delta})
                row.update({arm+"_"+f:vote.get(f,"") for f in ("mode","reason","alt","strength")})
            if a in focus:
                details(row,d,p,w["full_ids"] if panel=="P225" else None,candidates,prior)
            yield row
        for loc,(d,p) in lookup.items():
            rec = dict(address=address(panel,sid,*loc),raw=d["raw"],key=d["key"])
            for arm in ARMS:
                rec[arm] = bool(d["decisions"][arm]["arms"])
                audit[arm+"_unaligned"] += rec[arm]
            unmatched.append(rec)
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            (audit["accepted"],audit["aligned"],len(unmatched))==(23708,23706,2),"P587 tüm kaynak konumları")


def summarize(rr,guards,arm,audit):
    col = arm+"_effect"
    changed = [r for r in rr if r[col]!=UNCHANGED]
    counts = Counter(r[col] for r in changed)
    marked = {r["address"] for r in changed}
    kept = {k:len(s-marked) for k,s in guards.items()}
    totals = Counter(r[arm+"_state"] for r in rr)
    outside = sum(not r["target"] for r in changed)
    unaligned = audit[arm+"_unaligned"]
    target_gains = sum(r["target"] and r[col]=="kazanım" for r in changed)
    require(totals==dict(correct=22164+counts["kazanım"]-counts["kayıp"],
                         wrong=245-counts["kazanım"]+counts["kayıp"],bpe=4634,unknown=1297,split=110),
            arm+" durum sayımı")
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in changed if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in changed if r["panel"]==p)) for p in ("DEV","P225")}
    return dict(gains=counts["kazanım"],losses=counts["kayıp"],target_gains=target_gains,
                outside=outside,other_wrong=counts["farklı yanlış"],other=counts["diğer değişim"],
                kept=kept,totals=dict(totals),panels=panels,unaligned=unaligned,
                preservation=kept==PROTECT and not counts["farklı yanlış"] and not counts["diğer değişim"]
                             and not outside and not unaligned)


def evaluate(out,tag,data,tick):
    saved = {x["address"]:x for x in rows(RUN/"kararlar.tsv.gz")}
    focus,ne,guards = cohorts(saved)
    candidates,unmatched,audit = [],[],Counter()
    rr = list(measure(out,tag,data,tick,saved,focus,ne,candidates,unmatched,audit))
    require(Counter(r["p586_state"] for r in rr)==dict(correct=22164,wrong=245,bpe=4634,
            unknown=1297,split=110),"P586 tabanı")
    targets = [r for r in rr if r["target"]]
    notes = [r for r in targets if r["source_note"]]
    require(Counter(r["group"] for r in targets)==GROUPS and Counter(r["physical"] for r in targets)==PHYSICAL
            and len(candidates)==949 and sum(z["reference"] for z in candidates)==147,"P587 aday grupları")
    audit["source_review"] = len(notes)
    summary = {k:summarize(rr,guards,k,audit) for k in ARMS}
    groups = []
    for field,labels in (("group",GROUPS),("physical",PHYSICAL)):
        for name,n in labels.items():
            members = [r for r in targets if r[field]==name]
            for arm in ARMS:
                c = Counter(r[arm+"_effect"] for r in members)
                require(c["kazanım"]+c["farklı yanlış"]+c[UNCHANGED]==n,name+" etkiler")
                groups.append(dict(field=field,group=name,arm=arm,total=n,gains=c["kazanım"],
                                   other_wrong=c["farklı yanlış"],held=c[UNCHANGED],
                                   shared_votes=sum(r[arm+"_mode"]=="ortak dizi" for r in members)))
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    removed = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    special = [r for r in targets if r["ne_alaka"]]
    for arm in ARMS:
        z = special[0]
        summary[arm]["ne_alaka"] = {k:z[arm+"_"+k] for k in ("effect","state","choice","reason","mode")}
    tables = {"kararlar.tsv.gz":rr,"inceleme_147.tsv":targets,"degisimler.tsv":changed,"kayiplar.tsv":removed,
              "ne_alaka.tsv":special,"kaynak_inceleme.tsv":notes}
    for k,name in (("shared","ortak_dizi_12.tsv"),("multiple","coklu_yol_9.tsv"),("distinct","tek_farkli_126.tsv")):
        tables[name] = [r for r in targets if r["physical"]==k]
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_949.tsv",candidates)
    write_table(out/"hizasiz_2.tsv",unmatched)
    write_table(out/"gruplar.tsv",groups)
    return summary,groups,dict(audit)
