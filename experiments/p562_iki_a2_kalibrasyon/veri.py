"""Donmuş TRAIN adresleri, yalnız A3 öğrenmesinin sıklıkları ve gerçek P21 yol kayıtları."""
import csv
import gzip
import hashlib
import io
import json
from collections import Counter,defaultdict

from context_p21 import source_view,signature,MORPH_KINDS
from experiments.p543_kontrollu_a3.dosya import read,require,atomic,stream,table,digest
from experiments.p543_kontrollu_a3.veri import examples,AUX,TRAIN
from experiments.p561_iki_a3_9_3.veri import Seen
from .hazirla import PLAN,INDEX,LEDGER,PARENT,DELTA,RUN,ROLES,COUNTS

PRESENT={"unique","multiple"}
GAPS={"empty","root_gap","pos_gap","path_gap"}

def tsv(f):
    with gzip.open(f,"rt",encoding="utf-8-sig",newline="") as fp:
        yield from csv.DictReader(fp,delimiter="\t")

def write_rows(path,rows,fields):
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=fields,delimiter="\t",lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    data=buf.getvalue().encode("utf-8-sig")
    atomic(path,gzip.compress(data,compresslevel=3,mtime=0) if path.suffix==".gz" else data)

def documents():
    docs={w["document"]:w for w in table(PLAN/"belge_rolleri.tsv")}
    fit={d:int(w["a2_known_prepool"]) for d,w in docs.items() if w["previous"]=="fit"}
    loads=[0]*5
    for d in sorted(fit,key=lambda d:(-fit[d],d)):
        i=min(range(5),key=lambda k:(loads[k],k))
        require(int(docs[d]["a2_fold"])==i+1,d+" belge katı")
        loads[i]+=fit[d]
    require(len(docs)==271 and len(fit)==17 and sum(loads)==6165 and min(loads)>0,"P560 roller")
    return docs

def frequencies(docs,tick):
    wanted={int(w["example"]):w["address"] for w in tsv(INDEX/"a3_dizin.tsv.gz") if w["draft_fit"]=="1"}
    seen=Seen()
    words=defaultdict(Counter)
    paths=Counter()
    by_doc=Counter()
    stamp=hashlib.sha256()
    size=0
    for n,start,addr,role,context,i,keys,v in examples(True):
        doc=v["document"]
        if n not in wanted or docs[doc]["role"]!="a3_fit":
            continue
        require(wanted[n]==addr and context[i]==v["raw"] and role=="ranker_fit",addr+" sıklık")
        gold=v["gold_key"]
        words[context[i]][gold]+=1
        paths[gold]+=1
        seen.add(context,keys,gold)
        stamp.update(f"{addr}\t{size}\t{len(keys)}\n".encode())
        size+=len(keys)
        by_doc[doc]+=1
        if sum(by_doc.values())%50000==0:
            tick(f"A3 öğrenme sıklıkları · {sum(by_doc.values())}/174247")
    cover=read(RUN/"kapsam.json")
    require(by_doc=={d:int(v["a3_examples"]) for d,v in docs.items() if v["role"]=="a3_fit"}
            and sum(paths.values())==174247 and size==787621
            and stamp.hexdigest()==cover["a3_fit"]["partition"],"P561 öğrenme sırası")
    # Yardımcı örnekler yalnız görülmüşlük denetimine girer.
    for v in read(AUX/"curriculum-train-metadata.json"):
        seen.add(v["words"],v["keys"],v["gold_key"])
    require(dict(forms=len(seen.forms),gold_roots=len(seen.gold),pool_roots=len(seen.pool))==cover["seen"],
            "P561 görülen kökler")
    return dict(words=dict(words),paths=dict(paths)),seen

def save_freq(path,freq):
    raw=json.dumps(freq,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
    encoded=gzip.compress(raw,compresslevel=3,mtime=0)
    if path.exists():
        require(path.read_bytes()==encoded,"Önceki sıklık tablosu")
    else:
        atomic(path,encoded)

def pool(docs):
    selected={}
    for w in tsv(INDEX/"a2_havuz.tsv.gz"):
        if w["stage"] not in (*ROLES,"unknown"):
            continue
        a=w["address"]
        require(a not in selected and w["protected"]=="0" and w["role"] in ROLES and
                w["stage"] in (w["role"],"unknown"),a+" havuz")
        selected[a]=w
    require(len(selected)==18225,"Ön havuz toplamı")
    reserved={w["address"].rsplit("/",1)[0] for w in table(INDEX/"korumalar.tsv")}
    jobs={s:defaultdict(list) for s in ROLES}
    tally=defaultdict(Counter)
    for q in stream(LEDGER):
        a=q["address"]
        item=selected.pop(a,None)
        if not item:
            continue
        sid,num=a.rsplit("/",1)
        doc=q["document"]
        role=item["role"]
        state=q["status"]
        unknown=item["stage"]=="unknown"
        require(q["role"]==docs[doc]["previous"]==role and state==item["status"] and
                q["group"]==1 and sid not in reserved and q["complete"] and
                unknown==(state not in PRESENT|GAPS) and (unknown or q["gold_key"]),a+" P435 kaynağı")
        tally[doc]["unknown" if unknown else "present" if state in PRESENT else "gap"]+=1
        jobs[role][sid].append(dict(address=a,document=doc,role=role,raw=q["raw"],unit=q["unit"],
             index=int(num),signature=q["signature"],status=state,candidates=q["candidates"],
             gold=q["gold_key"] if not unknown else None,fold=int(docs[doc]["a2_fold"] or 0)))
    require(not selected,"P435 eşleşmeyen adres")
    total={}
    for role in ROLES:
        group=[d for d,w in docs.items() if w["previous"]==role]
        c=Counter()
        for d in group:
            t=tally[d]
            require(t["unknown"]==int(docs[d]["a2_outside"]) and
                    t["present"]+t["gap"]==int(docs[d]["a2_known_prepool"]),d+" ön konum")
            c.update(t)
        require(len(group)==17 and tuple(c[k] for k in ("present","gap","unknown"))==COUNTS[role],role)
        total[role]=dict(c,documents=len(group),sentences=len(jobs[role]))
    return jobs,total

def sentences(jobs):
    tasks={sid:(role,items) for role,by in jobs.items() for sid,items in by.items()}
    require(len(tasks)==sum(map(len,jobs.values())),"Cümle rolü çakışıyor")
    buckets={s:[] for s in ROLES}
    surfaces=set()
    for src in stream(TRAIN):
        pair=tasks.pop(src["id"],None)
        if not pair:
            continue
        role,items=pair
        ctx,bounds,mapping=source_view([dict(raw=w["raw"]) for w in src["tokens"]])
        sig=signature(ctx)
        for item in items:
            i=item["index"]
            lo,hi,j=bounds[i]
            require(src["document"]==item["document"] and sig==item["signature"] and
                    j==item["unit"] and mapping.get(j)==i and ctx.text[lo:hi]==item["raw"],item["address"]+" hizalama")
        buckets[role].append((ctx,items))
        surfaces.update(ctx.text[u.start:u.end] for u in ctx.units if u.kind in MORPH_KINDS)
    require(not tasks,"TRAIN cümleleri")
    return buckets,surfaces

class Cache:
    def __init__(self,surfaces,tick):
        self.data={}
        for f,size in ((PARENT,66417),(DELTA,6061)):
            found=set()
            for w in stream(f):
                s=w["raw"]
                require(s not in found,"Yinelenen yazım")
                found.add(s)
                if s in surfaces and (f==PARENT or s in self.data):
                    self.data[s]=dict(paths=w["paths"],search_complete=w["search_complete"])
            require(len(found)==size,f.name)
            tick(f"P21 aday kaydı · {size} · gerekli yazım {len(self.data)}/{len(surfaces)}")
        if surfaces-self.data.keys():
            from typed_candidates_p21 import Analyzer
            from .hazirla import LOCK
            engine=Analyzer()
            require(engine.manifest()==read(LOCK)["native_manifest"],"P21 aday motoru")
            for raw in sorted(surfaces-self.data.keys()):
                self.data[raw]=engine.candidates(raw)
        require(self.data.keys()==surfaces,"P21 yazım kapsamı")

    def candidates(self,raw):
        return self.data[raw]
