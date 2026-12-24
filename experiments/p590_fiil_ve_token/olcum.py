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
from .izler import batches,views,seal,signature
from .kural import owners,path


def cohorts(saved):
    review = read(prev.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p590"]
    def select(fn):
        return {a for a,b in saved.items() if fn(b)}
    focus = set(plan["focus"])
    groups = {k:set(plan[k]) for k in GROUPS}
    wrong = select(lambda b:b["genis_state"]=="wrong")
    shared = set(plan["shared_rival"])
    require(len(saved)==28450 and Counter(b["genis_state"] for b in saved.values())==BASE
            and {k:len(v) for k,v in groups.items()}==GROUPS and len(focus)==13
            and focus==groups["supported"]|groups["deferred"]==select(lambda b:b["group"]=="verb")
            and len(shared)==7 and groups["supported"]<shared<focus
            and groups["supported"]=={a for a in focus if saved[a]["genis_mode"]=="ortak dizi"}
            and all(saved[a]["genis_mode"]=="erteleme" for a in groups["deferred"])
            and len({(saved[a]["panel"],saved[a]["sentence"]) for a in focus})==13
            and Counter(saved[a]["panel"] for a in focus)==dict(DEV=11,P225=2),"P589 fiil kapsamı")
    guards = {k:set(review["remaining_185"][k]) for k in ("gaps","shared","multiple","repeats")}
    guards.update(correct=select(lambda b:b["genis_state"]=="correct"),
                  gains=select(lambda b:b["genis_effect"]=="kazanım"),
                  prior41=select(lambda b:b["p587_effect"]=="kazanım"),
                  recovered=select(lambda b:b["p588_effect"]=="kazanım"),
                  blocks=select(lambda b:b["P185_state"]=="wrong" and b["genis_state"]=="bpe"),
                  history=select(lambda b:b["shadow_hit"]=="True" and b["subset"] in ("original","additional")),
                  comparison=groups["comparison"],remaining=set(plan["remaining"]))
    require({k:len(v) for k,v in guards.items()}==PROTECT
            and all(guards[k]==set(plan[k]) for k in ("gains","prior41","recovered","gaps"))
            and guards["gains"]|guards["prior41"]|guards["recovered"]<=guards["correct"]
            and guards["comparison"]<guards["remaining"]
            and Counter(saved[a]["genis_state"] for a in guards["history"])==dict(correct=484,bpe=5)
            and wrong==focus.union(*(guards[k] for k in ("remaining","gaps","shared","multiple","repeats"))),
            "P589 koruma listeleri")
    return {a:k for k,items in groups.items() for a in items},guards,shared


def reference_ids(panel,ref,paths,web_ids):
    # DEV etiketinde bağımsız fiziksel kimlikler yok. Çoklu yol arasından seçim yapma.
    if panel=="P225":
        return (web_ids,"P225 full_ids") if web_ids else (None,"web dizisi yok")
    seq = paths.get(ref,[])
    if not seq:
        return None,"DEV adayı yok"
    if len(seq)!=1 or not seq[0]:
        return None,"DEV tekil yol yok"
    return seq[0],"P578 tekil DEV yolu"


def matches(choice,ids,ref,gold_ids):
    return (choice==ref if ref else None, ids==gold_ids if gold_ids else None)


def contrast(a,b):
    p,q = path(a),path(b)
    if p.root!=q.root:
        return "kök ve çatı" if any(t.startswith("VOICE_") for t in p.tags+q.tags) else "kök"
    if p.end!=q.end:
        return "son tür"
    if any(t.startswith("POSS_") for t in p.tags+q.tags):
        return "sayı ve iyelik"
    return "ek zinciri"


def details(row,d,scores,paths,ref_ids,candidates,sequences):
    a,ref = row["address"],row["reference"]
    require(ref_ids and paths.get(ref)==[ref_ids] and pack(ref_ids)!=row["p589_ids"]
            and all(len(seq)==1 and seq[0] for seq in paths.values()),a+" kayıtlı aday yolları")
    by_seq = owners(scores)
    siblings = by_seq[tuple(ref_ids)]-{ref}
    row.update(candidate_count=len(scores),sequence_count=len(by_seq),ref_siblings=sorted(siblings),
               shared_rival=bool(siblings),contrast=contrast(d["key"],ref))
    for x in scores:
        k = x["key"]
        ids = x["paths"][0]
        p = path(k)
        same = by_seq[tuple(ids)]
        morph,token = matches(k,ids,ref,ref_ids)
        item = dict(address=a,raw=row["raw"],group=row["group"],key=k,root=p.root,pos=p.pos,
                    chain=p.chain,end=p.end,ids=ids,owners=len(same),siblings=sorted(same-{k}),
                    morph_match=morph,token_match=token,local=x["local"],wide=x["wide"],
                    local_reason=x["local_reason"],wide_reason=x["wide_reason"])
        for arm in SYSTEMS:
            item[arm+"_chosen"] = row[arm+"_choice"]==k
            item[arm+"_same_ids"] = row[arm+"_ids"]==pack(ids)
        candidates.append(item)
    if row["target"]:
        for seq,keys in sorted(by_seq.items()):
            sequences.append(dict(address=a,raw=row["raw"],ids=seq,owners=len(keys),keys=sorted(keys),
                                  token_match=list(seq)==ref_ids,
                                  **{arm:row[arm+"_ids"]==pack(list(seq)) for arm in SYSTEMS}))


def measure(out,data,tick,saved,groups,candidates,sequences,unmatched,audit):
    refs = {"DEV":dev_reference(),"P225":web_reference()[0]}
    logs = stream(out/"izler.jsonl.gz")
    last = None
    for panel,doc,base,archive,pool,_ in batches(data):
        if panel!=last:
            tick(panel+" · kaynak çözümlemesi, token dizisi ve korumalar")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P590 iz sırası")
        trace = line["trace"]
        outputs = views(base,trace)
        require({k:signature(v) for k,v in outputs.items()}==line["hashes"],sid+" kapalı kimlikler")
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
            state,_,key,ids,_ = snapshot(states["p589"])
            require((state,key,ids)==identity(b,"genis"),a+" P589 geniş doğrulaması")
            group = groups.get(a,"")
            row = {k:b[k] for k in FIELDS}
            row.update(target=group in ("supported","deferred"),group=group,source_note=b["source_note"],
                       ref_ids="",token_source="",candidate_count="",sequence_count="",ref_siblings="",
                       shared_rival=False,contrast="",p589_effect=b["genis_effect"],
                       p589_mode=b["genis_mode"],p589_reason=b["genis_reason"])
            for f in ("state","effect"):
                for p in ("p587","p588"):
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
                if arm=="p589":
                    continue
                delta = effect(states["p589"],cur)
                vote = d["decisions"][arm] if d else {}
                if state!="split":
                    require((delta!=UNCHANGED)==bool(vote.get("arms")),a+" "+arm+" kapalı etki")
                if d and delta!=UNCHANGED:
                    require(cur["route"]==states["p589"]["route"]=="MORPH" and key2==vote["alt"]
                            and cur["ids"]==vote["ids"]!=states["p589"]["ids"]
                            and paths[key2]==[cur["ids"]],a+" fiziksel yol")
                row[arm+"_effect"] = delta
                row.update({arm+"_"+f:vote.get(f,"") for f in ("mode","reason","alt","strength","siblings")})
            if group:
                require(d and ref and ref_ids,a+" ölçülebilir aday ve dizi")
                details(row,d,scores,paths,ref_ids,candidates,sequences)
            yield row
        for loc,j in lookup.items():
            rec = dict(address=address(panel,sid,*loc),raw=trace[j]["raw"],key=base[int(j)]["chosen"])
            for arm in ARMS:
                rec[arm] = outputs[arm][int(j)]!=base[int(j)]
                audit[arm+"_unaligned"] += int(rec[arm])
            unmatched.append(rec)
    require(not saved and not any(refs.values()) and next(logs,None) is None and
            (audit["accepted"],audit["aligned"],len(unmatched))==(23708,23706,2),"P590 kaynak kapsamı")


def metrics(records,arm,scope):
    """Bilinmeyen referanslar dışarıda kalır. İki ölçütün paydaları ayrı tutulur."""
    pairs = [(r[arm+"_morph"],r[arm+"_token"]) for r in records]
    return dict(scope=scope,arm=arm,total=len(pairs),
                morph_total=sum(m is not None for m,t in pairs),morph_ok=sum(m is True for m,t in pairs),
                token_total=sum(t is not None for m,t in pairs),token_ok=sum(t is True for m,t in pairs),
                both=sum(m is True and t is True for m,t in pairs),
                morph_only=sum(m is True and t is False for m,t in pairs),
                token_only=sum(m is False and t is True for m,t in pairs),
                neither=sum(m is False and t is False for m,t in pairs))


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
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P590 kapalı kararlar")
    saved = {r["address"]:r for r in rows(RUN/"kararlar.tsv.gz")}
    groups,guards,shared = cohorts(saved)
    candidates,sequences,unmatched,audit = [],[],[],Counter()
    rr = list(measure(out,data,tick,saved,groups,candidates,sequences,unmatched,audit))
    targets = [r for r in rr if r["target"]]
    main = [z for z in candidates if z["group"]!="comparison"]
    separate = [z for z in candidates if z["group"]=="comparison"]
    scopes = dict(focus=targets,shared=[r for r in targets if r["shared_rival"]])
    for key in GROUPS:
        scopes[key] = [r for r in rr if r["group"]==key]
    require(len(targets)==13 and len(main)==132 and len(separate)==6 and
            {r["address"] for r in scopes["shared"]}==shared and len(sequences)==78 and
            Counter(z["owners"] for z in sequences)=={1:26,2:50,3:2},"P590 aday ve dizi dağılımı")
    require(all(Counter(z["address"] for z in candidates if z[k])==Counter(list(groups))
                for k in ("morph_match",*(s+"_chosen" for s in SYSTEMS))) and
            all(Counter(z["address"] for z in sequences if z[k])==Counter(r["address"] for r in targets)
                for k in ("token_match",*SYSTEMS)), "P590 her konumda tek seçim")
    audit["candidate_token_only"] = sum(z["token_match"] and not z["morph_match"] for z in main)
    audit["candidate_morph_ok"] = sum(z["morph_match"] for z in main)
    audit["candidate_token_ok"] = sum(z["token_match"] for z in main)
    scopes.update(DEV=[r for r in rr if r["panel"]=="DEV"],P225=[r for r in rr if r["panel"]=="P225"],
                  all_positions=rr)
    results = [metrics(members,arm,k) for k,members in scopes.items() for arm in SYSTEMS]
    for z in results:
        if z["scope"] in ("focus","shared",*GROUPS):
            require(z["total"]==z["morph_total"]==z["token_total"]==
                    z["both"]+z["morph_only"]+z["token_only"]+z["neither"],"P590 ölçüm paydası")
    summary = {k:summarize(rr,guards,k,audit) for k in ARMS}
    for arm in ARMS:
        summary[arm]["focus"] = next(z for z in results if z["scope"]=="focus" and z["arm"]==arm)
    changed = [r for r in rr if any(r[k+"_effect"]!=UNCHANGED for k in ARMS)]
    lost = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    tables = {"kararlar.tsv.gz":rr,"inceleme_13.tsv":targets,"degisimler.tsv":changed,"kayiplar.tsv":lost,
              "ortak_yol_7.tsv":scopes["shared"],"destek_2.tsv":scopes["supported"],
              "erteleme_11.tsv":scopes["deferred"]}
    for k,name in TABLES.items():
        tables[name] = [r for r in rr if r["address"] in guards[k]]
    for name,group in tables.items():
        write_table(out/name,group,list(rr[0]))
    write_table(out/"adaylar_132.tsv",main)
    write_table(out/"diziler_78.tsv",sequences)
    write_table(out/"karsit_adaylar_6.tsv",separate)
    write_table(out/"hizasiz_2.tsv",unmatched)
    write_table(out/"olcumler.tsv",results)
    cases = [{k:r[k] for k in ("raw","group","contrast","shared_rival","p589_morph","p589_token",
              "dar_morph","dar_token","genis_morph","genis_token","dar_mode","genis_mode","genis_reason")}
             for r in targets+scopes["comparison"]]
    return summary,results,dict(audit),cases
