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
from experiments.p597_coklu_fiziksel_yol.kural import membership


def cohorts(saved):
    review = read(prev.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p598"]
    groups = {a:g for g,items in plan["groups"].items() for a in items}
    focus = set(groups)
    cohort = {k:{r["address"] for r in rows(RUN/name)} for k,name in prev.TABLES.items()}
    require(cohort.pop("pending")==set(plan["groups"]["pending"]) and
            cohort.pop("suspect")==set(plan["groups"]["suspect"]) and
            set(plan["groups"]["multiple"])=={r["address"] for r in rows(RUN/"inceleme_9.tsv")
                                                if r["genis_state"]=="wrong"},"P597 üç grup")
    cohort["prior4"] = set(plan["gains"])
    require(cohort["prior4"]=={r["address"] for r in rows(RUN/"degisimler.tsv")
                               if r["genis_effect"]=="kazanım"} and
            cohort["prior4"].isdisjoint(cohort["correct"]),"Dört yeni kazanım")
    cohort["correct"] |= cohort["prior4"]
    forms = {saved[a]["raw"] for a in focus}
    same = {a for a,r in saved.items() if r["raw"] in forms}-focus
    cohort["peers"] = same & cohort["correct"]
    require(len(saved)==28450 and Counter(r["genis_state"] for r in saved.values())==BASE
            and plan["base_phase"]=="P597" and plan["base_run"]==RUN.name and plan["base_arm"]=="genis"
            and plan["candidates"]==283 and plan["physical_paths"]==293 and plan["reference_paths"]==57
            and plan["guard_correct"]==22259 and plan["guard_token"]==21680
            and {k:len(g) for k,g in cohort.items()}==PROTECT and all(g<=saved.keys() for g in cohort.values())
            and len(same)==SCOPE["other_same_form"] and len(forms)==44,"P597 korumaları ve aynı yazımlar")
    require(focus==set(plan["focus"]) and Counter(groups.values())==GROUPS
            and len({(saved[a]["panel"],saved[a]["sentence"]) for a in focus})==50
            and Counter(saved[a]["panel"] for a in focus)==dict(DEV=41,P225=11)
            and all(saved[a]["genis_state"]=="wrong" and saved[a]["a1"]=="present" and
                    bool(saved[a]["ref_ids"])==(groups[a]!="multiple") for a in focus),
            "52 uyuşmazlık ve tekil yollar")
    require(cohort["correct"]=={a for a,r in saved.items() if r["genis_state"]=="correct"}
            and cohort["token"]=={a for a,r in saved.items() if r["genis_token"]=="True"}
            and all(g.isdisjoint(focus) for g in cohort.values())
            and cohort["gaps"]==set(plan["gaps"])
            and {a for a,r in saved.items() if r["genis_state"]=="wrong"}==focus|cohort["gaps"],
            "P597 doğru ve yanlış adresleri")
    return groups,cohort,same


def interpretation(winners,base,ref):
    if not winners:
        return "yetersiz"
    if len(winners)>1:
        return "eşit"
    return "mevcut" if winners[0]==base else "kaynak" if winners[0]==ref else "üçüncü"


def details(row,d,paths,candidates,physical):
    a,ref = row["address"],row["reference"]
    refs,reps = paths[ref],d["representatives"]
    require(ref!=d["key"] and refs and (len(refs)>1)==(row["group"]=="multiple")
            and paths.keys()==reps.keys()==d["evidence"].keys()
            and all(reps[k] in vv and vv==sorted(vv) and len(vv)==len({tuple(x) for x in vv})
                    for k,vv in paths.items()),a+" adaylar ve temsilciler")
    owners = {}
    for k,options in paths.items():
        for ids in options:
            owners.setdefault(tuple(ids),[]).append(k)
    row.update(candidate_count=len(paths),sequence_count=len(owners),path_count=sum(map(len,paths.values())),
               reference_paths=refs,representative=reps[ref],left=d["left"],right=d["right"])
    for i,arm in enumerate(ARMS):
        v = d["decisions"][arm]
        level = max(z[i][0] for z in d["evidence"].values())
        top = sorted(k for k,z in d["evidence"].items() if level and z[i][0]==level)
        require(top==v["winners"] and v["alt"]==(top[0] if len(top)==1 else ""),a+" sıralama")
        row[arm+"_support"] = interpretation(top,d["key"],ref)
        row[arm+"_base_proof"] = d["evidence"][d["key"]][i]
        row[arm+"_ref_proof"] = d["evidence"][ref][i]
        row[arm+"_top_proof"] = sorted({d["evidence"][k][i][1] for k in top})
    for k,options in paths.items():
        root,pos,chain,end = json.loads(k)
        item = dict(address=a,group=row["group"],raw=row["raw"],key=k,root=root,pos=pos,chain=chain,end=end,
                    paths=options,representative=reps[k],reference_match=k==ref)
        for i,arm in enumerate(ARMS):
            item[arm+"_level"],item[arm+"_reason"] = d["evidence"][k][i]
            item[arm+"_top"] = k in d["decisions"][arm]["winners"]
        for arm in SYSTEMS:
            item[arm+"_chosen"] = row[arm+"_choice"]==k
        candidates.append(item)
        for ids in options:
            physical.append(dict(address=a,group=row["group"],raw=row["raw"],key=k,ids=ids,
                                 representative=ids==reps[k],owners=sorted(owners[tuple(ids)]),
                                 ref_candidate=k==ref,in_ref_set=ids in refs,
                                 exact_token=ids==row["ref_ids"] if row["ref_ids"] else None,
                                 **{arm+"_chosen":row[arm+"_choice"]==k and row[arm+"_ids"]==pack(ids)
                                    for arm in SYSTEMS}))
    for arm in SYSTEMS:
        require((row[arm+"_token"] is None)==(row[arm+"_in_set"] is not None)==(len(refs)>1),
                a+" tekil referans ve çoklu yol ayrımı")


def measure(out,data,tick,saved,groups,candidates,unmatched,audit,physical):
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,archive,pool,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynak çözümlemesi, token dizisi ve korumalar")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P598 iz sırası")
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
            state,_,key,ids,_ = snapshot(states["p597"])
            require((state,key,ids)==identity(b,"genis"),a+" P597 geniş doğrulaması")
            group = groups.get(a,"")
            row = {k:b[k] for k in FIELDS}
            row.update(target=bool(group),group=group,source_note=b["source_note"],
                       ref_ids="",token_source="",candidate_count="",sequence_count="",path_count="",
                       category=b["category"],review_note=b["review_note"],prior_group=b["group"],
                       reference_paths="",representative="",left="",right="",
                       p597_effect=b["genis_effect"],p597_signal=b["signal"],p597_reason=b["reason"])
            for f in ("state","effect"):
                for p in ("p587","p588","p589","p590","p591","p592","p593","p594","p596"):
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
                            a+" P597 referans dizisi")
                    row.update(ref_ids=ref_ids or "",token_source=label)
            row["lock"] = d["lock"] if d else ""
            for k in ARMS:
                vote = d["decisions"][k] if d else {}
                for f in ("mode","owner","alt","level","winners"):
                    row[k+"_"+f] = vote.get(f,"")
                for f in ("support","base_proof","ref_proof","top_proof"):
                    row[k+"_"+f] = ""
            for arm,cur in states.items():
                st,_,key2,ids2,_ = snapshot(cur)
                morph,token = matches(cur["choice"],cur["ids"],ref,ref_ids)
                in_set = membership(cur["ids"],paths.get(ref)) if ref and len(paths.get(ref,[]))>1 else None
                row.update({arm+"_state":st,arm+"_choice":key2,arm+"_ids":ids2,
                            arm+"_morph":morph,arm+"_token":token,arm+"_in_set":in_set})
                if arm=="p597":
                    require((str(token) if token is not None else "")==b["genis_token"] and
                            (str(morph) if morph is not None else "")==b["genis_morph"],a+" P597 iki ölçüt")
                    continue
                require(cur["route"]==states["p597"]["route"],a+" yönlendirme")
                delta = effect(states["p597"],cur)
                if state!="split":
                    require((delta!=UNCHANGED)==bool(d and d["decisions"][arm]["ids"]),a+" "+arm+" kapalı etki")
                if d and delta!=UNCHANGED:
                    vote = d["decisions"][arm]
                    require(cur["route"]=="MORPH" and key2==vote["alt"] and paths[key2]==[vote["ids"]]
                            and cur["ids"]==d["representatives"][key2]!=states["p597"]["ids"]
                            and cur["ids"] in paths[key2] and not d["lock"],a+" fiziksel yol")
                row[arm+"_effect"] = delta
            if group:
                require(d and ref in paths,a+" kaynak adayı")
                details(row,d,paths,candidates,physical)
            yield row
        for loc,j in lookup.items():
            rec = dict(address=address(panel,sid,*loc),raw=trace[j]["raw"],key=base[int(j)]["chosen"])
            for arm in ARMS:
                rec[arm] = outputs[arm][int(j)]!=base[int(j)]
                audit[arm+"_unaligned"] += int(rec[arm])
            unmatched.append(rec)
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            (audit["accepted"],audit["aligned"],len(unmatched))==(23708,23706,2),"P598 kaynak kapsamı")



def summarize(rr,guards,arm,audit):
    field = arm+"_effect"
    changed = [r for r in rr if r[field]!=UNCHANGED]
    counts = Counter(r[field] for r in changed)
    ids = {r["address"] for r in changed}
    kept = {k:len(g-ids) for k,g in guards.items()}
    lost = {r["address"] for r in rr if r["p597_token"] is True and
            (r[arm+"_ids"]!=r["p597_ids"] or r[arm+"_token"] is not True)}
    kept["token"] = len(guards["token"]-lost)
    gained = sum(r["p597_token"] is False and r[arm+"_token"] is True for r in rr)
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
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P598 kapalı izler")
    saved = {r["address"]:r for r in rows(RUN/"kararlar.tsv.gz")}
    groups,guards,same = cohorts(saved)
    candidates,unmatched,audit,physical = [],[],Counter(),[]
    rr = list(measure(out,data,tick,saved,groups,candidates,unmatched,audit,physical))
    focus = [r for r in rr if r["target"]]
    reference = [p for p in physical if p["ref_candidate"]]
    audit.update({"path_count":len(physical),"ref_paths":len(reference),
                  "sequences":sum(r["sequence_count"] for r in focus)})
    require(len(rr)==SCOPE["positions"] and audit["sentences"]==SCOPE["sentences"]
            and len(focus)==52 and len(candidates)==283 and len(physical)==293 and len(reference)==57
            and audit["sequences"]==SCOPE["sequences"]
            and len({(z["address"],z["key"],tuple(z["ids"])) for z in physical})==293
            and all(Counter(c["address"] for c in table if c[k+"_chosen"])==Counter(list(groups))
                    for table in (candidates,physical) for k in SYSTEMS),"52 konum, 283 aday ve 293 yol")
    for name,sizes in SCOPE["by_group"].items():
        require([sum(c["group"]==name for c in table) for table in (candidates,physical,reference)]==sizes,
                name+" fiziksel kapsam")
    scopes = dict(focus=focus)
    for k in GROUPS:
        scopes[k] = [r for r in focus if r["group"]==k]
    for k in ("avoided","gains","prior4","same","peers","same_form_correct","gaps"):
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
            require(z["total"]==z["morph_total"]==52 and z["set_total"]==5 and z["token_total"]==47
                    and (arm!="p597" or z["morph_ok"]==z["set_ok"]==z["token_ok"]==0),"P597 başlangıcı ve 52 konum")
            if arm!="p597":
                summary[arm]["focus"] = z
                summary[arm]["support"] = {name:dict(Counter(r[arm+"_support"] for r in scopes[name]))
                                            for name in ("focus",*GROUPS)}
        if z["scope"]=="all_positions":
            totals = BASE if arm=="p597" else summary[arm]["totals"]
            delta = 0 if arm=="p597" else summary[arm]["token_gains"]-summary[arm]["token_losses"]
            require((z["morph_total"],z["morph_ok"],z["token_total"],z["token_ok"])==
                    (22409,totals["correct"],21781,21680+delta),arm+" genel ölçüm")
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    losses = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    seq_lost = [r for r in rr if r["p597_token"] is True and any(r[k+"_ids"]!=r["p597_ids"] for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_52.tsv":focus,"degisimler.tsv":changed,"kayiplar.tsv":losses,
              "dizi_kayiplari.tsv":seq_lost,"karar_kaniti.tsv":[r for r in rr if any(r[k+"_alt"] and r[k+"_alt"]!=r["p597_choice"] for k in ARMS)],
              "ayni_yazim_752.tsv":scopes["other_same_form"],"kaynak_suphesi_41.tsv":scopes["suspect"],
              "acik_6.tsv":scopes["pending"],"coklu_yol_5.tsv":scopes["multiple"]}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    columns = ["address","raw","group","context","p597_choice","reference","review_note","lock"]
    for arm in ARMS:
        columns += [arm+"_"+k for k in ("support","base_proof","ref_proof","top_proof","winners","mode","effect")]
    write_table(out/"baglam_52.tsv",[{k:r[k] for k in columns} for r in focus])
    write_table(out/"adaylar_283.tsv",candidates)
    write_table(out/"yollar_293.tsv",physical)
    write_table(out/"referans_yollari_57.tsv",reference)
    write_table(out/"hizasiz_2.tsv",unmatched)
    write_table(out/"olcumler.tsv",results)
    return summary,results,dict(audit),focus
