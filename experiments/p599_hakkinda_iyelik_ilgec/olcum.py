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
from .hazirla import RUN,LOSS,trial,SCOPE,PROTECT,BASE,GROUPS,TABLES,ARMS,SYSTEMS,require,read,rows,stream
from .izler import batches,views,seal,signature,choice_signature
from experiments.p590_fiil_ve_token.olcum import metrics, matches, reference_ids
from experiments.p597_coklu_fiziksel_yol.kural import membership


from experiments.p598_kaynak_ve_baglam.olcum import summarize
from .kural import lower,reading,poss,parse,ROLE,NOUN,HOLD
from .kontrol import contrasts


def cohorts(saved):
    review = read(trial.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p599"]
    groups = {a:g for g,items in plan["groups"].items() for a in items}
    focus = set(groups)
    guards = {k:{r["address"] for r in rows(LOSS/name)} for k,name in trial.TABLES.items()}
    guards["previous52"] = {r["address"] for r in rows(LOSS/"inceleme_52.tsv")}
    lost = {r["address"]:r for r in rows(LOSS/"kayiplar.tsv")}
    require(plan["base_run"]==RUN.name and plan["base_phase"]=="P597" and plan["base_arm"]=="genis"
            and plan["loss_run"]==LOSS.name and plan["candidates"]==plan["physical_paths"]==44
            and len(saved)==28450 and Counter(x["genis_state"] for x in saved.values())==BASE,
            "P599 tabanı ve tarihsel karşılaştırma")
    require(focus==set(plan["focus"])=={a for a,x in saved.items() if lower(x["raw"])=="hakkında"}
            and Counter(groups.values())==GROUPS and len({saved[a]["sentence"] for a in focus})==14
            and Counter(saved[a]["raw"] for a in focus)=={"hakkında":13,"Hakkında":1}
            and all((saved[a]["panel"],saved[a]["genis_state"],saved[a]["genis_token"])==
                    (("P225","unknown","") if g=="unknown" else ("DEV","correct","True"))
                    for a,g in groups.items()),"Altı etiketli, sekiz etiketsiz kayıt")
    require(set(lost)==set(plan["groups"]["loss"])=={r["address"] for r in rows(LOSS/"dizi_kayiplari.tsv")}
            and set(lost)=={r["address"] for r in rows(LOSS/"degisimler.tsv")}
            and all(identity(saved[a],"genis")==identity(r,"p597") and
                    all(r[arm+"_effect"]=="kayıp" for arm in ARMS) for a,r in lost.items()),"P598 kaybı")
    require({k:len(g) for k,g in guards.items()}==PROTECT and all(g<=saved.keys() for g in guards.values())
            and guards["prior4"]==set(plan["gains"]) and guards["previous52"]==set(plan["pending52"])
            and guards["correct"]=={a for a,r in saved.items() if r["genis_state"]=="correct"}
            and guards["token"]=={a for a,r in saved.items() if r["genis_token"]=="True"}
            and guards["gaps"]|guards["previous52"]=={a for a,r in saved.items() if r["genis_state"]=="wrong"},
            "P597 koruma adresleri")
    return groups,guards,lost


def details(row,d,paths,candidates,physical,lost):
    a = row["address"]
    known = row["panel"]=="DEV"
    ref = row["reference"] if known else None
    require(all(len(opts)==1 and opts[0] for opts in paths.values())
            and len({tuple(opts[0]) for opts in paths.values()})==len(paths)
            and {reading(k) for k in paths}>={"ad","sözlüksel"}
            and ("ADP" not in {parse(k)[3] for k in paths})
            and (not known or (ref in paths and paths[ref]==[row["ref_ids"]])),
            a+" 44 adayın yolları ve işlev ayrımı")
    row.update(candidate_count=len(paths),sequence_count=len(paths),path_count=len(paths),
               left=d["left"],right=d["right"],base_person=poss(parse(d["key"])[2]))
    for arm in ARMS:
        vote = d["decisions"][arm]
        original = vote["alt"] if vote["prior_ids"] else d["key"]
        original_ids = vote["prior_ids"] or d["ids"]
        require(original_ids in paths[original] and (bool(vote["prior_ids"])==(a in lost))
                and vote["role"] in (ROLE,NOUN,HOLD),a+" eski aday ve yeni işlev")
        if a in lost:
            require((original,pack(original_ids))==(lost[a][arm+"_choice"],lost[a][arm+"_ids"]),
                    a+" P598 yeniden seçim")
        row[arm+"_p598_choice"] = original
        row[arm+"_p598_ids"] = original_ids
        row[arm+"_person"] = poss(parse(row[arm+"_choice"])[2])
        require(known or all(row[arm+"_"+k] is None for k in ("morph","token","in_set")),
                a+" etiketsiz kayda puan verilmedi")
    for k,options in paths.items():
        lemma,pos,chain,end = json.loads(k)
        ids = options[0]
        require(d["representatives"][k]==ids,a+" temsilci yol")
        item = dict(address=a,group=row["group"],raw=row["raw"],key=k,root=lemma,pos=pos,
                    chain=chain,end=end,reading=reading(k),person=poss(parse(k)[2]),
                    reference_match=k==ref if known else None,paths=options)
        route = dict(address=a,group=row["group"],raw=row["raw"],key=k,ids=ids,
                     reference_match=ids==row["ref_ids"] if known else None)
        for arm in SYSTEMS:
            item[arm+"_chosen"] = row[arm+"_choice"]==k
            route[arm+"_chosen"] = row[arm+"_ids"]==pack(ids)
        for arm in ARMS:
            v = d["decisions"][arm]
            item[arm+"_agrees"] = item["person"]==v["owner"] if v["owner"] and reading(k)=="ad" else None
            item[arm+"_p598"] = row[arm+"_p598_choice"]==k
            route[arm+"_p598"] = row[arm+"_p598_ids"]==ids
        candidates.append(item)
        physical.append(route)


def measure(out,data,tick,saved,groups,candidates,unmatched,audit,physical,lost):
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,archive,pool,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynak çözümlemesi, token dizisi ve korumalar")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P599 iz sırası")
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
                       base_person="",left="",right="",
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
                for f in ("mode","owner","alt","level","winners","role","basis","why","prior_ids","prior_mode"):
                    row[k+"_"+f] = vote.get(f,"")
                for f in ("person","p598_choice","p598_ids"):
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
                require(d and (ref in paths or group=="unknown"),a+" hedef adayları")
                details(row,d,paths,candidates,physical,lost)
            yield row
        for loc,j in lookup.items():
            rec = dict(address=address(panel,sid,*loc),raw=trace[j]["raw"],key=base[int(j)]["chosen"])
            for arm in ARMS:
                rec[arm] = outputs[arm][int(j)]!=base[int(j)]
                audit[arm+"_unaligned"] += int(rec[arm])
            unmatched.append(rec)
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            (audit["accepted"],audit["aligned"],len(unmatched))==(23708,23706,2),"P599 kaynak kapsamı")



def evaluate(out,tag,data,tick):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P599 kapalı izler")
    saved = {r["address"]:r for r in rows(RUN/"kararlar.tsv.gz")}
    groups,guards,lost = cohorts(saved)
    candidates,unmatched,audit,physical = [],[],Counter(),[]
    rr = list(measure(out,data,tick,saved,groups,candidates,unmatched,audit,physical,lost))
    focus = [r for r in rr if r["target"]]
    audit.update({"path_count":len(physical),"ref_paths":sum(x["reference_match"] is True for x in physical),
                  "sequences":sum(r["sequence_count"] for r in focus)})
    require(len(rr)==28450 and audit["sentences"]==2497 and len(focus)==14
            and len(candidates)==len(physical)==audit["sequences"]==44 and audit["ref_paths"]==6
            and len({(x["address"],x["key"]) for x in candidates})==44
            and Counter(x["group"] for x in candidates)==SCOPE["by_group"]
            and all(Counter(c["address"] for c in table if c[k])==Counter(list(groups))
                    for table in (candidates,physical) for k in
                    ("p597_chosen","dar_chosen","genis_chosen","dar_p598","genis_p598")),
            "14 konum, 44 aday ve 44 yol")
    scopes = dict(focus=focus,known=[r for r in focus if r["panel"]=="DEV"])
    for k in GROUPS:
        scopes[k] = [r for r in focus if r["group"]==k]
    for k in ("avoided","gains","prior4","previous52","history","blocks","gaps"):
        scopes[k] = [r for r in rr if r["address"] in guards[k]]
    for k in ("DEV","P225"):
        scopes[k] = [r for r in rr if r["panel"]==k]
    scopes["all_positions"] = rr
    results = [metrics(members,k,label) for label,members in scopes.items() for k in SYSTEMS]
    summary = {arm:summarize(rr,guards,arm,audit) for arm in ARMS}
    synthetic = contrasts()
    require(len(synthetic)==SCOPE["contrasts"],"Yapay karşıt sayısı")
    for arm,s in summary.items():
        s["focus"] = next(z for z in results if z["scope"]=="focus" and z["arm"]==arm)
        s["roles"] = {name:dict(Counter(r[arm+"_role"] for r in scopes[name]))
                      for name in ("focus","known","unknown")}
        s["retained"] = sum(all(r[arm+"_"+f]==r["p597_"+f] for f in ("state","choice","ids")) for r in focus)
        s["unknown_changes"] = sum(r[arm+"_effect"]!=UNCHANGED for r in scopes["unknown"])
        s["avoided_loss"] = all(r[arm+"_morph"] and r[arm+"_token"] and r[arm+"_effect"]==UNCHANGED
                                for r in scopes["loss"])
        s["contrast_expected"] = sum(r[arm+"_match"] for r in synthetic)
        s["preservation"] = (s["kept"]==PROTECT and not any(s[k] for k in
                             ("other_wrong","other","outside","unaligned","losses","token_losses","unknown_changes")))
        require({r["address"] for r in rr if r[arm+"_prior_ids"]}==set(lost),
                arm+" P598 kişi önerilerinin kapsamı")
    for z in results:
        arm = z["arm"]
        if z["scope"]=="focus":
            require(z["total"]==14 and z["morph_total"]==z["token_total"]==6,"Etiketli altı konum")
        if z["scope"]=="unknown":
            require(z["total"]==8 and z["morph_total"]==z["token_total"]==0,"Sekiz puansız kayıt")
        if z["scope"]=="all_positions":
            totals = BASE if arm=="p597" else summary[arm]["totals"]
            delta = 0 if arm=="p597" else summary[arm]["token_gains"]-summary[arm]["token_losses"]
            require((z["morph_total"],z["morph_ok"],z["token_total"],z["token_ok"])==
                    (22409,totals["correct"],21781,21680+delta),arm+" genel ölçüm")
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    losses = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    seq_lost = [r for r in rr if r["p597_token"] is True and any(r[k+"_ids"]!=r["p597_ids"] for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_14.tsv":focus,"degisimler.tsv":changed,"kayiplar.tsv":losses,
              "dizi_kayiplari.tsv":seq_lost,"kayip_1.tsv":scopes["loss"],"etiketli_6.tsv":scopes["known"],
              "etiketsiz_8.tsv":scopes["unknown"],
              "kisi_onerileri.tsv":[r for r in rr if any(r[k+"_prior_ids"] for k in ARMS)]}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    columns = ["address","raw","group","context","base_person","p597_choice","reference","lock"]
    for arm in ARMS:
        columns += [arm+"_"+k for k in ("owner","role","basis","why","prior_mode","mode",
                    "p598_choice","p598_ids","person","choice","ids","effect","morph","token")]
    write_table(out/"kisi_islev_14.tsv",[{k:r[k] for k in columns} for r in focus])
    write_table(out/"adaylar_44.tsv",candidates)
    write_table(out/"yollar_44.tsv",physical)
    write_table(out/"karsit_10.tsv",synthetic)
    write_table(out/"hizasiz_2.tsv",unmatched)
    write_table(out/"olcumler.tsv",results)
    return summary,results,dict(audit),focus,synthetic
