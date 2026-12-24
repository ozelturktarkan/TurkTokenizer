"""ZIP'ten çıkan süreç kapandıktan sonra P606 izleri ve kaynak adresleri karşılaştırılır."""
from collections import Counter
from itertools import zip_longest
import csv
import gzip
import math

from experiments.p604_rust_uc_kol.karsilastir import load_trace, position
from experiments.p605_rust_ortak_kabul.karsilastir import targets
from experiments.p605_rust_ortak_kabul.hazirla import P571, SEAL_571
from experiments.p606_rust_baglam import karsilastir as audit
from .hazirla import PANELS, pack, sha, verify, read, require


def inspect_final(old,new,counts,delta,diff):
    expected=old["P601"]
    final=new["final"]
    bank=new["paths"]
    require(final.keys()==expected.keys(),"P601 alan sözleşmesi")
    ids=[x for s in expected["spans"] for x in s["ids"]]
    matched=ids==new["ids"]
    counts.update(sentences=1,spans=len(final["spans"]),tokens=len(new["ids"]),
                  same_sequences=int(matched),applied=len(final["applied"]),veto=len(final["veto"]),
                  accepted=sum(s["route"]=="MORPH" for s in final["spans"]),slots=len(bank))
    if not matched:
        diff("dizi","",ids,new["ids"])
    for field in ("steps","history","applied","veto","tokens"):
        if expected[field]!=final[field]:
            diff(field,"",expected[field],final[field])
    if bank!=old["P571"]["paths"]:
        diff("yol kümesi","",sha(old["P571"]["paths"]),sha(bank))
    for i,(before,after) in enumerate(zip_longest(expected["spans"],final["spans"])):
        if after and after["route"]=="MORPH":
            pool=bank[str(i)]
            counts.update(candidates=len(pool),paths=sum(len(x) for x in pool.values()))
        if before==after:
            continue
        if before is None or after is None or before.keys()!=after.keys():
            diff("aralık",i,before,after)
            continue
        for k in before:
            if before[k]==after[k]:
                continue
            if k in ("prob","risk"):
                x,y=before[k],after[k]
                delta["different"]+=1
                if x is None or y is None or not math.isfinite(y):
                    delta["missing"]+=1
                else:
                    delta["max_abs"]=max(delta["max_abs"],abs(x-y))
                    delta["above"]+=int(abs(x-y)>1e-12)
                diff("puan/"+k,i,x,y)
            else:
                diff("aralık/"+k,i,before[k],after[k])


def compare(out,prev,src,ref,batches,traces,tick):
    previous=read(prev/"iz_makbuzu.json")["files"]
    require(batches.keys()==previous.keys()==traces.keys() and len(batches)==51,"Parti kapsamı")
    saved,extra=audit.controls(read(verify(audit.P601/"receipt.json",audit.SEAL_601))["outputs"])
    groups=targets(read(verify(P571/"receipt.json",SEAL_571))["outputs"],src["python"]["records"]["P563"])
    panels={panel:Counter(dict.fromkeys(ref["total"],0)) for panel in PANELS}
    guards=Counter(dict.fromkeys(audit.GOALS,0))
    gains=Counter(dict.fromkeys(audit.STAGES,0))
    events=gains.copy()
    fields=Counter()
    delta=Counter(different=0,missing=0,above=0,max_abs=0.)
    with gzip.open(out/"farklar.tsv.gz","wt",encoding="utf-8-sig",newline="") as differences, \
         gzip.open(out/"konumlar.tsv.gz","wt",encoding="utf-8-sig",newline="") as positions:
        log=csv.writer(differences,delimiter="\t",lineterminator="\n")
        log.writerow(["panel","sentence","field","slot","reference","package"])
        rows=csv.writer(positions,delimiter="\t",lineterminator="\n")
        rows.writerow(["address","reference_state","state","route","choice","ids","same"])
        def diff(field,slot,x,y):
            fields[field]+=1
            log.writerow([panel,sid,field,slot,pack(x).decode(),pack(y).decode()])
        for no,(name,docs) in enumerate(batches.items(),1):
            panel=name.split("_")[0]
            counts=panels[panel]
            reference=load_trace(prev/"izler"/(name+".json.gz"),previous[name])
            records=load_trace(out/"izler"/(name+".json.gz"),traces[name])
            for doc,old,new in zip(docs,reference,records,strict=True):
                sid=doc["sentence"]
                require(sid==new["sentence"]==old["sentence"] and
                        new["text_sha"]==old["text_sha"]==sha(doc["text"]),name+" · "+sid)
                inspect_final(old,new,counts,delta,diff)
                final=new["final"]
                for step,edits in final["history"]:
                    events[step]+=len(edits)
                pairs=groups.pop((panel,sid),[])
                for r,_,_ in pairs:
                    want=position(r,old["P601"]["spans"])
                    got=position(r,final["spans"])
                    rows.writerow([r["address"],want["state"],got["state"],got["route"],
                                   got["choice"],pack(got["ids"]).decode(),int(want==got)])
                    if want!=got:
                        diff("P606 konum",r["address"],want,got)
                # Aynı kaynak adresi ve tekil/çoklu yol ölçütleri P606'dan korunur.
                audit.compare_positions(panel,doc,pairs,saved,extra,final,new["paths"],guards,counts,gains,diff)
            if no%10==0 or no==51:
                tick(f"P606 karşılaştırması · {no}/51 parti")
    require(not groups and not saved,"Eksik konum")
    total=Counter()
    for counts in panels.values():
        total.update(counts)
    structural=(not extra and not any(not x.startswith("puan/") for x in fields)
                and total==ref["total"] and panels==ref["panels"] and guards==ref["guards"]
                and gains==ref["last_gain"] and events==ref["stages"])
    close=not (delta["missing"] or delta["above"])
    return dict(total=total,panels=panels,guards=guards,stages=events,last_gain=gains,
                differences=fields,scores=delta,structural_match=structural,scores_close=close,
                exact=structural and not fields,passed=structural and close)
