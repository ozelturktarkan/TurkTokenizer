"""P571 fiziksel yolları ve P574 kapalı aday izlerini bağlamla değerlendir."""
import gzip
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p574_yanlis_kabul.izler import Physical,neighbors,signature,closed,predictions,project
from .hazirla import C,RUN,read,save,atomic,stream,require,digest
from .kural import ARMS,decision,previous

def views(spans,line):
    # İki eski kol yalnız denetim amaçlı. Yeni kollar iyelik kopyasından başlar.
    paths={k:project(spans,line["prior"],k) for k in ("iyelik","ortak")}
    for arm in ARMS:
        paths[arm]=project(paths["iyelik"],line["trace"],arm)
    return paths

def seal(out,tag):
    return dict(phase="P575",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                hash=digest(out/"izler.jsonl.gz"),sentences=2497,slots=28065,extra=12)

def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp=out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P575 karar makbuzu")
        tick("Kayıtlı kararlar doğrulandı. Ölçümden devam")
        return
    physical=Physical()
    prior=stream(RUN/"izler.jsonl.gz")
    lines=[]
    slots=extra=0
    for panel in ("DEV","P225"):
        for doc,live in zip(data[panel],predictions(C,panel,data[panel]),strict=True):
            sid=doc["sentence"]
            text=doc["text"]
            old=next(prior)
            require((panel,sid)==(old["panel"],old["sentence"]),sid+" P574 sırası")
            spans=live["spans"]
            units=prepare_text(text).units
            require(len(units)==len(spans),sid+" P21 birimleri")
            slots+=len(live["stages"])
            trace={}
            for j,v in old["trace"].items():
                i=int(j)
                s=spans[i]
                u=units[i]
                raw=text[u.start:u.end]
                require((s["start"],s["end"],s["kind"])==(u.start,u.end,u.kind)
                        and s["chosen"]==v["key"] and s["route"]=="MORPH"
                        and s["ids"]==s["chosen_ids"] and v["ids"]
                        and physical.candidate(raw,s,v["alt"])==v["ids"]
                        and physical.codec.decode(v["ids"])==raw,sid+" P21 yol kimliği")
                left,right=(neighbors(text,units,spans,i,step) for step in (-1,1))
                args=s["chosen"],v["alt"],s["keys"],left,right
                arms,reason=previous(*args)
                require(list(arms)==v["arms"] and reason==v["reason"],sid+" P574 tekrar")
                use,family,why=decision(*args)
                # Ayrı çözümleme anahtarları aynı fiziksel yolu gösterebilir.
                # Bu kayıtları koru, yalnız yol değiştiren öneride farklı kimlik iste.
                if arms or use:
                    require(s["ids"]!=v["ids"],sid+" değişen yolun kimliği")
                if "iyelik" in arms or "ortak" not in arms:
                    require(not use,sid+" iyelik sınırı")
                    continue
                extra+=1
                trace[j]=dict(key=s["chosen"],alt=v["alt"],ids=v["ids"],arms=use,
                    family=family,why=why,previous=reason,start=u.start,end=u.end,
                    left=[vars(c) for c in left],right=[vars(c) for c in right])
            line=dict(panel=panel,sentence=sid,prior=old["trace"],trace=trace)
            paths=views(spans,line)
            hashes={k:signature(v) for k,v in paths.items()}
            require(all(hashes[k]==old["hashes"][k] for k in ("iyelik","ortak")),sid+" P574 dizileri")
            for arm,items in paths.items():
                require(physical.codec.decode([n for s in items for n in s["ids"]])==text,sid+" "+arm+" geri çözüm")
            lines.append(pack(dict(line,hashes=hashes))+"\n")
            if len(lines)%500==0 or len(lines)==2497:
                tick(f"{panel} · {len(lines)}/2497 cümle · {slots} konum · {extra} ek karar")
    require(next(prior,None) is None and (len(lines),slots,extra)==(2497,28065,12),"P575 kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(stamp,seal(out,tag))
