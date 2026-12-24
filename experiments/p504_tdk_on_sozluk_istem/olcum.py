"""İz kapandıktan sonra sözlük, kaynak desteği ve eski seçiciyle uyuşma."""
from collections import Counter
import csv
import io
import gzip
import json
from .hazirla import RUN,HERE,LEDGER,read,require
from .dosya import save,atomic
from .sozluk import inventory
from .bag import MODES,finite,outer

BUCKETS=("TRAIN","öğrenme","iç","iç_yeni","belirtme_iyelik","sağ_doğrulandı","dışlanan")
FIELDS="n active discriminating single multi present hit wrong_single gap outside right_hit joint tracked corrected harmed net".split()
HEAD="address right_address doc role left right stems unified unknown acc_poss left_status right_status right_hit surface old keys genis genis_hit genis_effect ortak ortak_hit ortak_effect".split()


def table(path,rows,header=None):
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=header or list(rows[0]),delimiter="\t",lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")) else v)
                    for k,v in r.items()})
    atomic(path,buf.getvalue().encode("utf-8-sig"))


def score(ref,keys,indices,right_hit,paired=True):
    n=len(indices)
    known=ref["status"] in ("unique","multiple")
    gap=ref["status"] in ("empty","root_gap","pos_gap","path_gap")
    hit=known and any(keys[j]==ref["gold_key"] for j in indices)
    single=n==1
    # Tek adaylı veya hiçbir ayrım yapmayan mevcut kümeyi kazanım sayma.
    tracked=known and single and len(keys)>1 and ref["group"]==1 and ref["selector"] in ("match","different")
    corrected=tracked and ref["selector"]=="different" and hit
    harmed=tracked and ref["selector"]=="match" and not hit
    counts=dict(n=1,active=int(n>0),discriminating=int(0<n<len(keys)),single=int(single),multi=int(n>1),
                present=int(n>0 and known),hit=int(hit),wrong_single=int(known and single and not hit),
                gap=int(n>0 and gap),outside=int(n>0 and not known and not gap),
                right_hit=int(n>0 and right_hit),joint=int(right_hit and hit and paired),
                tracked=int(tracked),corrected=int(corrected),harmed=int(harmed),net=int(corrected)-int(harmed))
    label="düzeltme" if corrected else "bozulma" if harmed else "değişmez" if tracked else "kıyas dışı"
    return counts,(hit if known else None),label


def compare(out,inner,profiles):
    pool={(b,m):Counter() for b in BUCKETS for m in MODES}
    rows=[]
    with gzip.open(out/"izler.jsonl.gz","rb") as source,gzip.open(LEDGER,"rb") as ledger:
        for line in source:
            sent=json.loads(line)
            batch=[]
            for i in range(sent["size"]):
                v=json.loads(next(ledger))
                require(v["address"]==f"{sent['sid']}/{i}" and v["document"]==sent["doc"] and
                        v["signature"]==sent["signature"],v["address"])
                batch.append(v)
            for r in sent["records"]:
                a,b=batch[r["i"]:r["i"]+2]
                addr=a["address"]
                require(a["group"]==b["group"] and (a["raw"],b["raw"])==(r["left"],r["right"]),addr)
                for ref,keys in ((a,r["keys"]),(b,r["verbs"])):
                    require(ref["candidates"]==len(keys),ref["address"])
                    if ref["status"] in ("unique","multiple"):
                        require(ref["gold_key"] in keys,ref["address"])
                right_hit=b["status"] in ("unique","multiple") and any(
                    r["verbs"][j]==b["gold_key"] for j in r["right_ix"])
                paired=(right_hit and a["status"] in ("unique","multiple") and
                        outer(a["gold_key"]) in profiles[finite(b["gold_key"])]["any"])
                surface=inner.get(addr,"")
                buckets=["dışlanan"] if a["group"]==-1 else ["TRAIN","iç" if a["group"]==1 else "öğrenme"]
                if a["group"]!=-1:
                    if right_hit:
                        buckets.append("sağ_doğrulandı")
                    if r["acc_poss"]:
                        buckets.append("belirtme_iyelik")
                    if surface=="new":
                        buckets.append("iç_yeni")
                row=dict(address=addr,right_address=b["address"],doc=a["document"],
                         role="dışlanan" if a["group"]==-1 else a["role"],left=a["raw"],right=b["raw"],
                         stems=" | ".join(r["stems"]),unified=r["unified"],unknown=r["unknown"],
                         acc_poss=r["acc_poss"],left_status=a["status"],right_status=b["status"],
                         right_hit=right_hit,surface=surface,old=a["selector"],keys=len(r["keys"]))
                for m in MODES:
                    ix=r["support"][m]
                    counts,hit,effect=score(a,r["keys"],ix,right_hit,paired)
                    for name in buckets:
                        pool[name,m].update(counts)
                    row.update({m:len(ix),m+"_hit":hit,m+"_effect":effect})
                rows.append(row)
        require(next(ledger,None) is None,"P435 fazla satır")
    return rows,[dict(group=g,mode=m,**{k:c[k] for k in FIELDS}) for (g,m),c in pool.items()]


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    meta=read(out/"girdiler.json")
    summary,positions,others,inner=inventory()
    links,effects=compare(out,inner,meta["profiles"])
    require(len(links)==meta["observed"],"Bağ sayıları")
    verbs=[]
    for v in read(HERE/"tdk.json")["verbs"]:
        p=meta["profiles"][v["stem"]]
        candidates=[row for row in links if row["role"]!="dışlanan" and v["stem"] in row["stems"].split(" | ")]
        verbs.append(dict(lemma=v["lemma"],id=v["id"],senses=v["n"],unmarked=p["unmarked"],
             nonobj=p["nonobj"],possible=" | ".join(p["any"]),common=" | ".join(p["common"]),
             mentions=len(candidates),unique_stem=sum(x["unified"] for x in candidates),
             explicit=json.dumps(v["senses"],ensure_ascii=False),url=v["url"]))
    table(out/"on_sozluk.tsv",summary)
    table(out/"konumlar_635.tsv",positions)
    table(out/"yol_132.tsv",others)
    table(out/"istemler.tsv",verbs)
    table(out/"baglar.tsv",links,HEAD)
    table(out/"etki.tsv",effects)
    states=sorted({v["state"] for v in summary})
    rows=[]
    for state in states:
        packets=[r for r in summary if r["state"]==state]
        hits=[v for v in positions if v["state"]==state]
        rows.append(dict(state=state,pairs=len(packets),positions=len(hits),
            missing=sum(v["lexicon"]=="missing" for v in hits),other_pos=sum(v["lexicon"]=="other_pos" for v in hits),
            docs=len({v["document"] for v in hits}),proper=sum(v["pos"]=="PROPN" for v in hits)))
    totals=dict(goal["expected"],observed=len(links),supported=sum(r["count"] for r in summary if r["state"]=="tür destekli"),
                supported_pairs=sum(r["state"]=="tür destekli" for r in summary),
                unchecked=sum(r["state"]=="sorgulanmadı" for r in summary))
    controls=dict(checks=checks,excluded=goal["excluded"],typed=len(others),applied=False)
    cmp=dict(totals=totals,rows=rows,effects=effects,applied=False)
    save(out/"kontroller.json",controls)
    save(out/"karsilastirma.json",cmp)
    return dict(phase="P504",source_run=RUN.name,totals=totals,checks=checks,rows=rows,comparison=cmp,
                independent_evaluation=False,agent_draft=True,model_scored=False,training_applied=False,
                calibration_applied=False,production_changed=False,sealed_test_used=False,applied=False,
                labels_changed=False,network_used=False)
