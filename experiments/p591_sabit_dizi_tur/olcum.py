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
from .kural import Word, family


def cohorts(saved):
    review = read(prev.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p591"]
    def select(fn):
        return {a for a,b in saved.items() if fn(b)}
    focus,present,absent = (set(plan[k]) for k in ("focus","present","absent"))
    groups = {k:set(v) for k,v in plan["groups"].items()}
    wrong = select(lambda b:b["genis_state"]=="wrong")
    others = {k:set(v) for k,v in review["remaining_183"].items()}
    require(len(saved)==28450 and Counter(b["genis_state"] for b in saved.values())==BASE
            and len(focus)==14 and present==others["shared"]==set().union(*groups.values())
            and focus==present|absent==select(lambda b:b["genis_morph"]=="False" and b["genis_token"]=="True")
            and absent<others["gaps"] and all(saved[a]["a1"]=="present" for a in present)
            and all(saved[a]["a1"]=="absent" for a in absent)
            and len({(saved[a]["panel"],saved[a]["sentence"]) for a in focus})==14
            and Counter(saved[a]["panel"] for a in focus)==dict(DEV=7,P225=7)
            and wrong==set().union(*others.values()) and sum(map(len,others.values()))==len(wrong),
            "P590 kapsam ve kaynak grupları")
    groups["absent"] = absent
    guards = {k:v for k,v in others.items() if k!="shared"}
    guards.update(correct=select(lambda b:b["genis_state"]=="correct"),
                  gains=select(lambda b:b["genis_effect"]=="kazanım"),
                  prior19=select(lambda b:b["p589_effect"]=="kazanım"),
                  prior41=select(lambda b:b["p587_effect"]=="kazanım"),
                  recovered=select(lambda b:b["p588_effect"]=="kazanım"),
                  blocks=select(lambda b:b["P185_state"]=="wrong" and b["genis_state"]=="bpe"),
                  history=select(lambda b:b["shadow_hit"]=="True" and b["subset"] in ("original","additional")),
                  absent=absent)
    require({k:len(v) for k,v in guards.items()}==PROTECT and {k:len(v) for k,v in groups.items()}==GROUPS
            and all(guards[k]==set(plan[k]) for k in ("gains","prior19","prior41","recovered","gaps","deferred"))
            and guards["gains"]|guards["prior19"]|guards["prior41"]|guards["recovered"]<=guards["correct"]
            and Counter(saved[a]["genis_state"] for a in guards["history"])==dict(correct=484,bpe=5),
            "P590 koruma listeleri")
    return {a:k for k,items in groups.items() for a in items},guards


def details(row,d,scores,paths,ref_ids,candidates):
    a,ref = row["address"],row["reference"]
    raw,key = row["raw"],d["key"]
    owners_here = owners(scores)
    peers = owners_here[tuple(ref_ids)]
    require(ref_ids==d["ids"] and pack(ref_ids)==row["p590_ids"] and key in peers
            and (ref in paths)==row["target"] and (ref in peers)==row["target"]
            and (not row["target"] or (paths[ref]==[ref_ids] and
                 family(Word(raw,key),Word(raw,ref))==row["group"])),a+" aynı token dizisi")
    row.update(candidate_count=len(scores),sequence_count=len(owners_here),same_ids=sorted(peers),
               old_pos=path(key).end,reference_pos=path(ref).end)
    for x in scores:
        k = x["key"]
        p = path(k)
        item = dict(address=a,raw=raw,group=row["group"],key=k,root=p.root,pos=p.pos,
                    chain=p.chain,end=p.end,paths=x["paths"],shares_ids=k in peers,
                    single_same=x["paths"]==[ref_ids],reference_match=k==ref,
                    family=family(Word(raw,key),Word(raw,k)))
        for arm in SYSTEMS:
            item[arm+"_chosen"] = row[arm+"_choice"]==k
        candidates.append(item)


def measure(out,data,tick,saved,groups,candidates,unmatched,audit):
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,archive,pool,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynak çözümlemesi, token dizisi ve korumalar")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P591 iz sırası")
        trace = line["trace"]
        outputs = views(base,trace)
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" kapalı kimlikler")
        require({k:choice_signature(v) for k,v in outputs.items()}==line["choice_hashes"]
                and len(set(line["hashes"].values()))==1,sid+" kapalı seçim ve dizi")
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
            state,_,key,ids,_ = snapshot(states["p590"])
            require((state,key,ids)==identity(b,"genis"),a+" P590 geniş doğrulaması")
            group = groups.get(a,"")
            row = {k:b[k] for k in FIELDS}
            row.update(target=group in ("PART_DIK","PART_FUT","WITH"),group=group,source_note=b["source_note"],
                       ref_ids="",token_source="",candidate_count="",sequence_count="",same_ids="",
                       old_pos="",reference_pos="",p590_effect=b["genis_effect"],
                       p590_mode=b["genis_mode"],p590_reason=b["genis_reason"])
            for f in ("state","effect"):
                for p in ("p587","p588","p589"):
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
                if arm=="p590":
                    require((str(token) if token is not None else "")==b["genis_token"] and
                            (str(morph) if morph is not None else "")==b["genis_morph"],a+" P590 iki ölçüt")
                    continue
                require(cur["ids"]==states["p590"]["ids"] and cur["route"]==states["p590"]["route"]
                        and token==row["p590_token"],a+" sabit token dizisi")
                delta = effect(states["p590"],cur)
                vote = d["decisions"][arm] if d else {}
                if state!="split":
                    require((delta!=UNCHANGED)==bool(vote.get("arms")),a+" "+arm+" kapalı etki")
                if d and delta!=UNCHANGED:
                    require(cur["route"]==states["p590"]["route"]=="MORPH" and key2==vote["alt"]
                            and cur["ids"]==states["p590"]["ids"]
                            and paths[key2]==[cur["ids"]],a+" fiziksel yol")
                row[arm+"_effect"] = delta
                row.update({arm+"_"+f:vote.get(f,"") for f in ("mode","reason","alt","strength","family","note","hint")})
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
            (audit["accepted"],audit["aligned"],len(unmatched))==(23708,23706,2),"P591 kaynak kapsamı")


def summarize(rr,guards,arm,audit):
    col = arm+"_effect"
    changed = [r for r in rr if r[col]!=UNCHANGED]
    counts = Counter(r[col] for r in changed)
    changed_ids = {r["address"] for r in changed}
    kept = {k:len(s-changed_ids) for k,s in guards.items()}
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
                kept=kept,totals=dict(totals),panels=panels,unaligned=unaligned,preservation=safe)


def evaluate(out,tag,data,tick):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P591 kapalı kararlar")
    saved = {r["address"]:r for r in rows(RUN/"kararlar.tsv.gz")}
    groups,guards = cohorts(saved)
    candidates,unmatched,audit = [],[],Counter()
    rr = list(measure(out,data,tick,saved,groups,candidates,unmatched,audit))
    focus = [r for r in rr if r["group"]]
    targets = [r for r in focus if r["target"]]
    scopes = dict(focus=focus,present=targets)
    for key in GROUPS:
        scopes[key] = [r for r in focus if r["group"]==key]
    require(len(rr)==28450 and audit["sentences"]==2497 and len(focus)==14 and len(targets)==12
            and len(candidates)==85 and sum(z["group"]=="absent" for z in candidates)==11
            and Counter(z["address"] for z in candidates if z["reference_match"])==Counter(r["address"] for r in targets)
            and all(Counter(z["address"] for z in candidates if z[k+"_chosen"])==Counter(list(groups))
                    for k in SYSTEMS),"P591 aday dağılımı ve tek seçim")
    audit["same_ids"] = sum(z["shares_ids"] for z in candidates)
    audit["candidate_morph_ok"] = sum(z["reference_match"] for z in candidates)
    require(audit["same_ids"]==38 and audit["candidate_morph_ok"]==12,"P591 aday ve token ortaklığı")
    scopes.update(DEV=[r for r in rr if r["panel"]=="DEV"],P225=[r for r in rr if r["panel"]=="P225"],
                  all_positions=rr)
    results = [metrics(members,arm,k) for k,members in scopes.items() for arm in SYSTEMS]
    summary = {k:summarize(rr,guards,k,audit) for k in ARMS}
    for z in results:
        k,arm = z["scope"],z["arm"]
        if k in ("focus","present",*GROUPS):
            require(z["total"]==z["morph_total"]==z["token_total"]==z["token_ok"] and
                    (arm!="p590" or z["morph_ok"]==0),"P591 odak ölçütleri")
        if k=="all_positions":
            totals = BASE if arm=="p590" else summary[arm]["totals"]
            require((z["morph_total"],z["morph_ok"],z["token_total"],z["token_ok"])==
                    (22409,totals["correct"],21781,21663),"P591 genel ölçütler")
    for arm in ARMS:
        for k in ("focus","present"):
            summary[arm][k] = next(z for z in results if z["scope"]==k and z["arm"]==arm)
        summary[arm]["flagged_gains"] = sum(r[arm+"_effect"]=="kazanım" and bool(r[arm+"_note"]) for r in targets)
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    lost = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    flagged = [r for r in rr if any(r[k+"_note"] for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_14.tsv":focus,"degisimler.tsv":changed,"kayiplar.tsv":lost,
              "hedef_12.tsv":targets,"yorum_inceleme.tsv":flagged}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_85.tsv",candidates)
    write_table(out/"hizasiz_2.tsv",unmatched)
    write_table(out/"olcumler.tsv",results)
    cases = [{k:r[k] for k in ("address","panel","raw","group","old_pos","reference_pos","dar_morph",
              "genis_morph","dar_reason","genis_reason","genis_note","dar_mode","genis_mode","genis_hint",
              "p590_token","dar_token","genis_token","context")} for r in focus]
    return summary,results,dict(audit),cases
