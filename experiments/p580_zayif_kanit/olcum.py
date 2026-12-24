"""Hedefler ve kaynak etiketleri ancak P580 kararları kapandıktan sonra okunur."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import effect, UNCHANGED
from experiments.p579_baglam_ve_koruma.olcum import identity
from .hazirla import RUN, POOL, prev, PROTECT, require, read, rows, stream
from .izler import ARMS, batches, views, seal, signature

FIELDS = ("address","panel","raw","context","reference","a1","subset","shadow_hit","p578_group","previous",
          "P185_state","p571_state","bucket","ek_effect","genis_effect","phrase_id",
          "baglam_state","baglam_choice","baglam_ids","baglam_effect")


def cohorts(saved):
    review = read(prev.HERE / "kosu_incelemesi.json")
    earlier = {r["address"]:r for r in rows(POOL / "kararlar.tsv.gz")}
    require(earlier.keys()==saved.keys() and len(saved)==28450,"P578 ve P579 adresleri")
    parts = review["remaining_234"]
    weak, tied, behind = (set(parts[k]) for k in ("weak_unique","tied","behind"))
    distinct, shared = set(review["weak_distinct"]),set(review["weak_same_ids"])
    require((len(distinct),len(shared),len(weak),len(tied),len(behind))==(8,2,10,178,46)
            and weak==distinct|shared and len(weak|tied|behind)==234
            and weak|tied|behind=={a for a,v in saved.items()
                                   if v["p578_target"]=="True" and v["baglam_state"]=="wrong"},
            "P579 on hedef ve 224 karşılaştırma")
    require({a for a,v in saved.items() if v["baglam_effect"]=="kazanım"}==set(review["gains"]["baglam"])
            and {a for a,v in saved.items() if v["genis_effect"]=="kayıp"}==set(review["losses_prevented"]),
            "P579 kazanım ve önlenen kayıp")
    for a in weak:
        v = earlier[a]
        require(v["ref_unique_top"]=="True" and v["ref_grade"]=="1" and v["why"]=="kanıt zayıf"
                and (v["ref_same_ids"]=="True")== (a in shared)
                and identity(v,"ek")==identity(saved[a],"baglam") and v["reference"]==saved[a]["reference"],
                a+" kayıtlı zayıf aday")
    groups = {a:k for k,ids in (("farklı",distinct),("ortak",shared),("eşit",tied),("geride",behind))
              for a in ids}
    expected = {a for a,v in earlier.items() if v["why"]=="kanıt zayıf"}
    require(len(expected)==1051 and weak<=expected, "P578 kaynakla hizalı tek liderler")
    return groups,expected


def measure(out, tag, data, tick, audit):
    require(read(out / "iz_makbuzu.json")==seal(out,tag),"P580 kapalı karar izi")
    saved = {x["address"]:x for x in rows(RUN / "kararlar.tsv.gz")}
    membership, expected = cohorts(saved)
    refs = {"DEV":dev_reference(), "P225":web_reference()[0]}
    logs = stream(out / "izler.jsonl.gz")
    last = None
    for panel,doc,base,_ in batches(data):
        if panel!=last:
            tick(panel+" · tam kaynak, ayrı okumalar ve korumalar")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" iz sırası")
        outputs = views(base,line["trace"])
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" kapalı diziler")
        compact = {k:archived_web(v) for k,v in outputs.items()} if panel=="P225" else {}
        lookup = {(d["start"],d["end"]):d for d in line["trace"].values()}
        require(len(lookup)==len(line["trace"]),sid+" tekil konum")
        audit["motor_leaders"] += len(lookup)
        for w in refs[panel].pop(sid):
            loc = w["start"],w["end"]
            a = address(panel,sid,*loc)
            b = saved.pop(a)
            d = lookup.pop(loc,None)
            require(w["raw"]==b["raw"] and panel==b["panel"] and bool(d)==(a in expected),
                    a+" P579 kaynak ve zayıf lider")
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            st,_,key,ids,_ = snapshot(states["baglam"])
            require((st,key,ids)==identity(b,"baglam"),a+" P579 seçimi ve kimlikleri")
            group = membership.get(a,"")
            target = group in ("farklı","ortak")
            if d:
                audit["aligned_leaders"] += 1
                require(d["key"]==key and d["alt"]!=key,a+" öneri tabanı")
                if d["same_ids"]:
                    require(not d["arms"],a+" ortak kimlik sabit")
            if target:
                require(d and d["alt"]==b["reference"] and d["same_ids"]==(group=="ortak")
                        and panel=="P225" and d["ids"]==w["full_ids"]
                        and (d["ids"]==states["baglam"]["ids"])==d["same_ids"], a+" hedef okuma")
            row = {k:b[k] for k in FIELDS}
            row["p578_genis_effect"] = row.pop("genis_effect")
            row.update(target=target, group=group, weak=bool(d))
            row["prior_reason"] = d["previous"] if d else ""
            for field in ("alt","ids","same_ids","stable","mode","reason","support","left","right"):
                row[field] = d[field] if d else ""
            for k in ARMS:
                cur = states[k]
                result = effect(states["baglam"],cur)
                if d:
                    require((result!=UNCHANGED)==(k in d["arms"]),a+" "+k+" karar izi")
                    if k in d["arms"]:
                        require(cur["route"]==states["baglam"]["route"]=="MORPH" and cur["choice"]==d["alt"]
                                and cur["ids"]==d["ids"]!=states["baglam"]["ids"],a+" fiziksel değişim")
                st,_,key2,ids2,_ = snapshot(cur)
                row.update({k+"_state":st,k+"_choice":key2,k+"_ids":ids2,k+"_effect":result})
            yield row
        for v in lookup.values():
            for arm in v["arms"]:
                audit[arm+"_unaligned"] += 1
    require(not saved and not any(refs.values()) and next(logs,None) is None
            and audit["aligned_leaders"]==len(expected),"P580 tam kapsam")


def groups(rr):
    g = dict(correct=[r for r in rr if r["baglam_state"]=="correct"],
             blocks=[r for r in rr if r["P185_state"]=="wrong" and r["baglam_state"]=="bpe"],
             history=[r for r in rr if r["subset"] in ("original","additional") and r["shadow_hit"]=="True"],
             prior49=[r for r in rr if r["p571_state"]=="wrong" and r["baglam_state"]=="correct"],
             last14=[r for r in rr if r["baglam_effect"]=="kazanım"],
             spared9=[r for r in rr if r["p578_genis_effect"]=="kayıp"],
             repeats=[r for r in rr if r["phrase_id"]],
             comparison=[r for r in rr if r["group"] in ("eşit","geride")],
             remaining7=[r for r in rr if r["bucket"]=="doğrulanmış rakip" and r["baglam_state"]=="wrong"],
             gaps=[r for r in rr if r["bucket"] in ("parçacık","diğer eksik")],
             same2=[r for r in rr if r["group"]=="ortak"])
    require({k:len(v) for k,v in g.items()}==PROTECT,"P580 koruma grupları")
    require(Counter(r["baglam_state"] for r in g["history"])=={"correct":484,"bpe":5},"489 tarihsel konum")
    return g


def summarize(rr, guards, audit, arm):
    col = arm+"_effect"
    changed = [r for r in rr if r[col]!=UNCHANGED]
    counts = Counter(r[col] for r in changed)
    kept = {k:sum(r[col]==UNCHANGED for r in group) for k,group in guards.items()}
    totals = Counter(r[arm+"_state"] for r in rr)
    gains = sum(r["group"]=="farklı" and r[col]=="kazanım" for r in changed)
    outside = sum(not r["target"] for r in changed)
    unaligned = audit[arm+"_unaligned"]
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in changed if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in changed if r["panel"]==p)) for p in ("DEV","P225")}
    require(kept["same2"]==2 and totals["correct"]==22070+counts["kazanım"]-counts["kayıp"]
            and totals["wrong"]==339-counts["kazanım"]+counts["kayıp"]
            and (totals["bpe"],totals["unknown"],totals["split"])==(4634,1297,110),arm+" sayım")
    return dict(target_gains=gains, gains=counts["kazanım"], losses=counts["kayıp"], outside=outside,
                same_support=sum(arm in r["support"] for r in guards["same2"]),
                other_wrong=counts["farklı yanlış"], other=counts["diğer değişim"],
                unaligned=unaligned, totals=dict(totals), panels=panels, kept=kept,
                preservation=(kept==PROTECT and not counts["farklı yanlış"] and not counts["diğer değişim"]
                              and not outside and not unaligned))


def evaluate(out, tag, data, tick):
    audit = Counter()
    rr = list(measure(out,tag,data,tick,audit))
    require(Counter(r["baglam_state"] for r in rr)==dict(correct=22070,wrong=339,bpe=4634,
            unknown=1297,split=110),"P579 tabanı")
    guards = groups(rr)
    focus = [r for r in rr if r["target"]]
    different = [r for r in focus if r["group"]=="farklı"]
    leaders = [r for r in rr if r["weak"]]
    require((len(focus),len(different),len(leaders))==(10,8,1051),"P580 inceleme kapsamı")
    summary = {k:summarize(rr,guards,audit,k) for k in ARMS}
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    losses = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    for name,group in (("kararlar.tsv.gz",rr),("inceleme_10.tsv",focus),("farkli_8.tsv",different),
            ("ayni_kimlik_2.tsv",guards["same2"]),("karsilastirma_224.tsv",guards["comparison"]),
            ("zayif_liderler.tsv.gz",leaders),("degisimler.tsv",changed),("kayiplar.tsv",losses),
            ("koruma_22070.tsv.gz",guards["correct"]),("engel_27.tsv",guards["blocks"]),
            ("tarihsel_489.tsv",guards["history"]),("onceki_49.tsv",guards["prior49"]),
            ("son_14.tsv",guards["last14"]),("onlenen_9.tsv",guards["spared9"]),
            ("kalan_7.tsv",guards["remaining7"]),("aday_eksik_98.tsv",guards["gaps"]),
            ("sik_sik_10.tsv",guards["repeats"])):
        write_table(out / name,group,list(rr[0]))
    return summary, focus, dict(audit)
