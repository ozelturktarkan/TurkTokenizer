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
from .hazirla import RUN,prev,SCOPE,PROTECT,BASE,GROUPS,TABLES,ARMS,SYSTEMS,require,read,rows,stream
from .izler import batches,views,seal,signature,choice_signature
from experiments.p590_fiil_ve_token.kural import owners,path
from experiments.p590_fiil_ve_token.olcum import metrics, matches, reference_ids
from .kural import REVIEW, Word, WEAK, PPL
from .karsit import compare_pairs

CATEGORIES = dict(B="İyelik ve kişi",I="İki okuma da tartışmalı")


def cohorts(saved):
    review = read(prev.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p594"]
    def select(fn):
        return {a for a,b in saved.items() if fn(b)}
    focus = set(plan["focus"])
    groups = {k:set(v) for k,v in plan["groups"].items()}
    wrong = select(lambda b:b["genis_state"]=="wrong")
    require(len(saved)==28450 and Counter(b["genis_state"] for b in saved.values())==BASE
            and {k:len(v) for k,v in groups.items()}==GROUPS and set().union(*groups.values())==focus
            and len(focus)==8 and focus==select(lambda b:b["genis_state"]=="wrong"
                and b["a1"]=="present" and b["genis_token"]=="False" and b["category"]!="S")
            and len({(saved[a]["panel"],saved[a]["sentence"]) for a in focus})==8
            and Counter(saved[a]["panel"] for a in focus)==dict(DEV=7,P225=1)
            and all(saved[a]["category"]==k and saved[a]["review_note"] for k,g in groups.items() for a in g)
            and {a for a in focus if saved[a]["third_status"]=="inceleme önerisi"}==set(plan["diagnostics"])
            and {a for a in focus if saved[a]["ref_owners"]=="2"}==set(plan["shared"]),
            "P593 kapsam ve kaynak grupları")
    guards = dict(correct=select(lambda b:b["genis_state"]=="correct"),
                  token=select(lambda b:b["genis_token"]=="True"),
                  gains=select(lambda b:b["genis_effect"]=="kazanım"),
                  weak5=select(lambda b:b["genis_effect"]=="kazanım" and b["genis_strength"]=="1"),
                  prior9=select(lambda b:b["p592_effect"]=="kazanım"),
                  prior12=select(lambda b:b["p591_effect"]=="kazanım"),
                  flagged7=set(plan["flagged7"]),
                  suspect=select(lambda b:b["category"]=="S"),
                  prior2=select(lambda b:b["p590_effect"]=="kazanım"),
                  prior19=select(lambda b:b["p589_effect"]=="kazanım"),
                  prior41=select(lambda b:b["p587_effect"]=="kazanım"),
                  recovered=select(lambda b:b["p588_effect"]=="kazanım"),
                  blocks=select(lambda b:b["P185_state"]=="wrong" and b["genis_state"]=="bpe"),
                  history=select(lambda b:b["shadow_hit"]=="True" and b["subset"] in ("original","additional")),
                  gaps=select(lambda b:b["genis_state"]=="wrong" and b["a1"]=="absent"),
                  multiple=select(lambda b:b["genis_state"]=="wrong" and b["a1"]=="present" and not b["genis_token"]))
    require({k:len(v) for k,v in guards.items()}==PROTECT and
            all(guards[k]==set(plan[k]) for k in ("gains","weak5","prior9","prior12","prior2","prior19","prior41","recovered",
                                                   "gaps","multiple","suspect"))
            and guards["weak5"]<guards["gains"] and guards["prior9"]<=guards["correct"]
            and guards["flagged7"]<guards["prior12"] and guards["gains"]<=guards["token"]
            and guards["gains"]|guards["prior12"]|guards["prior2"]|guards["prior19"]|guards["prior41"]|guards["recovered"]<=guards["correct"]
            and Counter(saved[a]["genis_state"] for a in guards["history"])==dict(correct=484,bpe=5)
            and wrong==focus|guards["gaps"]|guards["multiple"]|guards["suspect"],"P593 koruma listeleri")
    return {a:k for k,items in groups.items() for a in items},guards


def details(row,d,scores,paths,ref_ids,candidates):
    a,ref,base = row["address"],row["reference"],d["key"]
    by_seq = owners(scores)
    require(ref_ids and paths.get(ref)==[ref_ids] and ref_ids!=d["ids"] and d["ids"] in paths[base]
            and set(d["evidence"])<=set(paths),a+" kaynak adayı ve dizi")
    peers = sorted(by_seq[tuple(ref_ids)])
    row.update(candidate_count=len(scores),sequence_count=len(by_seq),ref_owners=len(peers),
               old_pos=path(base).end,reference_pos=path(ref).end,ref_peers=peers,
               other_keys=len(paths)-2,comma_left=d["before"],comma_right=d["after"])
    audits = []
    for x in scores:
        k = x["key"]
        p = path(k)
        is_other = k not in (base,ref)
        local,soft = d["evidence"].get(k,[(0,"",""),(0,"","")])
        evidence = local if local[1] else soft
        diagnostic = is_other and evidence[0]==REVIEW
        if diagnostic:
            audits.append(dict(key=k,paths=x["paths"],reason=evidence[2],hint=not local[1]))
        item = dict(address=a,raw=row["raw"],group=row["group"],key=k,root=p.root,pos=p.pos,
                    chain=p.chain,end=p.end,paths=x["paths"],shares_ref_ids=ref_ids in x["paths"],
                    reference_match=k==ref,other=is_other,review_only=diagnostic,
                    local=local[0],local_reason=local[2],wide=soft[0],wide_reason=soft[2],
                    isolated=len(x["paths"])==1 and bool(x["paths"][0]) and
                             by_seq.get(tuple(x["paths"][0]))=={k})
        for arm in SYSTEMS:
            item[arm+"_chosen"] = row[arm+"_choice"]==k
            if diagnostic:
                require(not item[arm+"_chosen"],a+" inceleme önerisi ayrı kalmalı")
        candidates.append(item)
    row["diagnostics"] = audits
    row["third_status"] = ("inceleme önerisi" if audits else
                           "üçüncü aday yok" if len(paths)==2 else "başka aday var, kanıt yetersiz")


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
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P594 iz sırası")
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
            state,_,key,ids,_ = snapshot(states["p593"])
            require((state,key,ids)==identity(b,"genis"),a+" P593 geniş doğrulaması")
            group = groups.get(a,"")
            row = {k:b[k] for k in FIELDS}
            row.update(target=bool(group),group=group,source_note=b["source_note"],
                       ref_ids="",token_source="",candidate_count="",sequence_count="",ref_owners="",
                       category=b["category"],review_note=b["review_note"],prior_group=b["group"],
                       ref_peers="",other_keys="",third_status="",diagnostics="",comma_left="",comma_right="",
                       old_pos="",reference_pos="",p593_effect=b["genis_effect"],
                       p593_mode=b["genis_mode"],p593_reason=b["genis_reason"])
            for f in ("state","effect"):
                for p in ("p587","p588","p589","p590","p591","p592"):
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
                if arm=="p593":
                    require((str(token) if token is not None else "")==b["genis_token"] and
                            (str(morph) if morph is not None else "")==b["genis_morph"],a+" P593 iki ölçüt")
                    continue
                require(cur["route"]==states["p593"]["route"],a+" yönlendirme")
                delta = effect(states["p593"],cur)
                vote = d["decisions"][arm] if d else {}
                if state!="split":
                    require((delta!=UNCHANGED)==bool(vote.get("arms")),a+" "+arm+" kapalı etki")
                if d and delta!=UNCHANGED:
                    require(cur["route"]==states["p593"]["route"]=="MORPH" and key2==vote["alt"]
                            and cur["ids"]==vote["ids"]!=states["p593"]["ids"]
                            and paths[key2]==[cur["ids"]],a+" fiziksel yol")
                row[arm+"_effect"] = delta
                row.update({arm+"_"+f:vote.get(f,"") for f in ("mode","reason","alt","strength","family","hint")})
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
            (audit["accepted"],audit["aligned"],len(unmatched))==(23708,23706,2),"P594 kaynak kapsamı")


def summarize(rr,guards,arm,audit):
    col = arm+"_effect"
    changed = [r for r in rr if r[col]!=UNCHANGED]
    counts = Counter(r[col] for r in changed)
    changed_ids = {r["address"] for r in changed}
    kept = {k:len(s-changed_ids) for k,s in guards.items()}
    lost_ids = {r["address"] for r in rr if r["address"] in guards["token"] and
                (r[arm+"_ids"]!=r["p593_ids"] or r[arm+"_token"] is not True)}
    kept["token"] = len(guards["token"]-lost_ids)
    gained = sum(r["p593_token"] is False and r[arm+"_token"] is True for r in rr)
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
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P594 kapalı kararlar")
    saved = {r["address"]:r for r in rows(RUN/"kararlar.tsv.gz")}
    groups,guards = cohorts(saved)
    candidates,unmatched,audit = [],[],Counter()
    rr = list(measure(out,data,tick,saved,groups,candidates,unmatched,audit))
    focus = [r for r in rr if r["target"]]
    scopes = dict(focus=focus)
    for k in GROUPS:
        scopes[k] = [r for r in focus if r["group"]==k]
    shared = [r for r in focus if r["ref_owners"]>1]
    audit["path_count"] = sum(len(c["paths"]) for c in candidates)
    audit["sequences"] = sum(r["sequence_count"] for r in focus)
    audit["ref_shared"] = len(shared)
    audit["ref_id_candidates"] = sum(c["shares_ref_ids"] for c in candidates)
    audit["review_only"] = sum(c["review_only"] for c in candidates)
    require(len(rr)==28450 and audit["sentences"]==2497 and len(focus)==8
            and len(candidates)==70 and Counter(z["group"] for z in candidates)==SCOPE["by_group"]
            and all(Counter(z["address"] for z in candidates if z[k])==Counter(list(groups))
                    for k in ("reference_match",*(arm+"_chosen" for arm in SYSTEMS)))
            and Counter(r["ref_owners"] for r in focus)=={1:7,2:1}
            and audit["path_count"]==SCOPE["paths"] and audit["sequences"]==SCOPE["sequences"]
            and audit["ref_id_candidates"]==9 and sorted(r["other_keys"] for r in scopes["I"])==[0,2,10],
            "P594 aday ve yol sayıları")
    prior = {(r["address"],r["key"]):r for r in rows(RUN/"adaylar_129.tsv") if r["address"] in groups}
    require(len(prior)==len(candidates) and all(prior[c["address"],c["key"]]["paths"]==pack(c["paths"])
            for c in candidates),"P593 hedef yolları")
    surfaces = {Word(r["raw"]).form for r in focus}
    same = [r for r in rr if not r["target"] and Word(r["raw"]).form in surfaces]
    audit["same_surface"] = len(same)
    scopes.update(same=same,shared=shared,suspect=[r for r in rr if r["address"] in guards["suspect"]],
                  DEV=[r for r in rr if r["panel"]=="DEV"],P225=[r for r in rr if r["panel"]=="P225"],
                  all_positions=rr)
    results = [metrics(members,arm,k) for k,members in scopes.items() for arm in SYSTEMS]
    summary = {k:summarize(rr,guards,k,audit) for k in ARMS}
    for arm in ARMS:
        weak = [r for r in rr if r[arm+"_strength"]==WEAK and r[arm+"_family"]==PPL
                and r[arm+"_effect"]!=UNCHANGED]
        summary[arm]["transfer"] = dict(changes=len(weak),
             gains=sum(r[arm+"_effect"]=="kazanım" for r in weak),
             losses=sum(r[arm+"_effect"]=="kayıp" for r in weak),
             outside=sum(not r["target"] for r in weak))
    for z in results:
        k,arm = z["scope"],z["arm"]
        if k in ("focus","shared","suspect",*GROUPS):
            require(z["total"]==z["morph_total"]==z["token_total"] and
                    (arm!="p593" or z["morph_ok"]==z["token_ok"]==0),"P594 odak ölçütleri")
        if k=="all_positions":
            totals = BASE if arm=="p593" else summary[arm]["totals"]
            delta = 0 if arm=="p593" else summary[arm]["token_gains"]-summary[arm]["token_losses"]
            require((z["morph_total"],z["morph_ok"],z["token_total"],z["token_ok"])==
                    (22409,totals["correct"],21781,21678+delta),"P594 genel ölçütler")
        if k=="focus" and arm in ARMS:
            summary[arm]["focus"] = z
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    lost = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    seq_lost = [r for r in rr if r["p593_token"] is True and any(r[k+"_ids"]!=r["p593_ids"] for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_8.tsv":focus,"degisimler.tsv":changed,"kayiplar.tsv":lost,
              "dizi_kayiplari.tsv":seq_lost,"ucuncu_okuma_3.tsv":scopes["I"],"ortak_dizi.tsv":shared}
    tables["ayni_yazim.tsv"] = same
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_70.tsv",candidates)
    write_table(out/"hizasiz_2.tsv",unmatched)
    write_table(out/"olcumler.tsv",results)
    tick("Sekiz karşıt çift · 16 yapay bağlamda 140 aday değerlendirmesi")
    contrasts,items,control = compare_pairs(focus,candidates)
    write_table(out/"karsit_16.tsv",contrasts)
    write_table(out/"karsit_adaylar_140.tsv",items)
    cases = [{k:r[k] for k in ("address","panel","raw","group","prior_group","review_note","context","reference",
              "p593_choice","dar_choice","genis_choice","dar_effect","genis_effect","dar_morph","genis_morph",
              "dar_token","genis_token","dar_mode","genis_mode","dar_reason","genis_reason","genis_hint",
              "candidate_count","other_keys","third_status","diagnostics","ref_peers","comma_left","comma_right")}
             for r in focus]
    return summary,results,dict(audit),cases,contrasts,control
