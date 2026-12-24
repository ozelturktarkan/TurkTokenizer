"""P575 ek bağlamını doğrula ve iki gölge kolu kaynak puanlamasından önce kapat."""
import gzip
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p575_iyelik_ve_ek_kararlar.izler import (Physical,signature,closed,predictions,
                                                         views as old_views,project)
from .hazirla import C,RUN,read,save,atomic,stream,require,digest
from .kural import Word,ARMS,decide

STOP={".",",","!","?","…",":",";","(",")","—"}

def word(text,u,s):
    good=s["boundary"] and s["complete"] and s["chosen_ids"] and s["chosen"] in s["keys"]
    return Word(text[u.start:u.end],s["chosen"] if good else None,tuple(s["keys"]) if good else ())

def context(units,words,i,step):
    window=[]
    g=units[i].group
    for j in range(i+step,len(units) if step>0 else -1,step):
        v=words[j]
        if units[j].kind=="LAYOUT":
            if not all(c in " \t\u00a0" for c in v.raw):
                break
            continue
        if g is None or g!=units[j].group:
            break
        window.append(j)
        if len(window)==7 or v.raw in STOP:
            break
    return window

def parallel(units,words,L,R):
    # Yalnız iki çekimli yüklemi karşılaştırırken tek virgülün ötesine bak.
    if len(L)!=2 or words[L[1]].raw!="," or not R:
        return False
    earlier=context(units,words,L[1],-1)
    if len(earlier)<2:
        return False
    first,obj,last=words[earlier[0]],words[earlier[1]],words[R[0]]
    return bool(first.finite and last.finite and first.key==last.key and not first.has("VOICE_PASS")
                and obj.possible("NOUN","CASE_ACC") and words[L[0]].end in {"ADJ","NOUN","PROPN","PRON"})

def require_both(trace,links):
    # Üçlü tekrarlarda da komşu çiftlerin işlenme sırası sonucu değiştirmesin.
    neighbors={}
    for a,b in links:
        neighbors.setdefault(a,set()).add(b)
        neighbors.setdefault(b,set()).add(a)
    while neighbors:
        group=set()
        pending={next(iter(neighbors))}
        while pending:
            j=pending.pop()
            group.add(j)
            pending.update(neighbors.pop(j)-group)
        shared=[k for k in ARMS if all(k in trace.get(j,{}).get("arms",()) for j in group)]
        for j in group:
            if j in trace and set(trace[j]["arms"])!=set(shared):
                trace[j]["arms"]=shared
                trace[j]["why"]="ikilemenin iki parçası birlikte doğrulanmadı"

def proposal_trace(text,base,prior,physical):
    units=prepare_text(text).units
    words=[word(text,u,s) for u,s in zip(units,base,strict=True)]
    pending={}
    links=set()
    for j,v in prior.items():
        i=int(j)
        t=words[i]
        s=base[i]
        require((s["start"],s["end"],s["kind"])==(units[i].start,units[i].end,units[i].kind)
                and s["route"]=="MORPH" and s["ids"]==s["chosen_ids"] and t.key,j+" P575 yolu")
        if s["chosen"]==v["alt"]:
            require(s["ids"]==v["ids"],j+" korunmuş alternatif")
            continue
        require(s["chosen"]==v["key"] and v["ids"] and physical.candidate(t.raw,s,v["alt"])==v["ids"]
                and physical.codec.decode(v["ids"])==t.raw,j+" P21 fiziksel aday")
        L,R=(context(units,words,i,k) for k in (-1,1))
        left=[words[k] for k in L]
        right=[words[k] for k in R]
        repeated=parallel(units,words,L,R)
        same=s["ids"]==v["ids"]
        use,why=decide(t,v["alt"],left,right,same_ids=same,parallel=repeated)
        require(not same or not use,"Aynı fiziksel kimlikler ayrı tutulmalı")
        if t.pos=="ADJ":
            for indexes in (L,R):
                if indexes and t.form==words[indexes[0]].form:
                    links.add(tuple(sorted((j,str(indexes[0])))))
        pending[j]=dict(key=t.key,alt=v["alt"],ids=v["ids"],start=s["start"],end=s["end"],
                        arms=list(use),why=why,same_ids=same,parallel=repeated,
                        left=[w.raw for w in left],right=[w.raw for w in right])
    require_both(pending,links)
    return pending

def views(base,trace):
    result={"baglam":base}
    for arm in ARMS:
        result[arm]=project(base,trace,arm)
    return result

def seal(out,tag):
    return dict(phase="P576",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                hash=digest(out/"izler.jsonl.gz"),sentences=2497,slots=28065,remaining=411)

def batches(data):
    saved=stream(RUN/"izler.jsonl.gz")
    for panel in ("DEV","P225"):
        for doc,live in zip(data[panel],predictions(C,panel,data[panel]),strict=True):
            old=next(saved)
            sid=doc["sentence"]
            require((panel,sid)==(old["panel"],old["sentence"]),sid+" P575 sıra")
            base=old_views(live["spans"],old)["baglam"]
            require(signature(base)==old["hashes"]["baglam"],sid+" P575 çıkış kimlikleri")
            yield panel,doc,base,old["prior"],len(live["stages"])
    require(next(saved,None) is None,"Fazla P575 cümlesi")

def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp=out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P576 karar makbuzu")
        tick("Kayıtlı kararlar doğrulandı. Ölçümden devam")
        return
    physical=Physical()
    lines=[]
    slots=total=remaining=equal=0
    for panel,doc,base,prior,n in batches(data):
        text=doc["text"]
        slots+=n
        total+=len(prior)
        trace=proposal_trace(text,base,prior,physical)
        remaining+=len(trace)
        equal+=sum(v["same_ids"] for v in trace.values())
        hashes={}
        for arm,items in views(base,trace).items():
            require(physical.codec.decode([n for s in items for n in s["ids"]])==text,
                    doc["sentence"]+" "+arm+" geri çözüm")
            hashes[arm]=signature(items)
        lines.append(pack(dict(panel=panel,sentence=doc["sentence"],trace=trace,hashes=hashes))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {slots} konum · {remaining} rakip")
    require((len(lines),slots,total,remaining,equal)==(2497,28065,433,411,89),"P576 aday kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(stamp,seal(out,tag))
