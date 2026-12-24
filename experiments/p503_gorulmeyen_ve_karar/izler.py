"""Eski iç önerileri, sözcük geçmişini ve son dört koşulu adresle birleştir."""
from collections import Counter,defaultdict
import gzip
import json
from .bag import MODES,parts,tags,chain,group,narrow,family,overlap,effect
from .hazirla import read,require,lines,HERE,ARCH,RUN,REF,P501_TRACE
from .dosya import save


def scan(out,lock,tick):
    from .hazirla import A1
    goal=read(HERE/"hedefler.json")
    expected=goal["expected"]
    require(lock["a1_contract_id"]==A1 and list(MODES)==goal["modes"],"Sözleşme")
    split=read(ARCH/"bolumler.json")
    sentences=split["sentences"]
    shared=overlap(sentences)
    require(shared==split["shared"] and len(shared)==6 and not split["authored_hits"]
            and all(not y for x in shared.values() for y in x.values()),"İç roller arası örtüşme")
    excluded=[s for s in sentences if s["group"]==-1]
    require(len(excluded)==split["excluded"]["n"]==11 and sum(s["words"] for s in excluded)==21,"Dışlanan cümleler")
    refs=read(REF)["paths"]
    shapes={parts(k) for k in refs}
    chains={tags(s) for s in shapes}
    require(len(refs)==53458 and len(shapes)==3343 and sum(refs.values())==269104,"İç referans")
    tick(f"{len(sentences)} cümle, altı rol çifti ve {len(shapes)} tür bilgili desen")
    groups=defaultdict(dict)
    with gzip.open(ARCH/"bicimler.jsonl.gz","rb") as source:
        for line in source:
            r=json.loads(line)
            sid,idx=r["address"].rsplit("/",1)
            i=int(idx)
            require(i not in groups[sid] and i>=0 and not r["overlap"],r["address"])
            groups[sid][i]=r
    controls={x["position"] for x in read(RUN/"kontroller.json")["rows"]}
    held=set(goal["excluded"])
    counts=Counter()
    found=[]
    seen=set()
    empty=dict(conflict=False,paths=[])
    with gzip.open(RUN/"izler.jsonl.gz","rb") as trace,gzip.open(
            out/"izler.jsonl.gz","wt",encoding="utf8",compresslevel=3) as dest:
        for n,(s,eligible,line) in enumerate(zip(sentences,lines(P501_TRACE),trace,strict=True),1):
            v=json.loads(line)
            sid=s["id"]
            require(sid==eligible["sid"]==v["sid"] and sid not in seen and
                    all(s[f]==eligible[f] for f in ("document","signature")),sid)
            seen.add(sid)
            batch=groups.pop(sid,{})
            require(len(batch)==(s["words"] if s["group"]==1 else 0),sid)
            if not batch:
                continue
            records={x["i"]:x for x in v["records"]}
            for i,r in sorted(batch.items()):
                addr=r["address"]
                require(all(r[f]==s[f] for f in ("document","signature","role")) and addr==f"{sid}/{i}",addr)
                if addr in controls:
                    found.append(addr)
                u=records.get(i)
                mark=eligible["positions"][i]
                ready=isinstance(mark,list)
                keys=u["keys"] if u else []
                require((addr in held)==(mark=="kontrol") and (not u or
                        (ready and u["raw"]==r["raw"] and len(keys)==r["candidates"])),addr)
                if u and r["status"] in ("unique","multiple"):
                    require(r["gold_key"] in keys and r["proposal_key"] in keys,addr)
                if r["comparable"]:
                    shape=parts(r["gold_key"])
                    require(r["reference"]["shape"]==(shape in shapes) and
                            r["reference"]["path"]==(r["gold_key"] in refs),addr)
                    fam=family(r)
                    typ=chain(shape,chains,shape in shapes)
                else:
                    shape=fam=typ=None
                fields=("address","raw","fold","role","document","signature","slot","status","selector",
                        "surface","comparable","root","pos","lexicon","proposal_root","proposal_typed",
                        "gold_key","proposal_key")
                item={f:r.get(f) for f in fields}
                item.update(group=group(r,shape),family=fam,chain=typ,narrow=narrow(r),
                    eligibility="uygun" if ready else mark,control=addr in controls,
                    positive_shape=r.get("positive",{}).get("shape"),
                    branches=sorted(u["context"]) if u else [],
                    modes={m:effect(r,u["modes"][m] if u else empty,keys) for m in MODES})
                counts["positions"]+=1
                counts["valid"]+=int(r["comparable"])
                counts["new"]+=int(r["surface"]=="new")
                counts["fresh"]+=int(r["surface"]=="new" and r["comparable"])
                counts["narrow"]+=int(item["narrow"])
                dest.write(json.dumps(item,ensure_ascii=False,separators=(",",":"))+"\n")
            if counts["positions"]//8000!=(counts["positions"]-len(batch))//8000:
                tick(f"İç geliştirme · {counts['positions']}/{expected['positions']}")
    counts["sentences"]=len(seen)
    counts["controls"]=len(controls)
    require(not groups and counts==expected and not set(found)&held,"Bölümler ve kapsam")
    save(out/"girdiler.json",dict(counts=dict(counts),shared=shared,excluded=len(excluded),excluded_words=21,
         authored_hits=len(split["authored_hits"]),control_overlap=sorted(found),roles=split["roles"],
         shapes=len(shapes),chains=len(chains),reference_paths=len(refs),model_scored=False,applied=False))
