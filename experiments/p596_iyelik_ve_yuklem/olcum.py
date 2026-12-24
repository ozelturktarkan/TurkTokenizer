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
from .hazirla import RUN,LOSSES,trial,SCOPE,PROTECT,BASE,GROUPS,TABLES,ARMS,SYSTEMS,require,read,rows,stream
from .izler import batches,views,seal,signature,choice_signature
from experiments.p590_fiil_ve_token.kural import owners,path
from experiments.p590_fiil_ve_token.olcum import metrics, matches, reference_ids
from experiments.p595_ad_ve_sahip_cogulu.olcum import (
    cohorts as prior_cohorts, replay_one, summarize as prior_summary
)
from .kural import Word, PL, poss, same_head, admitted
from .karsit import controls

CATEGORIES = dict(shared="İki kolda kayıp",hint="Komşu ipucu",clause="Ortak adlaşma dizisi")


def cohorts(saved):
    pending,guards = prior_cohorts(saved)
    guards["pending"] = set(pending)
    review = read(trial.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p596"]
    lost = {r["address"]:r for r in rows(LOSSES/"kayiplar.tsv")}
    focus = set(plan["focus"])
    groups = {a:g for g,addrs in plan["groups"].items() for a in addrs}
    require(plan["base_phase"]=="P594" and plan["base_run"]==RUN.name and plan["base_arm"]=="genis"
            and plan["candidates"]==SCOPE["candidates"] and plan["guard_correct"]==BASE["correct"]
            and plan["guard_token"]==SCOPE["token_ok"] and guards["gains"]==set(plan["gains"])
            and set(pending)==set(plan["pending"]) and guards["same"]==set(plan["same_surface"])
            and {k:len(g) for k,g in guards.items()}==PROTECT,"P594 korumaları ve altı açık konum")
    require(len(focus)==len({saved[a]["sentence"] for a in focus})==8 and lost.keys()==groups.keys()==focus
            and Counter(groups.values())==GROUPS and focus<=guards["correct"]&guards["token"]
            and focus.isdisjoint(set(pending)|guards["gains"]|guards["same"])
            and Counter(saved[a]["panel"] for a in focus)==dict(DEV=7,P225=1)
            and focus=={r["address"] for r in rows(LOSSES/"dizi_kayiplari.tsv")}
            and focus=={r["address"] for r in rows(LOSSES/"degisimler.tsv")},"Sekiz P595 kaybı")
    for a,x in lost.items():
        b = saved[a]
        require(b["genis_mode"]=="rakip" and x["genis_effect"]=="kayıp" and x["genis_token"]=="False"
                and all(x[k]==b[k] for k in ("raw","sentence","panel","reference","ref_ids"))
                and identity(x,"p594")==identity(b,"genis") and x["p594_choice"]==x["reference"]
                and (x["dar_effect"]=="kayıp")== (groups[a]=="shared")
                and (x["genis_hint"]=="True")== (groups[a]=="hint")
                and (path(x["genis_choice"]).pos=="VERB")== (groups[a]=="clause"),
                a+" P595 kaybı ve P594 başlangıcı")
    return groups,guards,lost


def details(row,d,scores,paths,ref_ids,candidates,previous):
    a,ref = row["address"],row["reference"]
    by_seq = owners(scores)
    require(ref==d["key"] and ref_ids==d["ids"] and paths[ref]==[ref_ids]
            and set(d["evidence"])<=set(paths),a+" doğru başlangıç adayı ve dizisi")
    peers = sorted(by_seq[tuple(ref_ids)])
    row.update(candidate_count=len(scores),sequence_count=len(by_seq),ref_owners=len(peers),ref_peers=peers)
    t = Word(row["raw"],ref)
    for arm in ARMS:
        v = d["decisions"][arm]
        first = v["alt"] if v["proposed"] else ref
        require(first==previous[arm+"_choice"] and pack(paths[first][0])==previous[arm+"_ids"],
                a+" "+arm+" ilk öneri ve kayıtlı P595 dizisi")
        row["p595_"+arm+"_choice"] = first
        row["p595_"+arm+"_ids"] = previous[arm+"_ids"]
    for x in scores:
        k = x["key"]
        q = Word(t.raw,k)
        local,soft = d["evidence"].get(k,[(0,"",""),(0,"","")])
        item = dict(address=a,raw=t.raw,group=row["group"],key=k,root=q.p.root,pos=q.pos,
                    chain=q.p.chain,end=q.end,paths=paths[k],reference_match=k==ref,
                    shares_ref_ids=ref_ids in paths[k],noun_plural=q.has(PL),poss=poss(q),
                    same_head=same_head(t,q),local=local[0],local_reason=local[2],
                    wide=soft[0],wide_reason=soft[2],p594_chosen=k==ref)
        for arm in ARMS:
            item["p595_"+arm+"_chosen"] = k==previous[arm+"_choice"]
            item[arm+"_chosen"] = k==row[arm+"_choice"]
        candidates.append(item)


def measure(out,data,tick,saved,groups,candidates,unmatched,audit,replays,lost):
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,archive,pool,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynak çözümlemesi, token dizisi ve korumalar")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P596 iz sırası")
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
            state,_,key,ids,_ = snapshot(states["p594"])
            require((state,key,ids)==identity(b,"genis"),a+" P594 geniş doğrulaması")
            group = groups.get(a,"")
            row = {k:b[k] for k in FIELDS}
            row.update(target=bool(group),group=group,source_note=b["source_note"],
                       ref_ids="",token_source="",candidate_count="",sequence_count="",ref_owners="",
                       category=b["category"],review_note=b["review_note"],prior_group=b["group"],
                       ref_peers="",p595_dar_choice="",p595_dar_ids="",p595_genis_choice="",p595_genis_ids="",
                       p594_effect=b["genis_effect"],
                       p594_mode=b["genis_mode"],p594_reason=b["genis_reason"])
            for f in ("state","effect"):
                for p in ("p587","p588","p589","p590","p591","p592","p593"):
                    row[p+"_"+f] = b[p+"_"+f]
            ref_ids = ref = None
            if d:
                require(d["key"]==key and pack(d["ids"])==ids and d["raw"]==b["raw"],a+" kapalı seçim")
                audit["aligned"] += 1
                scores = archive[j]["scores"]
                paths = {x["key"]:x["paths"] for x in scores}
                require(len(paths)==d["candidates"] and d["ids"] in paths[key],a+" iz kapsamı")
                if "replay" in d:
                    replays.append(replay_one(b,d,paths))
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
                if arm=="p594":
                    require((str(token) if token is not None else "")==b["genis_token"] and
                            (str(morph) if morph is not None else "")==b["genis_morph"],a+" P594 iki ölçüt")
                    continue
                require(cur["route"]==states["p594"]["route"],a+" yönlendirme")
                delta = effect(states["p594"],cur)
                vote = d["decisions"][arm] if d else {}
                if state!="split":
                    require((delta!=UNCHANGED)==bool(vote.get("arms")),a+" "+arm+" kapalı etki")
                if d and delta!=UNCHANGED:
                    require(admitted(Word(d["raw"],d["key"]),d["ids"],paths,arm,vote),a+" yol izni")
                    require(cur["route"]==states["p594"]["route"]=="MORPH" and key2==vote["alt"]
                            and cur["ids"]==vote["ids"]!=states["p594"]["ids"]
                            and paths[key2]==[cur["ids"]],a+" fiziksel yol")
                row[arm+"_effect"] = delta
                row.update({arm+"_"+f:vote.get(f,"") for f in ("mode","reason","alt","strength","family","hint","proposed","basis","owner_pos","predicate","direct")})
            if group:
                require(d and ref and ref_ids,a+" ölçülebilir aday ve dizi")
                details(row,d,scores,paths,ref_ids,candidates,lost[a])
            yield row
        for loc,j in lookup.items():
            rec = dict(address=address(panel,sid,*loc),raw=trace[j]["raw"],key=base[int(j)]["chosen"])
            for arm in ARMS:
                rec[arm] = outputs[arm][int(j)]!=base[int(j)]
                audit[arm+"_unaligned"] += int(rec[arm])
            unmatched.append(rec)
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            (audit["accepted"],audit["aligned"],len(unmatched))==(23708,23706,2),"P596 kaynak kapsamı")


def evaluate(out,tag,data,tick):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P596 kapalı izler")
    saved = {r["address"]:r for r in rows(RUN/"kararlar.tsv.gz")}
    groups,guards,lost = cohorts(saved)
    candidates,unmatched,audit,replays = [],[],Counter(),[]
    rr = list(measure(out,data,tick,saved,groups,candidates,unmatched,audit,replays,lost))
    focus = [r for r in rr if r["target"]]
    require(len(replays)==SCOPE["replay"] and {r["address"] for r in replays}==guards["gains"],
            "İki P594 kazanımına kilitsiz denetim")
    audit["path_count"] = sum(len(c["paths"]) for c in candidates)
    audit["sequences"] = sum(r["sequence_count"] for r in focus)
    audit["ref_id_candidates"] = sum(c["shares_ref_ids"] for c in candidates)
    require(len(rr)==SCOPE["positions"] and audit["sentences"]==SCOPE["sentences"]
            and len(focus)==SCOPE["focus"] and len(candidates)==SCOPE["candidates"]
            and Counter(x["group"] for x in candidates)==SCOPE["by_group"]
            and audit["path_count"]==SCOPE["paths"] and audit["sequences"]==SCOPE["sequences"]
            and Counter(r["ref_owners"] for r in focus)=={1:7,2:1} and audit["ref_id_candidates"]==9
            and Counter(x["address"] for x in candidates)==read(trial.HERE/"kosu_incelemesi.json")["loss_candidates"]
            and all(Counter(c["address"] for c in candidates if c[k])==Counter(list(groups)) for k in
                    ("reference_match","p594_chosen","p595_dar_chosen","p595_genis_chosen","dar_chosen","genis_chosen")),
            "Sekiz konum ve 103 aday")
    scopes = dict(focus=focus)
    for k in GROUPS:
        scopes[k] = [r for r in focus if r["group"]==k]
    for k in ("gains","pending","same","suspect"):
        scopes[k] = [r for r in rr if r["address"] in guards[k]]
    for k in ("DEV","P225"):
        scopes[k] = [r for r in rr if r["panel"]==k]
    scopes["all_positions"] = rr
    results = [metrics(members,arm,k) for k,members in scopes.items() for arm in SYSTEMS]
    summary = {}
    for arm in ARMS:
        s = prior_summary(rr,guards,arm,audit)
        # P596 ayrıca altı açık adresi koruma listelerine ekledi.
        s["preservation"] = (s["kept"]==PROTECT and not any(s[k] for k in
                             ("other_wrong","other","outside","unaligned","losses","token_losses")))
        s["focus"] = next(z for z in results if z["arm"]==arm and z["scope"]=="focus")
        s["kept8"] = sum(r[arm+"_choice"]==r["p594_choice"] and r[arm+"_ids"]==r["p594_ids"] for r in focus)
        s["proposals"] = sum(bool(r[arm+"_proposed"]) for r in focus)
        s["avoided"] = sum(lost[r["address"]][arm+"_effect"]=="kayıp" and
                           r[arm+"_effect"]==UNCHANGED for r in focus)
        s["basis"] = dict(Counter(r[arm+"_basis"] for r in focus if r[arm+"_proposed"]))
        s["replay"] = sum(r[arm+"_recovered"] for r in replays)
        summary[arm] = s
    for z in results:
        arm = z["arm"]
        if z["scope"]=="focus":
            require(z["total"]==z["morph_total"]==z["token_total"]==8 and
                    (arm!="p594" or z["morph_ok"]==z["token_ok"]==8),"Sekiz doğru başlangıç")
        if z["scope"]=="all_positions":
            totals = BASE if arm=="p594" else summary[arm]["totals"]
            delta = 0 if arm=="p594" else summary[arm]["token_gains"]-summary[arm]["token_losses"]
            require((z["morph_total"],z["morph_ok"],z["token_total"],z["token_ok"])==
                    (22409,totals["correct"],21781,21680+delta),"P596 genel ölçüm")
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    losses = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    seq_lost = [r for r in rr if r["p594_token"] is True and any(r[k+"_ids"]!=r["p594_ids"] for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_8.tsv":focus,"degisimler.tsv":changed,"kayiplar.tsv":losses,
              "dizi_kayiplari.tsv":seq_lost,"karar_kaniti.tsv":[r for r in rr if any(r[k+"_proposed"] for k in ARMS)]}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_103.tsv",candidates)
    write_table(out/"hizasiz_2.tsv",unmatched)
    write_table(out/"yeniden_secim_2.tsv",replays)
    write_table(out/"olcumler.tsv",results)
    tick("Dört rakip ve 16 yapay bağlam · 140 aday değerlendirmesi")
    contrasts,items,control = controls()
    four = [r for r in contrasts if r["rival"]]
    require(len(four)==4 and {z["address"] for z in four}==
            set(read(trial.HERE/"kosu_incelemesi.json")["proposed_p596"]["rivals"])
            and all(r["p595_match"] for r in four) and control["p594"]==10 and control["p595"]==14
            and control["owner_cases"]==11,"P594 ve P595 karşıt çiftleri")
    write_table(out/"karsit_16.tsv",contrasts)
    write_table(out/"karsit_4.tsv",four)
    write_table(out/"karsit_adaylar_140.tsv",items)
    keys = ("address","panel","raw","group","context","reference","candidate_count","sequence_count","ref_owners",
            "p594_choice","p595_dar_choice","p595_genis_choice")
    cases = [{k:r[k] for k in (*keys,*(arm+"_"+s for arm in ARMS for s in
              ("choice","morph","token","effect","family","mode","reason","basis","proposed","direct","hint")))}
             for r in focus]
    return summary,results,dict(audit),cases,contrasts,control
