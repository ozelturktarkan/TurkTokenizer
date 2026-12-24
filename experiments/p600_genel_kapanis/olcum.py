"""Sabit kararları DEV ve P225 kaynaklarına hizala. Morfoloji, rota ve dizi ayrı sayılır."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web, canonical
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p590_fiil_ve_token.olcum import reference_ids
from .hazirla import C, RUN, SCOPE, require, read, rows, stream
from .izler import originals, rebuild, signature, choice_signature, seal

ARMS = ("p571","genis")
JUDGED = ("correct","wrong")


def index(path):
    data = rows(path)
    result = {r["address"]:r for r in data}
    require(len(result)==len(data),path.name+" · yinelenen adres")
    return result


def group(before,after,in_pool,npaths,category):
    if before=="wrong" and after=="correct":
        return "gains"
    if after!="wrong":
        return ""
    if not in_pool:
        return "gaps"
    if npaths>1:
        return "multiple"
    return "suspect" if category=="S" else "pending"


def indicator(v):
    return "" if v is None else str(v)


def compare(a,w,panel,sid,old,b,states,d):
    known = w["source_label_resolved"] if panel=="DEV" else w["full_ids"] is not None
    ref = (w["gold_key"] if panel=="DEV" else canonical(w["key"])) if known else ""
    require(old["panel"]==b["panel"]==panel and old["raw"]==b["raw"]==w["raw"]
            and old["reference"]==b["reference"]==ref and old["a1"]==b["a1"]
            and old["p571_state"]==b["p571_state"] and old["p571_route"]==states["p571"]["route"],
            a+" · P571 ile P597 kaynak kimliği")
    state = states["genis"]["state"]
    require(bool(d)==(state in (*JUDGED,"unknown")) and
            states["p571"]["route"]==states["genis"]["route"],a+" · kabul hizası ve rota")
    paths = d["paths"] if d else {}
    judged = state in JUDGED
    options = paths.get(ref,[]) if judged else []
    target,label = (None,"")
    if judged:
        require(known and ref and old["a1"]==("present" if ref in paths else "absent"),
                a+" · A1 aday desteği")
        target,label = reference_ids(panel,ref,paths,w.get("full_ids"))
        require((pack(target) if target else "")==b["ref_ids"] and label==b["token_source"],
                a+" · dizi kaynağı")
    category = b["category"]
    kind = group(states["p571"]["state"],state,ref in paths,len(options),category)
    r = dict(address=a,panel=panel,sentence=sid,document=old["document"],raw=w["raw"],context=b["context"],
             group=kind,known=known,reference=ref,a1=b["a1"],candidate_count=len(paths),
             path_count=sum(map(len,paths.values())),ref_path_count=len(options),
             ref_ids=target,token_source=label,reference_paths=options if len(options)>1 else "",
             category=category,review_note=b["review_note"],P185_state=old["P185_state"],
             subset=old["subset"],shadow_hit=old["shadow_hit"],expected_ids=old["expected_ids"],
             p597_gain=b["genis_effect"]=="kazanım",route=states["p571"]["route"])
    for arm,saved in zip(ARMS,(old,b)):
        cur = states[arm]
        key,ids = cur["choice"] or "",cur["ids"]
        require((cur["state"],key,pack(ids))==tuple(saved[arm+"_"+k] for k in ("state","choice","ids")),
                a+" · "+arm+" kayıtlı seçim")
        morph = key==ref if judged else None
        token = ids==target if target else None
        member = ids in options if len(options)>1 else None
        if arm=="genis":
            require(all(indicator(v)==b["genis_"+k] for k,v in
                        (("morph",morph),("token",token),("in_set",member))),a+" · P597 puanı")
        if judged:
            require((cur["state"]=="correct")==bool(morph and (panel=="DEV" or token)),
                    a+" · kabul karşılaştırması")
        for field,value in dict(state=cur["state"],choice=key,ids=pack(ids),morph=morph,token=token,
                                in_set=member,rejected=cur["correct_rejected"]).items():
            r[arm+"_"+field] = value
    r["choice_changed"] = r["p571_choice"]!=r["genis_choice"]
    r["ids_changed"] = r["p571_ids"]!=r["genis_ids"]
    r["changed"] = r["choice_changed"] or r["ids_changed"] or r["p571_state"]!=r["genis_state"]
    return r


def measure(out,tag,data,counts,tick):
    require(read(out/"iz_makbuzu.json")==seal(out,tag,counts),"P600 kapalı izler")
    old = index(C/"kararlar.tsv.gz")
    saved = index(RUN/"kararlar.tsv.gz")
    require(old.keys()==saved.keys() and len(old)==SCOPE["positions"],"P571/P597 karar adresleri")
    refs = dict(DEV=dev_reference(),P225=web_reference()[0])
    result,unaligned = [],[]
    logs = stream(out/"izler.jsonl.gz")
    for n,((panel,doc,live),line) in enumerate(zip(originals(data),logs,strict=True),1):
        sid = doc["sentence"]
        require((panel,sid)==(line["panel"],line["sentence"]),sid+" · iz sırası")
        trace = line["trace"]
        spans = dict(p571=live["spans"],genis=rebuild(live["spans"],trace))
        require({k:signature(v) for k,v in spans.items()}==line["hashes"] and
                {k:choice_signature(v) for k,v in spans.items()}==line["choice_hashes"],
                sid+" · kayıtlı cümle kimlikleri")
        compact = {k:archived_web(v) for k,v in spans.items()} if panel=="P225" else {}
        lookup = {(d["start"],d["end"]):j for j,d in trace.items()}
        require(len(lookup)==len(trace),sid+" · tekil aralıklar")
        for w in refs[panel].pop(sid):
            loc = w["start"],w["end"]
            a = address(panel,sid,*loc)
            require(a in old and w["raw"]==doc["text"][slice(*loc)] and
                    old[a]["document"]==w["document"]==doc["document"],a+" · belge ve kaynak")
            states = {k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0]
                      for k,v in spans.items()}
            d = trace.get(lookup.pop(loc,None))
            result.append(compare(a,w,panel,sid,old.pop(a),saved.pop(a),states,d))
        for loc,j in lookup.items():
            orig,final = [spans[k][int(j)] for k in ARMS]
            unaligned.append(dict(address=address(panel,sid,*loc),raw=doc["text"][slice(*loc)],
                               p571_choice=orig["chosen"],genis_choice=final["chosen"],
                               p571_ids=orig["ids"],genis_ids=final["ids"],changed=orig!=final))
        if n%750==0 or n==SCOPE["sentences"]:
            tick(f"{panel} · kaynak denetimi · {n} cümle · {len(result)}/28450 konum")
    require(not old and not saved and not any(refs.values()) and len(result)==SCOPE["positions"] and
            len(unaligned)==SCOPE["unaligned"] and
            sum(r["route"]=="MORPH" for r in result)==SCOPE["aligned"],"P600 hizalama kapsamı")
    return result,unaligned


def metrics(items,arm,scope):
    states = Counter(r[arm+"_state"] for r in items)
    m = dict(scope=scope,arm=arm,total=len(items),known=sum(r["known"] for r in items),
             accepted=states["correct"]+states["wrong"]+states["unknown"],
             evaluated=states["correct"]+states["wrong"],rejected=sum(r[arm+"_rejected"] for r in items))
    for k in ("correct","wrong","bpe","unknown","split"):
        m[k] = states[k]
    for k in ("morph","token","in_set"):
        values = Counter(r[arm+"_"+k] for r in items)
        m[k+"_total"] = values[True]+values[False]
        m[k+"_ok"] = values[True]
    m["same_ids_gain"] = sum(r["group"]=="gains" and not r["ids_changed"] for r in items)
    m["token_only"] = sum(r[arm+"_token"] is True and r[arm+"_morph"] is False for r in items)
    m["morph_only"] = sum(r[arm+"_token"] is False and r[arm+"_morph"] is True for r in items)
    m["bpe_unlabeled"] = sum(r[arm+"_state"]=="bpe" and not r["known"] for r in items)
    return m
