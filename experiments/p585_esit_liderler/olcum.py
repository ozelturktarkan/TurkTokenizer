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
          "physical","tied","lock","level")


def cohorts(saved):
    review = read(prev.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p585"]
    parts = review["remaining_267"]
    expected = {a for a,r in saved.items() if r["tied"]}
    focus = {a:g for g,addresses in plan["groups"].items() for a in addresses}
    pairs,multi = set(plan["pairs"]),set(plan["three_or_more"])
    require(len(saved)==28450 and len(expected)==13374 and Counter(focus.values())==GROUPS
            and set(focus)==set(plan["focus"])==set(parts["tied"])==pairs|multi and set(focus)<=expected
            and len({a.rsplit("/",1)[0] for a in focus})==109
            and Counter(saved[a]["panel"] for a in focus)==dict(DEV=48,P225=66),"P584 ilk sıra")
    require(len(pairs)==22 and len(multi)==92 and not pairs&multi
            and all(saved[a]["tied"]=="2" for a in pairs)
            and all(3<=int(saved[a]["tied"])<=28 for a in multi)
            and sum(int(saved[a]["tied"]) for a in focus)==687,"22 ikili, 92 çoklu ve 687 lider")
    require({a for a,r in saved.items() if r["genis_state"]=="wrong"}==
            {a for addresses in parts.values() for a in addresses},"267 eski yanlış kabul")
    for a,g in focus.items():
        b = saved[a]
        require(b["genis_state"]=="wrong" and b["a1"]=="present"
                and difference(path(b["genis_choice"]),path(b["reference"]))==g,a+" ilk fark ve kaynak")
    guards = dict(correct={a for a,r in saved.items() if r["genis_state"]=="correct"},
                  blocks={a for a,r in saved.items() if r["P185_state"]=="wrong" and r["genis_state"]=="bpe"},
                  history={a for a,r in saved.items() if r["subset"] in ("original","additional")
                           and r["shadow_hit"]=="True"},
                  prior121=set(review["cumulative121"]),last30=set(review["gains"]["genis"]),
                  extra15=set(review["extra_gains"]),source_review=set(plan["source_review"]),
                  locked=set(plan["locked"]),shared=set(plan["shared"]),multiple=set(plan["multiple"]),
                  behind=set(parts["behind"]),same2=set(parts["same_ids"]),prior=set(parts["prior"]),
                  gaps=set(parts["gaps"]),repeats={a for a,r in saved.items() if r["phrase_id"]})
    require({k:len(v) for k,v in guards.items()}==PROTECT and
            guards["extra15"]<=guards["last30"]<=guards["prior121"]<=guards["correct"] and
            Counter(saved[a]["genis_state"] for a in guards["history"])==dict(correct=484,bpe=5),
            "P584 koruma grupları")
    require(guards["locked"]=={a for a in focus if saved[a]["lock"]}
            and guards["shared"]=={a for a in focus if saved[a]["physical"]=="same_ids"}
            and guards["multiple"]=={a for a in focus if saved[a]["physical"]=="multiple"}
            and set(plan["eligible"])==set(focus)-guards["locked"]-guards["shared"]-guards["multiple"]
            and len(set(plan["eligible"]))==107 and guards["source_review"]<=pairs,
            "Tekil yol, çoklu yol, ortak kimlik, ikileme ve kaynak ayrımı")
    return focus,expected,guards


def note(row,d):
    """Yalnız ölçüm sırasında. Kaynak etiketini ve kolların kararını değiştirmez."""
    base,ref = path(d["key"]),path(row["reference"])
    if base.pos=="NOUN" and not base.tags and ref.pos=="NOUN" and ref.tags==("CASE_DAT",) and (
            base.root in (ref.root+"a",ref.root+"e")):
        return "Eksiz ad mı, daha kısa bir kökte yönelme mi? Tamlamayı incele."
    if "POSS_3_SING" in base.tags and "POSS_2_SING" in ref.tags and (
            any(k and "CASE_GEN" in path(k).tags for k in d["left_keys"][:2])):
        return "Açık tamlayan ile kaynak iyelik kişisini karşılaştır."
    if base.pos=="PROPN" and ref.pos=="VERB" and "TAM_IMP" in ref.tags and row["raw"].istitle():
        return "Özel ad ve emir okumasını bağlamda incele."
    if base.pos=="NOUN" and "CASE_DAT" in base.tags and "POSS_1_SING" in ref.tags and (
            d["right_keys"] and d["right_keys"][0] and path(d["right_keys"][0]).root=="al"):
        return "Birleşik eylemde yönelme ile iyelikli okumayı karşılaştır."
    return ""


def details(row,d,prior,web_ids,table):
    a = row["address"]
    key = row["reference"]
    scores = {x["key"]:x for x in d["scores"]}
    leaders = {z["key"]:z for z in prior["scores"]}
    require(len(scores)==int(row["tied"]) and scores.keys()==leaders.keys() and key in scores and
            all(z["paths"]==leaders[k]["paths"] for k,z in scores.items()),a+" ilk sıra")
    paths = scores[key]["paths"]
    physical = ("same_ids" if any(row["p584_ids"]==pack(ids) for ids in paths) else
                "multiple" if len(paths)>1 else "distinct")
    require(paths and (web_ids is None or web_ids in paths) and row["physical"]==physical,a+" kaynak kimliği")
    row.update(ref_support=scores[key]["score"],ref_reason=scores[key]["reason"],ref_paths=paths,
               source_note=note(row,d),ref_shared=any(ids in x["paths"] for k,x in scores.items()
                                                       if k!=key for ids in paths))
    for k,x in scores.items():
        table.append(dict(address=a,group=row["group"],cohort=row["cohort"],raw=row["raw"],key=k,base=k==d["key"],
                          base_in_top=d["base_in_top"],reference=k==key,paths=x["paths"],
                          level=prior["level"],p582_score=leaders[k]["score"],p582_reason=leaders[k]["reason"],
                          support=x["score"],reason=x["reason"],hold=d["hold"],
                          dar=k==row["dar_choice"],genis=k==row["genis_choice"]))


def measure(out,tag,data,tick,saved,focus,expected,candidates,audit):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P585 kapalı kararlar")
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,saved_ties,_,_,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynaklar, eşit adaylar ve koruma grupları")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P585 iz sırası")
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
            require(b["raw"]==w["raw"] and b["panel"]==panel and bool(d)==(a in expected),a+" eşitlik")
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            st,_,key,ids,_ = snapshot(states["p584"])
            require((st,key,ids)==identity(b,"genis"),a+" P584 seçim ve kimlikleri")
            row = {k:b[k] for k in FIELDS}
            row.update({"p584_"+f:b["genis_"+f] for f in ("state","choice","ids","effect")})
            cohort = ("ikili" if b["tied"]=="2" else "çoklu") if a in focus else ""
            row.update(target=a in focus,group=focus.get(a,""),tie=bool(d),cohort=cohort,
                       source_note="",ref_shared="",
                       eligible=a in focus and not b["lock"] and b["physical"]=="distinct",
                       ref_support="",ref_reason="",ref_paths="")
            for name in ("alt","ids","strength","mode","reason","hold","left","right",
                         "base_score","base_reason","base_in_top","scores"):
                row[name] = d[name] if d else ""
            if d:
                audit["aligned_ties"] += 1
                require(d["key"]==key and len(d["scores"])==prior["tied"]==int(b["tied"])>=2,a+" karar izi")
                audit["held_ties"] += bool(d["hold"])
                audit["outside_top"] += not d["base_in_top"]
            for arm in ARMS:
                cur = states[arm]
                delta = effect(states["p584"],cur)
                require((delta!=UNCHANGED)==bool(d and arm in d["arms"]),a+" "+arm+" kapalı etki")
                if delta!=UNCHANGED:
                    require(cur["route"]==states["p584"]["route"]=="MORPH" and cur["choice"]==d["alt"]
                            and cur["ids"]==d["ids"]!=states["p584"]["ids"],a+" fiziksel yol")
                st,_,key2,ids2,_ = snapshot(cur)
                row.update({arm+"_state":st,arm+"_choice":key2,arm+"_ids":ids2,arm+"_effect":delta})
            if a in focus:
                details(row,d,prior,w["full_ids"] if panel=="P225" else None,candidates)
            yield row
        require(not lookup,sid+" tüm eşitlikler hizalı")
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            audit["motor_ties"]==audit["aligned_ties"]==len(expected),"P585 tüm kaynak konumları")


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
    require(totals==dict(correct=22142+counts["kazanım"]-counts["kayıp"],
                         wrong=267-counts["kazanım"]+counts["kayıp"],bpe=4634,unknown=1297,split=110),
            arm+" tam durum sayımı")
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in changed if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in changed if r["panel"]==p)) for p in ("DEV","P225")}
    cohorts = {c:sum(r["cohort"]==c and r[col]=="kazanım" for r in changed) for c in ("ikili","çoklu")}
    return dict(cohorts=cohorts,gains=counts["kazanım"],losses=counts["kayıp"],target_gains=target_gains,
                outside=outside,other_wrong=counts["farklı yanlış"],other=counts["diğer değişim"],
                kept=kept,totals=dict(totals),panels=panels,eligible_gains=eligible_gains,
                preservation=kept==PROTECT and not counts["farklı yanlış"] and not counts["diğer değişim"]
                             and not outside)


def evaluate(out,tag,data,tick):
    saved = {x["address"]:x for x in rows(RUN/"kararlar.tsv.gz")}
    focus,expected,guards = cohorts(saved)
    candidates,audit = [],Counter()
    rr = list(measure(out,tag,data,tick,saved,focus,expected,candidates,audit))
    require(Counter(r["p584_state"] for r in rr)==dict(correct=22142,wrong=267,bpe=4634,
            unknown=1297,split=110),"P584 tabanı")
    targets = [r for r in rr if r["target"]]
    ties = [r for r in rr if r["tie"]]
    pairs = [r for r in targets if r["cohort"]=="ikili"]
    multi = [r for r in targets if r["cohort"]=="çoklu"]
    notes = [r for r in targets if r["source_note"]]
    require(Counter(r["group"] for r in targets)==GROUPS and len(ties)==13374 and
            (len(pairs),len(multi))==(22,92) and sum(r["eligible"] for r in targets)==107
            and len(candidates)==687 and sum(x["reference"] for x in candidates)==114 and
            sum(not r["base_in_top"] for r in targets)==3,"P585 dört grup ve kaynak adayları")
    audit["source_review"] = len(notes)
    audit["shared_with_leader"] = sum(r["ref_shared"] for r in targets)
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
    tables = {"kararlar.tsv.gz":rr,"inceleme_114.tsv":targets,"esitlikler_13374.tsv.gz":ties,
              "tek_farkli_107.tsv":[r for r in targets if r["eligible"]],"ikili_22.tsv":pairs,
              "coklu_92.tsv":multi,"kaynak_inceleme.tsv":notes,"degisimler.tsv":changed,"kayiplar.tsv":lost}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_687.tsv",candidates)
    write_table(out/"gruplar.tsv",groups)
    return summary,groups,dict(audit)
