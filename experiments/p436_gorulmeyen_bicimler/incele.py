"""P436 · P435 konum dökümünü P21 kayıtlı bölüm planına göre denetle."""
import csv
import gzip
import json
from collections import Counter
from itertools import groupby

from .hazirla import HERE, RUN, AUTH, NAT, REF, DOCS, LEDGER, lines, read, require
from .kanit import (Index, lower, sha, surface, overlaps, context_words, record, stats, VALID)
from typed_candidates_p21 import Analyzer, normal
from context_p21 import source_view, signature, prepare_text


def write(path,obj):
    path.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())


def key(row):
    return row["address"].rsplit("/",1)[0]


def add_example(v,words,idx,positive,pool,features):
    require(v["raw"]==words[idx] and v["gold_key"] in v["keys"],"Gözetimli örnek")
    positive.add(v["gold_key"],v["raw"])
    for k in v["keys"]:
        pool.add(k,v["raw"])
    features.update(map(lower,context_words(words,idx)))


def scan(out,tick):
    inv = read(HERE/"preparation.json")["inventory"]
    plan = read(DOCS)
    require(not plan["sealed_read"] and not plan["excluded_external_context_signatures"],"Belge planı")
    blocked = set(plan["excluded_cross_inner_context_signatures"])
    old = set(plan["previous_cross_inner_source_signatures"])
    reference,positive,pool = Index(),Index(),Index()
    exact,folded,observed,authored,feature_forms = (set() for _ in range(5))
    offset = Counter()
    source = Counter()
    holdout,docs = [],[]
    meta = groupby(lines(NAT),key=lambda v:v["id"])
    head = next(meta,None)
    for n,(sid,section) in enumerate(groupby(lines(LEDGER),key),1):
        batch = list(section)
        first = batch[0]
        group,role,doc = first["group"],first["role"],first["document"]
        raw = [r["raw"] for r in batch]
        ctx,bounds,_ = source_view(batch)
        sig = signature(ctx)
        old_sig = sha(raw)
        expected = -1 if (sig in blocked or old_sig in old) else int(plan["documents"][doc]!=0)
        require(group==expected and role==plan["roles"].get(doc,"ranker_fit") and
                all(r["address"]==f"{sid}/{i}" and r["signature"]==sig and r["group"]==group and
                r["role"]==role and r["document"]==doc for i,r in enumerate(batch)),sid)
        parts = [ctx.text[u.start:u.end] for u in ctx.units if u.kind!="LAYOUT"]
        folded_sig = sha(list(map(lower,parts)))
        docs.append(dict(id=sid,document=doc,role=role,group=group,signature=sig,old=old_sig,folded=folded_sig,
                         words=sum(r["word"] for r in batch)))
        offset["tokens"]+=len(batch)
        offset["sentences"]+=1
        m = []
        if head is not None and head[0]==sid:
            m = list(head[1])
            head = next(meta,None)
        require({v["token"] for v in m}=={i for i,r in enumerate(batch) if r["metadata"]},sid)
        if group==-1:
            offset["excluded"]+=docs[-1]["words"]
            continue
        if group==1:
            holdout.extend((r,folded_sig) for r in batch if r["word"])
            continue
        require(role=="ranker_fit","Öğrenme rolü")
        exact.update(raw)
        folded.update(map(lower,raw))
        observed.update(map(lower,parts))
        for r in batch:
            if r["eligible"] and r["gold_key"]:
                word = r.get("core",r["raw"])
                source[r["gold_key"]]+=1
                reference.add(r["gold_key"],word)
        for v in m:
            u = ctx.units[v["unit"]]
            require(v["inner_group"]==0 and v["context_signature"]==sig and
                    batch[v["token"]]["gold_key"]==v["gold_key"],"İç kayıt")
            add_example(v,ctx.words(u),u.index,positive,pool,feature_forms)
            offset["supervised"]+=1
        if n%6000==0:
            tick(f"{n} TRAIN cümlesi")
    require(head is None and len({x["id"] for x in docs})==len(docs),"Örnek sırası")
    require(source==read(REF)["paths"],"P21 iç referans")
    offset["source_targets"]=sum(source.values())
    offset["proposals"]=len(holdout)
    natural = dict(positive=positive.sizes(),pool=pool.sizes(),features=len(feature_forms))
    authored_docs = []
    for v in read(AUTH):
        add_example(v,v["words"],v["token"],positive,pool,feature_forms)
        authored.update(map(lower,v["words"]))
        ctx = prepare_text(v["text"])
        shown = [ctx.text[u.start:u.end] for u in ctx.units if u.kind!="LAYOUT"]
        authored.update(map(lower,shown))
        authored_docs.append(sha(list(map(lower,shown))))
        offset["authored"]+=1
    require(offset==inv and feature_forms<=(folded|observed|authored),"Kayıt sayıları")
    roles,shared,marked = overlaps(docs)
    require(all(not hits[k] for hits in shared.values() for k in ("document","signature","old")),
            "Belge veya bağlam çakışması")
    authored_hits = set(authored_docs)&{r["folded"] for r in docs if r["group"]==1}
    marked.update(authored_hits)
    write(out/"bolumler.json",dict(roles=roles,shared=shared,authored_hits=sorted(authored_hits),
        excluded=dict(n=sum(r["group"]==-1 for r in docs),
        old=sorted({r["old"] for r in docs if r["old"] in old}),
        current=sorted({r["signature"] for r in docs if r["signature"] in blocked})),sentences=docs))
    tick("P21 sabit sözlük girdileri ve bağlı gövdeler okunuyor")
    analyzer = Analyzer()
    lexemes = analyzer.replay_lexemes
    typed = {(lower(e.lemma),normal(e.pos)) for e in lexemes.values()}
    lemmas = {k[0] for k in typed}
    inventory = dict(entries=len(lexemes),typed=len(typed),lemmas=len(lemmas),reference=reference.sizes(),
                     natural=natural,positive=positive.sizes(),pool=pool.sizes(),features=len(feature_forms),
                     exact=len(exact),folded=len(folded),observed=len(observed),authored=len(authored))
    del analyzer,lexemes
    write(out/"karsilastirma.json",dict(totals=offset,inventory=inventory))
    tick("Kayıtlı iç öneriler ve görülmemiş yüzeyler")
    with gzip.open(out/"bicimler.jsonl.gz","wt",compresslevel=4,encoding="utf8",newline="\n") as dest, \
         (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t = csv.writer(f,delimiter="\t")
        t.writerow(["adres","belge","rol","yüzey","yüzey_grubu","özellikte_var","hedefte_var","aday_kökü_var",
                    "referans_kökü","tür","kök_ve_yol","desen_var","sözlük","durum","öneri","katı_örtüşme"])
        for r,hash_value in holdout:
            raw = r["raw"]
            extra = dict(fold=lower(raw),surface=surface(raw,exact,folded,observed,authored),
                         feature=lower(raw) in feature_forms,overlap=hash_value in marked)
            obj = record(r,extra,reference,positive,pool,(lemmas,typed))
            dest.write(json.dumps(obj,ensure_ascii=False,separators=(",",":"))+"\n")
            t.writerow([clean(v) for v in [obj["address"],obj["document"],obj["role"],raw,obj["surface"],
                obj["feature"],obj.get("positive",{}).get("form"),obj.get("pool",{}).get("lemma"),
                obj.get("root"),obj.get("pos"),obj.get("novelty"),obj.get("reference",{}).get("shape"),
                obj.get("lexicon"),obj["status"],obj["selector"],obj["overlap"]]])


def clean(x):
    if x is None:
        return ""
    s = str(x).replace("\r"," ").replace("\n"," ").replace("\t"," ")
    return "'"+s if s.lstrip().startswith(("=","+","-","@")) else s


def controls(rows):
    table = {r["address"]:r for r in rows}
    old = read(RUN/"kontroller.json")
    main = list(lines(RUN/"baglar.jsonl"))
    groups = dict(main=[p for r in main for p in r["addresses"]],
        alerts=[p for r in main if r["alert"] for p in r["addresses"]],
        overlap=[p for r in main if r["overlap"] for p in r["addresses"]],
        regression=[p for r in old["regression"] for p in r["addresses"]])
    groups.update({k:[r["address"] for r in v] for k,v in old["reserved"].items()})
    result = {}
    for k,addresses in groups.items():
        matched = [table[a] for a in sorted(set(addresses)&table.keys())]
        result[k] = dict(addresses=len(set(addresses)),inner=len(matched),
                         inner_addresses=[r["address"] for r in matched],
                         surfaces=Counter(r["surface"] for r in matched),choice=Counter(r["selector"] for r in matched))
    return result


def summarize(out,checks):
    data = read(out/"karsilastirma.json")
    split = read(out/"bolumler.json")
    rows = list(lines(out/"bicimler.jsonl.gz"))
    ctrl = controls(rows)
    write(out/"kontroller.json",ctrl)
    valid = [r for r in rows if r["comparable"]]
    new = [r for r in rows if r["surface"]=="new"]
    fresh = [r for r in new if r["comparable"]]
    require(not any(r["feature"] or r["positive"]["form"] for r in fresh),"Yüzey sızıntısı")
    buckets = dict(all=rows,new=new,seen=[r for r in rows if r["surface"]!="new"],
                   no_overlap=[r for r in new if not r["overlap"]],
                   non_proper=[r for r in fresh if r["pos"]!="PROPN"],
                   no_feature=[r for r in rows if not r["feature"]],
                   no_positive=[r for r in valid if not r["positive"]["form"]],
                   new_positive_root=[r for r in fresh if not r["positive"]["lemma"]],
                   new_pool_root=[r for r in fresh if not r["pool"]["lemma"]],
                   new_pool_path=[r for r in fresh if not r["pool"]["path"]])
    for k in ("new_root","new_pos","known_path","known_pattern","new_pattern"):
        buckets[k]=[r for r in fresh if r["novelty"]==k]
    for k in ("missing","other_pos","typed"):
        buckets["registry_"+k]=[r for r in fresh if r["lexicon"]==k]
        buckets["root_"+k]=[r for r in buckets["new_root"] if r["lexicon"]==k]
    for k in ("fit","threshold","assessment"):
        buckets["role_"+k]=[r for r in new if r["role"]==k]
    buckets["typed_new_root_pattern"]=[r for r in buckets["root_typed"] if r["reference"]["shape"]]
    buckets["typed_new_root_new_pattern"]=[r for r in buckets["root_typed"] if not r["reference"]["shape"]]
    buckets["new_root_with_suffix"]=[r for r in buckets["new_root"] if r["inflected"]]
    buckets["new_root_non_proper"]=[r for r in buckets["new_root"] if r["pos"]!="PROPN"]
    buckets["new_pool_root_typed"]=[r for r in buckets["new_pool_root"] if r["lexicon"]=="typed"]
    return dict(phase="P436",training_applied=False,calibration_applied=False,applied=False,
        independent_evaluation=False,agent_draft=True,checks=checks,groups={k:stats(v) for k,v in buckets.items()},
        surface=Counter(r["surface"] for r in rows),roles=split["roles"],exclusions=split["excluded"],
        overlap_counts={k:{f:len(items) for f,items in v.items()} for k,v in split["shared"].items()},
        authored_hits=len(split["authored_hits"]),control_counts={k:v["inner"] for k,v in ctrl.items()},**data)
