"""Yalnız kapanmış canlı kararları kaynak ve P600 ile karşılaştır."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web, canonical
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p590_fiil_ve_token.olcum import reference_ids
from experiments.p600_genel_kapanis.olcum import index,group,metrics,JUDGED
from experiments.p600_genel_kapanis.izler import signature,choice_signature
from .hazirla import RUN,GOALS,TABLES,reference,require,rows,stream
from .izler import predictions,closed


def compare(a,w,doc,b,cur,j,live):
    panel = b["panel"]
    known = w["source_label_resolved"] if panel=="DEV" else w["full_ids"] is not None
    ref = (w["gold_key"] if panel=="DEV" else canonical(w["key"])) if known else ""
    require(b["raw"]==w["raw"]==doc["text"][w["start"]:w["end"]] and b["reference"]==ref
            and b["document"]==w["document"]==doc["document"] and b["known"]==str(known),
            a+" · kaynak anahtarı")
    state,ids,key = cur["state"],cur["ids"],cur["choice"] or ""
    judged = state in JUDGED
    paths = live["candidates"].get(j,{})
    require((j is not None)==(state in ("correct","wrong","unknown")),a+" · canlı kabul hizası")
    if j is not None:
        require(ids in paths[key],a+" · canlı aday")
    options = paths.get(ref,[]) if judged else []
    target,label = reference_ids(panel,ref,paths,w.get("full_ids")) if judged else (None,"")
    morph = key==ref if judged else None
    token = ids==target if target else None
    member = ids in options if len(options)>1 else None
    if judged:
        require(known and (state=="correct")==bool(morph and (panel=="DEV" or token)),
                a+" · çözümleme ile dizi puanı")
    ids = pack(ids)
    r = {k:b[k] for k in ("address","sentence","document","panel","raw","context","reference","category",
                           "a1","P185_state","subset","shadow_hit","p571_choice","p571_state","p571_ids",
                           "p571_token","genis_choice","genis_state","genis_ids","genis_token","genis_morph",
                           "genis_in_set","route")}
    r.update(known=known,group=group(b["p571_state"],state,ref in paths,len(options),b["category"]),
             expected_group=b["group"],candidate_count=len(paths),reference_paths=len(options),ref_ids=target,
             token_source=label,live_state=state,live_choice=key,live_ids=ids,live_route=cur["route"],
             live_morph=morph,live_token=token,live_in_set=member,live_rejected=cur["correct_rejected"],
             steps=live["steps"].get(j,[]),veto=live["veto"].get(j,{}),
             ids_changed=ids!=b["p571_ids"],choice_changed=key!=b["p571_choice"])
    flags = dict(state=state!=b["genis_state"],choice=key!=b["genis_choice"],ids=ids!=b["genis_ids"],
                 route=cur["route"]!=b["route"],rejected=str(cur["correct_rejected"])!=b["genis_rejected"],
                 reference=(pack(target) if target else "")!=b["ref_ids"])
    r["differences"] = [k for k,val in flags.items() if val]
    r["match"] = not r["differences"]
    return r


def compare_sentence(doc,panel,live,archive):
    sid = doc["sentence"]
    require((panel,sid)==(archive["panel"],archive["sentence"]),sid+" · P600 sırası")
    trace = archive["trace"]
    spans = live["spans"]
    pool = live["candidates"]
    same_paths = pool.keys()==trace.keys() and all(
        d["paths"]==pool[j] and (d["start"],d["end"])==(spans[int(j)]["start"],spans[int(j)]["end"])
        for j,d in trace.items())
    result = dict(panel=panel,sentence=sid,tokens=live["tokens"],slots=live["slots"],
                  accepted=len(pool),candidates=sum(map(len,pool.values())),
                  paths=sum(len(opt) for each in pool.values() for opt in each.values()),
                  ambiguous=sum(len(each)>1 for each in pool.values()),seconds=live["seconds"],
                  applied=len(live["applied"]),veto=len(live["veto"]),same_paths=same_paths)
    for arm,field in (("p571","baseline"),("genis","spans")):
        result[arm+"_ids"] = signature(live[field])==archive["hashes"][arm]
        result[arm+"_choice"] = choice_signature(live[field])==archive["choice_hashes"][arm]
    return result


def evaluate(out,tag,data,cfg,tick):
    closed(out,tag,data)
    baseline = reference(cfg)
    saved = index(RUN/"kararlar.tsv.gz")
    refs = dict(DEV=dev_reference(),P225=web_reference()[0])
    rr,docs,unaligned = [],[],[]
    for n,((panel,doc,live),archive) in enumerate(zip(predictions(out,data),stream(RUN/"izler.jsonl.gz"),strict=True),1):
        docs.append(compare_sentence(doc,panel,live,archive))
        spans = live["spans"]
        lookup = {(spans[int(j)]["start"],spans[int(j)]["end"]):j for j in live["candidates"]}
        require(len(lookup)==len(live["candidates"]),"Tekil kabul aralığı")
        web = archived_web(spans) if panel=="P225" else None
        sid = doc["sentence"]
        for w in refs[panel].pop(sid):
            loc = w["start"],w["end"]
            a = address(panel,sid,*loc)
            b = saved.pop(a)
            j = lookup.pop(loc,None)
            cur = dev_one(w,spans,"live") if panel=="DEV" else web_one(w,spans,web,"live")[0]
            rr.append(compare(a,w,doc,b,cur,j,live))
        for loc,j in lookup.items():
            s = spans[int(j)]
            d = archive["trace"].get(j,{})
            unaligned.append(dict(address=address(panel,sid,*loc),raw=doc["text"][slice(*loc)],
                                  choice=s["chosen"],ids=s["ids"],same=s["chosen"]==d.get("key")
                                  and s["ids"]==d.get("ids")))
        if n%500==0 or n==2497:
            tick(f"Kaynak · {n}/2497 cümle · {len(rr)}/28450 karar")
    require(not saved and not any(refs.values()) and len(rr)==28450 and len(docs)==2497,"P601 kaynak kapsamı")
    return summarize(out,rr,docs,unaligned,baseline)


def summarize(out,rr,docs,unaligned,baseline):
    def pick(test):
        return {r["address"] for r in rr if test(r)}
    addresses = pick(lambda r:True)
    require(len(addresses)==len(rr),"P601 adres tekrarı")
    former = pick(lambda r:r["p571_state"]=="correct")
    previous = pick(lambda r:r["p571_token"]=="True")
    new = pick(lambda r:r["live_state"]=="correct")
    tokens = pick(lambda r:r["live_token"] is True)
    changed_ids = pick(lambda r:r["ids_changed"])
    changed = changed_ids | pick(lambda r:r["choice_changed"] or r["p571_state"]!=r["live_state"])
    gains = new-former
    remaining = pick(lambda r:r["live_state"]=="wrong")
    expected = dict(original=former,original_token=previous,gains=set(baseline["total_gains"]),
                    correct=pick(lambda r:r["genis_state"]=="correct"),
                    token=pick(lambda r:r["genis_token"]=="True"),
                    remaining=pick(lambda r:r["genis_state"]=="wrong"),
                    **{k:set(z) for k,z in baseline["remaining"].items()})
    for k in ("blocks","history","prior4","token_gains"):
        expected[k] = set(index(RUN/{"prior4":"p597_4.tsv","blocks":"engel_27.tsv","history":"tarihsel_489.tsv",
                                     "token_gains":"dizi_kazanimlari.tsv"}[k]))
    expected["same_ids"] = expected["gains"]-expected["token_gains"]-expected["prior4"]
    require({k:len(z) for k,z in expected.items()}==GOALS and all(z<=addresses for z in expected.values()),
            "P600 koruma kapsamı")
    mismatch = pick(lambda r:not r["match"])
    actual = dict(original=former-changed,original_token=previous&tokens,gains=gains,correct=new,
                  token=tokens,token_gains=tokens-previous,remaining=remaining,same_ids=gains-changed_ids,
                  prior4=pick(lambda r:r["address"] in gains and r["live_in_set"] is True),
                  blocks=pick(lambda r:r["P185_state"]=="wrong" and r["live_state"]=="bpe" and r["match"]),
                  history=pick(lambda r:r["shadow_hit"]=="True" and r["subset"] in ("original","additional")
                               and r["match"]))
    for k in baseline["remaining"]:
        actual[k] = pick(lambda r:r["group"]==k)
    extras = dict(all_positions=addresses,changes=changed,mismatch=mismatch,lost=former-new,
                  lost_token=previous-tokens,new_wrong=remaining-expected["remaining"],
                  missed_gains=expected["gains"]-gains,rejected=pick(lambda r:r["live_rejected"]),
                  DEV=pick(lambda r:r["panel"]=="DEV"),P225=pick(lambda r:r["panel"]=="P225"),
                  panel=pick(lambda r:bool(r["subset"])))
    groups = dict(actual,**extras)
    controls,diffs,errors = [],[],[]
    for k,want in expected.items():
        hit = actual[k]
        controls.append(dict(group=k,expected=len(want),actual=len(hit),common=len(hit&want),
                             missing=len(want-hit),extra=len(hit-want)))
        for kind,items in (("eksik",want-hit),("fazla",hit-want)):
            diffs.extend(dict(group=k,address=a,difference=kind) for a in sorted(items))
        if hit!=want:
            errors.append(k+" · adres farkı")
    same = {k:sum(d[k] for d in docs) for k in
            ("same_paths","p571_ids","p571_choice","genis_ids","genis_choice")}
    totals = {k:sum(d[k] for d in docs) for k in
              ("slots","accepted","candidates","paths","ambiguous","tokens","applied","veto","seconds")}
    for k,val in same.items():
        if val!=len(docs):
            errors.append(k+" · cümle farkı")
    for key in ("slots","accepted","candidates","paths","ambiguous","tokens"):
        if totals[key]!=baseline["counts"]["genis_tokens" if key=="tokens" else key]:
            errors.append(key+" · kapsam farkı")
    if mismatch or changed!=expected["gains"] or totals["veto"]:
        errors.append("Karar, müdahale veya veto farkı")
    if ({x["address"] for x in unaligned}!=set(index(RUN/"hizasiz_2.tsv")) or
            len(unaligned)!=2 or not all(x["same"] for x in unaligned)):
        errors.append("Hizasız kabul farkı")
    measures = []
    for k,items in groups.items():
        data = [r for r in rr if r["address"] in items]
        measures.append(metrics(data,"live",k))
        if k in TABLES:
            write_table(out/TABLES[k],data,list(rr[0]))
    for k in ("all_positions","DEV","P225","panel"):
        old = next(x for x in baseline["metrics"] if x["arm"]=="genis" and x["scope"]==k)
        new_measure = next(x for x in measures if x["scope"]==k)
        if dict(old,arm="live")!=new_measure:
            errors.append(k+" · ölçüm farkı")
    require(set(TABLES)<=groups.keys(),"P601 tablo listesi")
    write_table(out/"cumleler.tsv",docs)
    write_table(out/"hizasiz_2.tsv",unaligned,["address","raw","choice","ids","same"])
    write_table(out/"olcumler.tsv",measures)
    write_table(out/"korumalar.tsv",controls)
    write_table(out/"adres_farklari.tsv",diffs,["group","address","difference"])
    return dict(passed=not errors,errors=errors,positions=len(rr),sentences=len(docs),
                same=same,counts=totals,controls=controls,metrics=measures,
                sizes={k:len(z) for k,z in groups.items()},matched=len(rr)-len(mismatch),
                unaligned=len(unaligned),same_unaligned=sum(r["same"] for r in unaligned),
                step_counts=dict(Counter(r["steps"][-1] for r in rr if r["steps"] and r["address"] in gains)),
                actual_gains=sorted(gains),actual_wrong=sorted(remaining))
