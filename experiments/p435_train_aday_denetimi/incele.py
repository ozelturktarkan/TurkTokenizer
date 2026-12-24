"""Yalnız imzalı TRAIN dosyaları. Model, puanlayıcı veya yeni aday üretimi yok."""
from collections import Counter, defaultdict
import csv
import gzip
import json

from boundary_p21 import boundaries
from context_p21 import source_view, signature, MORPH_KINDS
from morphology_p21 import source_path
from experiments.p424_train_kapsam.tarama import load_cache

from .hazirla import HERE, ARCH, P20, RUN, META, INNER, GAPS, TRAIN, REF, read, lines, require
from .kanit import Stream, split_of, classify, evaluate_inner, pair, summary, PRESENT, ABSENT


def dump(row):
    return json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n"


def clean(x):
    s = str(x).replace("\t"," ").replace("\r"," ").replace("\n"," ")
    return "'"+s if s.lstrip().startswith(("=","+","-","@")) else s


def selected():
    p434 = list(lines(RUN/"baglar.jsonl"))
    p429 = read(RUN/"kontroller.json")["regression"]
    reserved = read(HERE/"adresler.json")["reserved"]
    requested = {v for r in p434+p429 for v in r["addresses"]} | set(sum(reserved.values(),[]))
    return p434,p429,reserved,requested


def check_freq(freq,scope):
    origin = read(ARCH/(scope+"-frequencies.json"))
    paths = Counter()
    for c in freq.values():
        paths.update(c)
    require(freq==origin["words"] and paths==origin["paths"],"P21 referans sıklığı "+scope)
    return sum(paths.values())


def scan(out,tick):
    p434,p429,reserved,wanted = selected()
    found = {}
    cache,sizes = load_cache(read(REF)["inventory"],tick)
    plan = read(ARCH/"document-plan.json")
    splits = {(v["id"],v["token"]):v for v in read(P20)["cases"]}
    gaps = {(v["id"],v["token"]):(v["gold_key"],v["reason"]) for v in lines(GAPS)}
    repair = read(ARCH/"train-gap-recovery.json")
    recovered = {(r["id"],r["token"]) for r in repair["recovered"]}
    require(len(gaps)==repair["original_gaps"] and recovered<=gaps.keys(),"Tarihsel açıklar")
    meta,inner = Stream(META),Stream(INNER)
    stats = defaultdict(Counter)
    freq = {k:defaultdict(Counter) for k in ("full","inner")}
    seen,contents,docs = set(),set(),set()
    with gzip.open(out/"konumlar.jsonl.gz","wt",encoding="utf8",compresslevel=3,newline="\n") as dest:
        for n,s in enumerate(lines(TRAIN),1):
            sid,doc = s["id"],s["document"]
            require(sid not in seen,sid)
            seen.add(sid)
            docs.add(doc)
            ctx,bounds,by = source_view(s["tokens"])
            sig = signature(ctx)
            contents.add(sig)
            bound = boundaries(ctx)
            role,group,excluded = split_of(s,sig,plan)
            ordinal = {j:k for k,j in enumerate(j for j,u in enumerate(ctx.units) if u.kind!="LAYOUT")}
            mm,ii = meta.sentence(sid),inner.sentence(sid)
            stats["sentences"][role]+=1
            for i,t in enumerate(s["tokens"]):
                raw = t["raw"]
                addr = f"{sid}/{i}"
                word = any(c.isalnum() for c in raw)
                lo,hi,j = bounds[i]
                source = source_path(t["gold"]) if t["gold"] else None
                gold = source["key"] if source else None
                entry = mm.pop(i,None)
                recorded = ii.pop(i,None)
                require(bool(recorded)==(word and group==1 and not excluded),("İç kayıt",addr))
                origin = None
                core = raw
                if j in by:
                    require(by[j]==i,addr)
                    align = "exact"
                    origin = "EXACT_WORD"
                elif j is not None:
                    align = "non_morph"
                else:
                    align = "split"
                    if word:
                        q = splits.pop((sid,i))
                        require(q["raw"]==raw and q["source_gold_unchanged"],addr)
                        stats["split_review"][q["action"]]+=1
                        if q["action"]=="SINGLE_CORE_PHYSICALLY_ALIGNED":
                            units = [k for k,u in enumerate(ctx.units) if u.start<hi and u.end>lo]
                            lexical = [k for k in units if ctx.units[k].kind in MORPH_KINDS]
                            require(len(lexical)==1 and all(k in lexical or ctx.units[k].kind=="PUNCTUATION"
                                    for k in units) and gold,addr)
                            j = lexical[0]
                            u = ctx.units[j]
                            require(lo<=u.start<u.end<=hi and bound[j]["allowed"],addr)
                            core = ctx.text[u.start:u.end]
                            origin = "PROJECTED_WORD"
                allowed = bool(origin and bound[j]["allowed"] and not excluded)
                hit = cache.get(core) if origin else None
                keys = hit["candidate_keys"] if hit else None
                complete = hit["search_complete"] if hit else None
                if allowed and gold:
                    freq["full"][core][gold]+=1
                    if group==0:
                        freq["inner"][core][gold]+=1
                if entry:
                    require(allowed and gold and entry["raw"]==core and entry["gold_key"]==gold and
                            entry["unit"]==j and entry["document"]==doc and entry["context_signature"]==sig and
                            entry["label_origin"]==origin and entry["inner_group"]==group and
                            gold in entry["keys"] and len(entry["keys"])>=2,("P21 örneği",addr))
                    if keys is not None:
                        require(sorted(entry["keys"])==list(keys),("Anahtarlar",addr))
                    stats["metadata"][origin]+=1
                    stats["meta_rows"]["candidate_rows"]+=len(entry["keys"])
                if not word:
                    status = "non_word"
                elif align!="exact":
                    status = align
                elif not allowed:
                    status = "boundary"
                else:
                    status = classify(gold,keys,complete)
                r = dict(address=addr,document=doc,signature=sig,slot=ordinal.get(j),unit=j,raw=raw,
                    group=group,role=role,word=word,alignment=align,origin=origin,eligible=allowed,
                    gold_key=gold,status=status,complete=complete,candidates=len(keys) if keys is not None else None,
                    metadata=bool(entry),selector=None,proposal_key=None)
                if origin=="PROJECTED_WORD":
                    r["core"]=core
                    stats["projected"][classify(gold,keys,complete)]+=1
                if (sid,i) in gaps:
                    old,reason = gaps.pop((sid,i))
                    require(gold==old and align=="exact" and allowed,addr)
                    r["prior_gap"]=reason
                    r["prior_recovered"]=(sid,i) in recovered
                    if r["prior_recovered"]:
                        require(keys is not None and gold in keys,("P21 geri kazanımı",addr))
                    stats["history"]["recovered" if r["prior_recovered"] else "remaining"]+=1
                    stats["history_current"][status]+=1
                if recorded:
                    r["selector"],r["proposal_key"]=evaluate_inner(recorded,r,keys,bounds[i])
                    stats["proposals"][r["selector"]]+=1
                    stats["inner_status"][status]+=1
                stats["all"][status]+=1
                if word:
                    stats["alignment"][align]+=1
                    stats["words"][status]+=1
                    stats["group_"+str(group)][status]+=1
                    if allowed and gold:
                        stats["target_origin"][origin]+=1
                        stats["quality"][t.get("quality_status","unknown")]+=1
                if entry:
                    stats["meta_status"][status]+=1
                elif status=="multiple":
                    stats["extra"]["multiple_outside_metadata"]+=1
                if addr in wanted:
                    found[addr] = dict(r,keys=list(keys or ()))
                dest.write(dump(r))
            require(not mm and not ii,("Artan kayıt",sid))
            if n%5000==0:
                tick(f"TRAIN · {n} cümle")
    require(meta.head is None and inner.head is None and not splits and not gaps and set(found)==wanted,"Eksik kayıt")
    inv = read(HERE/"preparation.json")["inventory"]
    counts = dict(sentences=len(seen),tokens=sum(stats["all"].values()),cases=sum(stats["split_review"].values()),
                  metadata=meta.n,proposals=inner.n)
    require(counts==inv and stats["meta_rows"]["candidate_rows"]==
        read(ARCH/"matrix-verification.json")["counts"]["candidate_rows"],"P21 dökümü")
    counts.update(words=sum(stats["words"].values()),contents=len(contents),documents=len(docs))
    tick("P21 yayımlanmış tam ve iç sıklık tabloları doğrulanıyor")
    totals = {k:check_freq(f,k) for k,f in freq.items()}
    links = [pair(r,found) for r in p434]
    ctr = [pair(r,found) for r in p429]
    prior = {k:[found[v] for v in ids] for k,ids in reserved.items()}
    with (out/"baglar.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for r in links:
            f.write(dump(r))
    (out/"kontroller.json").write_bytes(dump(dict(regression=ctr,reserved=prior)).encode())
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t = csv.writer(f,delimiter="\t")
        t.writerow(["küme","sol","baş","bağlam","uyarı","grup","sol_durum","sağ_durum","çift",
                    "sağ_iyelik","sağ_adıl","sağ_niteleyici","sol_referans","sağ_referans","sol_öneri","sağ_öneri"])
        for r in links+ctr:
            a,b = r["left"],r["right"]
            t.writerow([clean(v) for v in [r["cohort"],*r["addresses"],r["context"],r["alert"],r["group"],
                a["status"],b["status"],r["compatibility"],r["reference_possessive"],r["reference_pronoun"],
                r["reference_modifier"],a["gold_key"],b["gold_key"],a["selector"],b["selector"]]])
    (out/"karsilastirma.json").write_bytes(dump(dict(counts=counts,stats=stats,cache=sizes,frequencies=totals)).encode())


def summarize(out,checks):
    rows = list(lines(out/"baglar.jsonl"))
    ctrl = read(out/"kontroller.json")
    data = read(out/"karsilastirma.json")
    alerts = [r for r in rows if r["alert"]]
    groups = dict(main=rows,alerts=alerts,overlap=[r for r in rows if r["overlap"]],
                  regression=ctrl["regression"])
    for name in sorted({r["group"] for r in alerts}):
        groups[name]=[r for r in alerts if r["group"]==name]
    require([len(v) for v in list(groups.values())[:4]]==[3532,34,86,29],"Kümeler")
    words = Counter(data["stats"]["words"])
    return dict(phase="P435",totals=data["counts"],agent_draft=True,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,checks=checks,
        present=sum(words[k] for k in PRESENT),absent=sum(words[k] for k in ABSENT),
        cohorts={k:summary(v) for k,v in groups.items()},
        reserved={k:Counter(x["status"] for x in v) for k,v in ctrl["reserved"].items()},**data)
