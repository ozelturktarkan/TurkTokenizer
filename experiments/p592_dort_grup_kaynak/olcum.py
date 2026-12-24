"""Kaynak çözümlemeyi ve sıralı token dizisini kapalı izlerde birbirinden bağımsız ölç."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web, canonical
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import effect, UNCHANGED
from experiments.p579_baglam_ve_koruma.olcum import identity
from experiments.p587_dort_grup.olcum import FIELDS
from .hazirla import RUN,prev,PROTECT,BASE,GROUPS,TABLES,ARMS,SYSTEMS,require,read,rows,stream
from .izler import batches,views,seal,signature,choice_signature
from experiments.p590_fiil_ve_token.kural import owners,path
from experiments.p590_fiil_ve_token.olcum import metrics, matches, reference_ids
from .kural import Word, group as classify
from .hazirla import HERE,SCOPE



CATEGORIES = dict(S="Olası kaynak hatası",G="Gösterim farkı",B="Belirsiz bağlam",
                  I="Her iki okuma da tartışmalı",Y="Kaynak yönünde kanıt")


def cohorts(saved):
    review = read(prev.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p592"]
    def select(fn):
        return {a for a,b in saved.items() if fn(b)}
    focus = set(plan["focus"])
    groups = {k:set(v) for k,v in plan["groups"].items()}
    wrong = select(lambda b:b["genis_state"]=="wrong")
    require(len(saved)==28450 and Counter(b["genis_state"] for b in saved.values())==BASE
            and {k:len(v) for k,v in groups.items()}==GROUPS and set().union(*groups.values())==focus
            and len(focus)==64 and focus==select(lambda b:b["genis_state"]=="wrong"
                and b["a1"]=="present" and b["genis_token"]=="False")
            and len({(saved[a]["panel"],saved[a]["sentence"]) for a in focus})==61
            and Counter(saved[a]["panel"] for a in focus)==dict(DEV=43,P225=21),
            "P591 kapsam ve kaynak grupları")
    guards = dict(correct=select(lambda b:b["genis_state"]=="correct"),
                  token=select(lambda b:b["genis_token"]=="True"),
                  gains=select(lambda b:b["genis_effect"]=="kazanım"),
                  flagged=select(lambda b:b["genis_effect"]=="kazanım" and b["genis_note"]),
                  prior2=select(lambda b:b["p590_effect"]=="kazanım"),
                  prior19=select(lambda b:b["p589_effect"]=="kazanım"),
                  prior41=select(lambda b:b["p587_effect"]=="kazanım"),
                  recovered=select(lambda b:b["p588_effect"]=="kazanım"),
                  blocks=select(lambda b:b["P185_state"]=="wrong" and b["genis_state"]=="bpe"),
                  history=select(lambda b:b["shadow_hit"]=="True" and b["subset"] in ("original","additional")),
                  gaps=select(lambda b:b["genis_state"]=="wrong" and b["a1"]=="absent"),
                  multiple=select(lambda b:b["genis_state"]=="wrong" and b["a1"]=="present" and not b["genis_token"]))
    require({k:len(v) for k,v in guards.items()}==PROTECT and
            all(guards[k]==set(plan[k]) for k in ("gains","prior2","prior19","prior41","recovered","gaps","multiple"))
            and guards["flagged"]==set(plan["flagged_gains"])<guards["gains"]
            and guards["gains"]|guards["prior2"]|guards["prior19"]|guards["prior41"]|guards["recovered"]<=guards["correct"]
            and Counter(saved[a]["genis_state"] for a in guards["history"])==dict(correct=484,bpe=5)
            and wrong==focus|guards["gaps"]|guards["multiple"],"P591 koruma listeleri")
    draft = read(HERE/"kaynak.json")
    notes = draft["items"]
    mapping = {a:k for k,items in groups.items() for a in items}
    require(draft["run"]==RUN.name and draft["author"]=="Codex" and set(notes)==focus,"İnceleme listesi")
    for a,z in notes.items():
        b = saved[a]
        require(z["category"] in CATEGORIES and z["reason"] and z["group"]==mapping[a]
                and (z["raw"],z["reference"],z["baseline"])==(b["raw"],b["reference"],b["genis_choice"]),
                a+" kaynak inceleme kimliği")
        if mapping[a]!="repeats":
            require(mapping[a]==classify(Word(b["raw"],z["baseline"]),Word(b["raw"],z["reference"])),
                    a+" kök, tür veya ek ayrımı")
    return mapping,guards,notes


def details(row,d,scores,paths,ref_ids,candidates):
    a,ref = row["address"],row["reference"]
    by_seq = owners(scores)
    require(ref_ids and paths.get(ref)==[ref_ids] and ref_ids!=d["ids"] and d["ids"] in paths[d["key"]],
            a+" kaynak adayı ve dizi")
    row.update(candidate_count=len(scores),sequence_count=len(by_seq),ref_owners=len(by_seq[tuple(ref_ids)]),
               old_pos=path(d["key"]).end,reference_pos=path(ref).end)
    for x in scores:
        k = x["key"]
        p = path(k)
        item = dict(address=a,raw=row["raw"],group=row["group"],key=k,root=p.root,pos=p.pos,
                    chain=p.chain,end=p.end,paths=x["paths"],shares_ref_ids=ref_ids in x["paths"],
                    reference_match=k==ref)
        for arm in SYSTEMS:
            item[arm+"_chosen"] = row[arm+"_choice"]==k
        candidates.append(item)


def measure(out,data,tick,saved,groups,notes,candidates,unmatched,audit):
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,archive,pool,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynak çözümlemesi, token dizisi ve korumalar")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P592 iz sırası")
        trace = line["trace"]
        outputs = views(base,trace)
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" kapalı kimlikler")
        require({k:choice_signature(v) for k,v in outputs.items()}==line["choice_hashes"],sid+" kapalı seçim ve dizi")
        audit["sentences"] += 1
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
                    bool(d)==(b["genis_state"] in ("correct","wrong","unknown")),a+" kabul hizası")
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            state,_,key,ids,_ = snapshot(states["p591"])
            require((state,key,ids)==identity(b,"genis"),a+" P591 geniş doğrulaması")
            group = groups.get(a,"")
            row = {k:b[k] for k in FIELDS}
            row.update(target=bool(group),group=group,source_note=b["source_note"],
                       ref_ids="",token_source="",candidate_count="",sequence_count="",ref_owners="",
                       category=notes.get(a,{}).get("category",""),review_note=notes.get(a,{}).get("reason",""),
                       old_pos="",reference_pos="",p591_effect=b["genis_effect"],
                       p591_mode=b["genis_mode"],p591_reason=b["genis_reason"])
            for f in ("state","effect"):
                for p in ("p587","p588","p589","p590"):
                    row[p+"_"+f] = b[p+"_"+f]
            ref_ids = ref = None
            if d:
                require(d["key"]==key and pack(d["ids"])==ids and d["raw"]==b["raw"],a+" kapalı seçim")
                audit["aligned"] += 1
                scores = archive[j]["scores"]
                paths = {x["key"]:x["paths"] for x in scores}
                require(len(paths)==d["candidates"] and d["ids"] in paths[key],a+" iz kapsamı")
                if state in ("correct","wrong"):
                    ref = b["reference"]
                    source = w["gold_key"] if panel=="DEV" else canonical(w["key"])
                    require(ref and ref==source,a+" referans anahtarı")
                    ref_ids,label = reference_ids(panel,ref,paths,w.get("full_ids"))
                    row.update(ref_ids=ref_ids or "",token_source=label)
            for arm,cur in states.items():
                st,_,key2,ids2,_ = snapshot(cur)
                morph,token = matches(cur["choice"],cur["ids"],ref,ref_ids)
                row.update({arm+"_state":st,arm+"_choice":key2,arm+"_ids":ids2,
                            arm+"_morph":morph,arm+"_token":token})
                if arm=="p591":
                    require((str(token) if token is not None else "")==b["genis_token"] and
                            (str(morph) if morph is not None else "")==b["genis_morph"],a+" P591 iki ölçüt")
                    continue
                require(cur["route"]==states["p591"]["route"],a+" yönlendirme")
                delta = effect(states["p591"],cur)
                vote = d["decisions"][arm] if d else {}
                if state!="split":
                    require((delta!=UNCHANGED)==bool(vote.get("arms")),a+" "+arm+" kapalı etki")
                if d and delta!=UNCHANGED:
                    require(cur["route"]==states["p591"]["route"]=="MORPH" and key2==vote["alt"]
                            and cur["ids"]==vote["ids"]!=states["p591"]["ids"]
                            and paths[key2]==[cur["ids"]],a+" fiziksel yol")
                row[arm+"_effect"] = delta
                row.update({arm+"_"+f:vote.get(f,"") for f in ("mode","reason","alt","strength","family","partner","hint")})
            if group:
                require(d and ref and ref_ids,a+" ölçülebilir aday ve dizi")
                details(row,d,scores,paths,ref_ids,candidates)
            yield row
        for loc,j in lookup.items():
            rec = dict(address=address(panel,sid,*loc),raw=trace[j]["raw"],key=base[int(j)]["chosen"])
            for arm in ARMS:
                rec[arm] = outputs[arm][int(j)]!=base[int(j)]
                audit[arm+"_unaligned"] += int(rec[arm])
            unmatched.append(rec)
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            (audit["accepted"],audit["aligned"],len(unmatched))==(23708,23706,2),"P592 kaynak kapsamı")


def summarize(rr,guards,arm,audit):
    col = arm+"_effect"
    changed = [r for r in rr if r[col]!=UNCHANGED]
    counts = Counter(r[col] for r in changed)
    changed_ids = {r["address"] for r in changed}
    kept = {k:len(s-changed_ids) for k,s in guards.items()}
    lost_ids = {r["address"] for r in rr if r["address"] in guards["token"] and
                (r[arm+"_ids"]!=r["p591_ids"] or r[arm+"_token"] is not True)}
    kept["token"] = len(guards["token"]-lost_ids)
    gained = sum(r["p591_token"] is False and r[arm+"_token"] is True for r in rr)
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
                outside=outside,other_wrong=counts["farklı yanlış"],other=counts["diğer değişim"],
                token_losses=len(lost_ids),token_gains=gained,
                suspect_gains=sum(r["category"]=="S" and r[col]=="kazanım" for r in changed),
                kept=kept,totals=dict(totals),panels=panels,unaligned=unaligned,preservation=safe)


def evaluate(out,tag,data,tick):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P592 kapalı kararlar")
    saved = {r["address"]:r for r in rows(RUN/"kararlar.tsv.gz")}
    groups,guards,notes = cohorts(saved)
    candidates,unmatched,audit = [],[],Counter()
    rr = list(measure(out,data,tick,saved,groups,notes,candidates,unmatched,audit))
    focus = [r for r in rr if r["target"]]
    scopes = dict(focus=focus)
    for k in GROUPS:
        scopes[k] = [r for r in focus if r["group"]==k]
    for k in CATEGORIES:
        scopes[k] = [r for r in focus if r["category"]==k]
    require(len(rr)==28450 and audit["sentences"]==2497 and len(focus)==64
            and len(candidates)==393 and Counter(z["group"] for z in candidates)==SCOPE["by_group"]
            and all(Counter(z["address"] for z in candidates if z[k])==Counter(list(groups))
                    for k in ("reference_match",*(arm+"_chosen" for arm in SYSTEMS)))
            and Counter(r["ref_owners"] for r in focus)=={1:57,2:7},"P592 aday ve yol sayıları")
    audit["source_categories"] = dict(Counter(r["category"] for r in focus))
    audit["ref_shared"] = sum(r["ref_owners"]>1 for r in focus)
    audit["ref_id_candidates"] = sum(c["shares_ref_ids"] for c in candidates)
    scopes.update(DEV=[r for r in rr if r["panel"]=="DEV"],P225=[r for r in rr if r["panel"]=="P225"],
                  all_positions=rr)
    results = [metrics(members,arm,k) for k,members in scopes.items() for arm in SYSTEMS]
    summary = {k:summarize(rr,guards,k,audit) for k in ARMS}
    for z in results:
        k,arm = z["scope"],z["arm"]
        if k in ("focus",*GROUPS,*CATEGORIES):
            require(z["total"]==z["morph_total"]==z["token_total"] and
                    (arm!="p591" or z["morph_ok"]==z["token_ok"]==0),"P592 odak ölçütleri")
        if k=="all_positions":
            totals = BASE if arm=="p591" else summary[arm]["totals"]
            delta = 0 if arm=="p591" else summary[arm]["token_gains"]-summary[arm]["token_losses"]
            require((z["morph_total"],z["morph_ok"],z["token_total"],z["token_ok"])==
                    (22409,totals["correct"],21781,21663+delta),"P592 genel ölçütler")
        if k=="focus" and arm in ARMS:
            summary[arm]["focus"] = z
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    lost = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    seq_lost = [r for r in rr if r["p591_token"] is True and any(r[k+"_ids"]!=r["p591_ids"] for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_64.tsv":focus,"degisimler.tsv":changed,"kayiplar.tsv":lost,
              "dizi_kayiplari.tsv":seq_lost,"kaynak_suphesi.tsv":scopes["S"]}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_393.tsv",candidates)
    write_table(out/"hizasiz_2.tsv",unmatched)
    write_table(out/"olcumler.tsv",results)
    cases = [dict(category_name=CATEGORIES[r["category"]],**{k:r[k] for k in (
             "address","panel","raw","group","category","review_note","context","reference","p591_choice",
             "dar_choice","genis_choice","dar_effect","genis_effect","dar_morph","genis_morph","dar_token",
             "genis_token","dar_mode","genis_mode","dar_reason","genis_reason","genis_hint")}) for r in focus]
    write_table(out/"kaynak_ayrimi.tsv",cases)
    return summary,results,dict(audit),cases
