"""Kapalı P571 çıktılarında gölge A3 kararları. Doğru etiketler bu aşamada yok."""
import gzip
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p567_dort_grup_kabul.izler import Physical
from experiments.p570_iyelik_ve_belirtme.izler import neighbors,signature
from experiments.p571_ortak_motor.izler import predictions,closed
from .hazirla import A,B,C,read,save,digest,require,stream,atomic
from .kural import ARMS,proposal

def project(spans,trace,arm):
    output=list(spans)
    for j,entry in trace.items():
        if arm not in entry["arms"]:
            continue
        i=int(j)
        s=spans[i]
        require(s["route"]=="MORPH" and s["chosen"]==entry["key"] and entry["alt"] in s["keys"]
                and entry["ids"] and entry["ids"]!=s["ids"],"P574 gölge aday")
        output[i]=dict(s,chosen=entry["alt"],chosen_ids=entry["ids"],ids=entry["ids"],
                       reason="P574_SHADOW",prob=None,risk=None)
    return output

def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    target=out/"izler.jsonl.gz"
    seal=out/"iz_makbuzu.json"
    if seal.exists():
        require(read(seal)==dict(preparation=tag,hash=digest(target),sentences=2497,slots=28065),
                "P574 kayıtlı izler")
        return
    candidates=Physical()
    prior=stream(A/"izler.jsonl.gz")
    pairs=stream(B/"izler.jsonl.gz")
    lines=[]
    slots=0
    for panel in ("DEV","P225"):
        for doc,live in zip(data[panel],predictions(C,panel,data[panel]),strict=True):
            sid=doc["sentence"]
            text=doc["text"]
            old,pair=next(prior),next(pairs)
            spans=live["spans"]
            require(all((v["panel"],v["sentence"])==(panel,sid) for v in (old,pair))
                    and pair["base"]==signature(spans) and old["trace"].keys()==live["stages"].keys(),sid+" eski hizalar")
            units=prepare_text(text).units
            require(len(units)==len(spans),sid+" birimler")
            trace={}
            slots+=len(old["trace"])
            for j,v in old["trace"].items():
                i=int(j)
                s=spans[i]
                require((s["start"],s["end"],s["chosen"])==(v["start"],v["end"],v["chosen"]),sid+" öneri")
                if s["route"]!="MORPH" or not v["alt"] or not v["alt_ids"]:
                    continue
                alt=v["alt"]
                raw=text[s["start"]:s["end"]]
                require(s["ids"]==s["chosen_ids"] and candidates.candidate(raw,s,alt)==v["alt_ids"]
                        and candidates.codec.decode(v["alt_ids"])==raw,sid+" fiziksel aday")
                left,right=(neighbors(text,units,spans,i,step) for step in (-1,1))
                arms,reason=proposal(s["chosen"],alt,s["keys"],left,right)
                require(("dar" in arms)==bool(pair["trace"].get(j,{}).get("dar")),sid+" P570 yeniden üretim")
                trace[j]=dict(key=s["chosen"],alt=alt,ids=v["alt_ids"],arms=arms,reason=reason)
            hashes={}
            for arm in ARMS:
                adjusted=project(spans,trace,arm)
                require(candidates.codec.decode([n for s in adjusted for n in s["ids"]])==text,sid+" geri çözüm")
                hashes[arm]=signature(adjusted)
            require(hashes["dar"]==pair["hashes"]["dar"],sid+" P570 dar kol")
            lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes))+"\n")
            if len(lines)%500==0 or len(lines)==2497:
                tick(f"{panel} · {len(lines)}/2497 cümle · {slots} aday konumu")
    require(next(prior,None) is None and next(pairs,None) is None and (len(lines),slots)==(2497,28065),"İz kapsamı")
    atomic(target,gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(seal,dict(preparation=tag,hash=digest(target),sentences=2497,slots=28065))
