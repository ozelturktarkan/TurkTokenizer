"""P507 kuralı sabit. Kaynak seçimi ve tanısal karşılaştırmalar."""
import json
from collections import defaultdict
from experiments.p506_kok_turetme_siniri.bag import boundaries
from experiments.p507_lik_yumusamasi.bag import catalog, inspect_path, key, fold

ENDINGS=("lık","lik","luk","lük")
PRESENT={"unique","multiple"}
VALID=PRESENT|{"empty","root_gap","pos_gap","path_gap"}


def stem(encoded):
    return fold(json.loads(encoded)[0])


def lexicons(entries,queries,lexemes):
    """Sorgulanmış sözcükte tür veya özel ad engelini diğer kaynakla aşma."""
    typed={(r["root"],r["pos"]):r for r in entries}
    extra=defaultdict(set)
    for lemma,kind,identity in lexemes:
        w=fold(lemma)
        if kind=="NOUN" and w.endswith(ENDINGS) and w not in queries:
            extra[w,kind].add(str(identity))
    more={k:dict(ids=sorted(ids),flags=["?"]) for k,ids in extra.items()}
    return typed,more


def old_index(entries):
    return {k:[(i,flag) for i in v["ids"] for flag in v["flags"]] for k,v in entries.items()}


def trace_form(row,pairs,queries,lexicon,prior):
    raw=row["raw"]
    paths=row["paths"]
    keys=sorted({p["key"] for p in paths})
    traces=[]
    for p in paths:
        if "N_NESS_PLACE" not in p["key"] and "A_NESS" not in p["key"]:
            continue
        for t in inspect_path(raw,p,pairs,lexicon):
            w=t["lemma"]
            t["source"]=("TDK" if w in queries else "P21") if t["view"] else ""
            t["queried"]=bool(w and w in queries)
            traces.append(t)
    # Aynı sözlük kapsamındaki P506 kesmeleri ile karşılaştır.
    old=set()
    if any(t["view"] for t in traces):
        for p in paths:
            for link in boundaries(raw,p,prior):
                if link["tier"]!="özel":
                    old.add((p["key"],link["view"]))
    return dict(raw=raw,keys=keys,complete=row["search_complete"],traces=traces,prior=sorted(old))


def hypothetical(t):
    """Kanıtsız kesmenin biçimsel karşılığı. Öneri veya ek görünüm olmaz."""
    _,_,events,end=json.loads(t["original"])
    return key([t["lemma"],t["output"],events[t["cut"]:],end])


def context(tokens,i):
    return (tuple(tokens[max(i-3,0):i]),tokens[i],tuple(tokens[i+1:i+4]))


def block(address,group,sig,words,i,ban):
    if address in ban["address"]:
        return "P507"
    if sig in ban["signature"] or words in ban["sentence"]:
        return "ortak_cümle"
    if context(words,i) in ban["window"]:
        return "ortak_pencere"
    if group==-1:
        return "çapraz"
    return ""


def unseen(record):
    return bool(record and not record["overlap"] and
                all(not record[k]["lemma"] for k in ("reference","positive","pool")))


def comparison(edges,keys,prior,gold,choice):
    """Bir okuma başka bir özgün yoldan zaten açıklanıyorsa yeni rakip sayma."""
    views={v for _,v in edges}
    added=views-keys-{v for _,v in prior}
    rivals=added-{gold}
    chosen={v for k,v in edges if k==choice}
    return dict(supported=bool(edges),aligned=gold in views,
                chosen_hit=gold in chosen,other_only=gold in views and gold not in chosen and bool(choice),
                native_hit=gold in views and gold in keys,added_hit=gold in added,
                prior_hit=gold in views and gold not in keys and gold not in added,
                existing_only=bool(views) and not added,expanded=bool(added),
                rival=bool(rivals),rival_count=len(rivals),mixed=gold in views and bool(rivals),
                from_choice=bool(chosen & rivals),other_view=bool(views-{gold}),
                rewrite_risk=bool(chosen and gold not in chosen),
                from_gold=any(k==gold and v in rivals for k,v in edges))


def effects(info,gold,choice,review):
    keys=set(info["keys"])
    prior={tuple(e) for e in info["prior"]}
    traces=info["traces"]
    origins=defaultdict(set)
    for t in traces:
        if t["view"]:
            origins[t["source"]].add((t["original"],t["view"]))
    edges=origins["TDK"]|origins["P21"]
    both_new={(k,v) for k,v in edges if stem(k) not in review and stem(v) not in review}
    total=comparison(edges,keys,prior,gold,choice)
    for name,subset in (("tdk",origins["TDK"]),("p21",origins["P21"]),("new_pair",both_new)):
        check=comparison(subset,keys,prior,gold,choice)
        for attr in ("supported","aligned","added_hit","rival"):
            total[name+"_"+attr]=check[attr]
    soft=[t for t in traces if t["lemma"]]
    missing=[t for t in soft if not t["view"] and not t["ids"]]
    total.update(physical=bool(traces),soft=bool(soft),uncovered=bool(soft) and not edges,
                 missing=bool(missing),unqueried=any(not t["queried"] for t in missing),
                 blocked=any(t["ids"] and not t["view"] for t in soft),
                 missing_shape=any(hypothetical(t)==gold for t in missing),
                 retained=gold in keys,has_choice=bool(choice),correct=choice==gold,
                 gold_base=any(t["original"]==gold for t in soft))
    return total

def opportunity(raw,gold):
    """İlk aday listesinden bağımsız, yazıma dayalı bir tarama paydası."""
    root,kind,_,_=json.loads(gold)
    root=fold(root)
    word=fold(raw)
    return (kind=="NOUN" and root.endswith(ENDINGS) and word.startswith(root[:-1]+"ğ")
            and len(word)>len(root) and word[len(root)] in "aeıioöuü")
