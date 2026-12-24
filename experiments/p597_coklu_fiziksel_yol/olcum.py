"""Kaynak çözümlemeyi ve sıralı token dizisini kapalı izlerde birbirinden bağımsız ölç."""
import json
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web, canonical
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import effect, UNCHANGED
from experiments.p579_baglam_ve_koruma.olcum import identity
from experiments.p587_dort_grup.olcum import FIELDS
from .hazirla import RUN,prev,SCOPE,PROTECT,BASE,GROUPS,TABLES,ARMS,SYSTEMS,require,read,rows,stream
from .izler import batches,views,seal,signature,choice_signature
from experiments.p590_fiil_ve_token.olcum import metrics, matches, reference_ids
from .kural import membership


def cohorts(saved):
    plan = read(prev.HERE/"kosu_incelemesi.json")["proposed_p597"]
    groups = {a:g for g,items in plan["groups"].items() for a in items}
    cohort = {k:{r["address"] for r in rows(RUN/name)} for k,name in prev.TABLES.items()}
    focus = cohort.pop("multiple")
    same = {a for a,r in saved.items() if r["raw"] in GROUPS}-focus
    cohort.update(avoided=set(plan["avoided"]),same_form_correct=same & cohort["correct"])
    require(len(saved)==28450 and Counter(r["genis_state"] for r in saved.values())==BASE
            and plan["base_phase"]=="P596" and plan["base_run"]==RUN.name and plan["base_arm"]=="genis"
            and plan["candidates"]==39 and plan["physical_paths"]==49 and plan["reference_paths"]==19
            and plan["guard_correct"]==22255 and plan["guard_token"]==21680
            and {k:len(g) for k,g in cohort.items()}==PROTECT and all(g<=saved.keys() for g in cohort.values())
            and len(same)==SCOPE["other_same_form"],"P596 tabanı ve korumaları")
    require(focus==set(plan["focus"])==groups.keys()==plan["paths_by_position"].keys()
            and Counter(groups.values())==GROUPS and len({saved[a]["sentence"] for a in focus})==9
            and all(saved[a]["panel"]=="DEV" and saved[a]["raw"]==groups[a] and
                    saved[a]["genis_state"]=="wrong" and not saved[a]["ref_ids"] for a in focus),
            "Dokuz çoklu DEV konumu")
    require(cohort["correct"]=={a for a,r in saved.items() if r["genis_state"]=="correct"}
            and cohort["token"]=={a for a,r in saved.items() if r["genis_token"]=="True"}
            and cohort["avoided"]=={r["address"] for r in rows(RUN/"inceleme_8.tsv")}
            and cohort["avoided"]<=cohort["correct"]&cohort["token"]
            and cohort["gains"]==set(plan["gains"]) and cohort["pending"]==set(plan["pending"])
            and {a for a,r in saved.items() if r["genis_state"]=="wrong"}==
                focus|cohort["gaps"]|cohort["suspect"]|cohort["pending"],"P596 doğru ve yanlış adresleri")
    return groups,cohort,same,plan["paths_by_position"]


def details(row,d,paths,candidates,physical,expected):
    a,ref = row["address"],row["reference"]
    refs = paths[ref]
    reps = d["representatives"]
    require(len(paths)==expected["candidates"] and sum(map(len,paths.values()))==expected["all_paths"]
            and refs==expected["ref_ids"] and len(refs)==expected["ref_paths"]>1
            and row["ref_ids"]=="" and d["ids"] not in refs and paths.keys()==reps.keys()
            and all(reps[k] in vv and vv==sorted(vv) and len(vv)==len({tuple(x) for x in vv})
                    for k,vv in paths.items()),a+" P596 adayları ve çoklu diziler")
    owners = {}
    for k,options in paths.items():
        for ids in options:
            owners.setdefault(tuple(ids),[]).append(k)
    row.update(candidate_count=len(paths),sequence_count=len(owners),path_count=sum(map(len,paths.values())),
               reference_paths=refs,representative=reps[ref],left=d["left"],right=d["right"])
    for k,options in paths.items():
        root,pos,chain,end = json.loads(k)
        item = dict(address=a,raw=row["raw"],key=k,root=root,pos=pos,chain=chain,end=end,
                    paths=options,representative=reps[k],reference_match=k==ref,alternative=k==d["alt"])
        for arm in SYSTEMS:
            item[arm+"_chosen"] = row[arm+"_choice"]==k
        candidates.append(item)
        for ids in options:
            physical.append(dict(address=a,raw=row["raw"],key=k,ids=ids,
                                 representative=ids==reps[k],owners=sorted(owners[tuple(ids)]),
                                 ref_candidate=k==ref,in_ref_set=ids in refs,
                                 **{arm+"_chosen":row[arm+"_choice"]==k and row[arm+"_ids"]==pack(ids)
                                    for arm in SYSTEMS}))
    for arm in SYSTEMS:
        require(row[arm+"_token"] is None and row[arm+"_in_set"] is not None,
                a+" tekil token puanı ve küme üyeliği ayrımı")


def measure(out,data,tick,saved,groups,candidates,unmatched,audit,physical,expected):
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,archive,pool,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynak çözümlemesi, token dizisi ve korumalar")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P597 iz sırası")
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
            state,_,key,ids,_ = snapshot(states["p596"])
            require((state,key,ids)==identity(b,"genis"),a+" P596 geniş doğrulaması")
            group = groups.get(a,"")
            row = {k:b[k] for k in FIELDS}
            row.update(target=bool(group),group=group,source_note=b["source_note"],
                       ref_ids="",token_source="",candidate_count="",sequence_count="",path_count="",
                       category=b["category"],review_note=b["review_note"],prior_group=b["group"],
                       reference_paths="",representative="",left="",right="",
                       p596_effect=b["genis_effect"],p596_mode=b["genis_mode"],p596_reason=b["genis_reason"])
            for f in ("state","effect"):
                for p in ("p587","p588","p589","p590","p591","p592","p593","p594"):
                    row[p+"_"+f] = b[p+"_"+f]
            ref_ids = ref = None
            paths = {}
            if d:
                require(d["key"]==key and pack(d["ids"])==ids and d["raw"]==b["raw"],a+" kapalı seçim")
                audit["aligned"] += 1
                paths = {x["key"]:x["paths"] for x in pool[j]["choices"]}
                require(len(paths)==d["candidates"] and d["ids"] in paths[key],a+" iz kapsamı")
                if state in ("correct","wrong"):
                    ref = b["reference"]
                    source = w["gold_key"] if panel=="DEV" else canonical(w["key"])
                    require(ref and ref==source,a+" referans anahtarı")
                    ref_ids,label = reference_ids(panel,ref,paths,w.get("full_ids"))
                    require((pack(ref_ids) if ref_ids else "")==b["ref_ids"] and label==b["token_source"],
                            a+" P596 referans dizisi")
                    row.update(ref_ids=ref_ids or "",token_source=label)
            row.update({k:d[k] if d else "" for k in ("lock","alt","signal","level","reason")})
            for arm,cur in states.items():
                st,_,key2,ids2,_ = snapshot(cur)
                morph,token = matches(cur["choice"],cur["ids"],ref,ref_ids)
                in_set = membership(cur["ids"],paths.get(ref)) if ref and len(paths.get(ref,[]))>1 else None
                row.update({arm+"_state":st,arm+"_choice":key2,arm+"_ids":ids2,
                            arm+"_morph":morph,arm+"_token":token,arm+"_in_set":in_set})
                if arm=="p596":
                    require((str(token) if token is not None else "")==b["genis_token"] and
                            (str(morph) if morph is not None else "")==b["genis_morph"],a+" P596 iki ölçüt")
                    continue
                require(cur["route"]==states["p596"]["route"],a+" yönlendirme")
                delta = effect(states["p596"],cur)
                if state!="split":
                    require((delta!=UNCHANGED)==bool(d and arm in d["arms"]),a+" "+arm+" kapalı etki")
                if d and delta!=UNCHANGED:
                    require(cur["route"]=="MORPH" and key2==d["alt"] and len(paths[key2])>1
                            and cur["ids"]==d["representatives"][key2]!=states["p596"]["ids"]
                            and cur["ids"] in paths[key2] and not d["lock"],a+" fiziksel yol")
                row[arm+"_effect"] = delta
            if group:
                require(d and ref and ref_ids is None,a+" çoklu DEV yolu")
                details(row,d,paths,candidates,physical,expected[a])
            yield row
        for loc,j in lookup.items():
            rec = dict(address=address(panel,sid,*loc),raw=trace[j]["raw"],key=base[int(j)]["chosen"])
            for arm in ARMS:
                rec[arm] = outputs[arm][int(j)]!=base[int(j)]
                audit[arm+"_unaligned"] += int(rec[arm])
            unmatched.append(rec)
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            (audit["accepted"],audit["aligned"],len(unmatched))==(23708,23706,2),"P597 kaynak kapsamı")



def summarize(rr,guards,arm,audit):
    field = arm+"_effect"
    changed = [r for r in rr if r[field]!=UNCHANGED]
    counts = Counter(r[field] for r in changed)
    ids = {r["address"] for r in changed}
    kept = {k:len(g-ids) for k,g in guards.items()}
    lost = {r["address"] for r in rr if r["p596_token"] is True and
            (r[arm+"_ids"]!=r["p596_ids"] or r[arm+"_token"] is not True)}
    kept["token"] = len(guards["token"]-lost)
    gained = sum(r["p596_token"] is False and r[arm+"_token"] is True for r in rr)
    net = counts["kazanım"]-counts["kayıp"]
    totals = Counter(r[arm+"_state"] for r in rr)
    require(totals==dict(BASE,correct=BASE["correct"]+net,wrong=BASE["wrong"]-net),arm+" toplamlar")
    outside = sum(not r["target"] for r in changed)
    unaligned = audit[arm+"_unaligned"]
    safe = (kept==PROTECT and not counts["farklı yanlış"] and not counts["diğer değişim"]
            and not outside and not unaligned and not counts["kayıp"] and not lost)
    panels = {p:dict(gains=sum(r[field]=="kazanım" for r in changed if r["panel"]==p),
                     losses=sum(r[field]=="kayıp" for r in changed if r["panel"]==p)) for p in ("DEV","P225")}
    return dict(gains=counts["kazanım"],losses=counts["kayıp"],net=net,
                target_gains=sum(r["target"] and r[field]=="kazanım" for r in changed),
                outside=outside,other_wrong=counts["farklı yanlış"],other=counts["diğer değişim"],
                token_losses=len(lost),token_gains=gained,kept=kept,totals=dict(totals),panels=panels,
                unaligned=unaligned,preservation=safe)


def evaluate(out,tag,data,tick):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P597 kapalı izler")
    saved = {r["address"]:r for r in rows(RUN/"kararlar.tsv.gz")}
    groups,guards,same,expected = cohorts(saved)
    candidates,unmatched,audit,physical = [],[],Counter(),[]
    rr = list(measure(out,data,tick,saved,groups,candidates,unmatched,audit,physical,expected))
    focus = [r for r in rr if r["target"]]
    reference = [p for p in physical if p["ref_candidate"]]
    audit.update({"path_count":len(physical),"ref_paths":len(reference),
                  "sequences":sum(r["sequence_count"] for r in focus)})
    require(len(rr)==SCOPE["positions"] and audit["sentences"]==SCOPE["sentences"]
            and len(focus)==9 and len(candidates)==39 and len(physical)==49 and len(reference)==19
            and audit["sequences"]==SCOPE["sequences"]
            and len({(z["address"],z["key"],tuple(z["ids"])) for z in physical})==49
            and all(Counter(c["address"] for c in table if c[k+"_chosen"])==Counter(list(groups))
                    for table in (candidates,physical) for k in SYSTEMS),"Dokuz konum, 39 aday ve 49 yol")
    for name,sizes in SCOPE["by_group"].items():
        require([sum(c["raw"]==name for c in table) for table in (candidates,physical,reference)]==sizes,
                name+" fiziksel kapsam")
    scopes = dict(focus=focus)
    for k in GROUPS:
        scopes[k] = [r for r in focus if r["group"]==k]
    for k in ("avoided","gains","pending","same","suspect","same_form_correct"):
        scopes[k] = [r for r in rr if r["address"] in guards[k]]
    scopes["other_same_form"] = [r for r in rr if r["address"] in same]
    for k in ("DEV","P225"):
        scopes[k] = [r for r in rr if r["panel"]==k]
    scopes["all_positions"] = rr
    results = []
    for name,members in scopes.items():
        for arm in SYSTEMS:
            item = metrics(members,arm,name)
            item.update(set_total=sum(r[arm+"_in_set"] is not None for r in members),
                        set_ok=sum(r[arm+"_in_set"] is True for r in members))
            results.append(item)
    summary = {arm:summarize(rr,guards,arm,audit) for arm in ARMS}
    for z in results:
        arm = z["arm"]
        if z["scope"]=="focus":
            require(z["total"]==z["morph_total"]==z["set_total"]==9 and z["token_total"]==0
                    and (arm!="p596" or z["morph_ok"]==z["set_ok"]==0),"Dokuz DEV başlangıcı ve kapsamı")
            if arm!="p596":
                summary[arm]["focus"] = z
        if z["scope"]=="all_positions":
            totals = BASE if arm=="p596" else summary[arm]["totals"]
            delta = 0 if arm=="p596" else summary[arm]["token_gains"]-summary[arm]["token_losses"]
            require((z["morph_total"],z["morph_ok"],z["token_total"],z["token_ok"])==
                    (22409,totals["correct"],21781,21680+delta),arm+" genel ölçüm")
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    losses = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    seq_lost = [r for r in rr if r["p596_token"] is True and any(r[k+"_ids"]!=r["p596_ids"] for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_9.tsv":focus,"degisimler.tsv":changed,"kayiplar.tsv":losses,
              "dizi_kayiplari.tsv":seq_lost,"karar_kaniti.tsv":[r for r in rr if r["alt"]],
              "ayni_yazim_73.tsv":scopes["other_same_form"]}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_39.tsv",candidates)
    write_table(out/"yollar_49.tsv",physical)
    write_table(out/"referans_yollari_19.tsv",reference)
    write_table(out/"hizasiz_2.tsv",unmatched)
    write_table(out/"olcumler.tsv",results)
    return summary,results,dict(audit),focus
