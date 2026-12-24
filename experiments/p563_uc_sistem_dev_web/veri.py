"""Metinler önce ayrılır. Eski kararlar yalnız tarama kapandıktan sonra eşlenir."""
from collections import Counter
import json
from experiments.p543_kontrollu_a3.dosya import require,stream,read,table
from .hazirla import DEV,WEB,D250,W225,P545,PANEL,REPLAY,SIZE,WORDS,SETS,pack

def address(panel,sid,lo,hi):
    return f"{panel}/{sid}/{lo}:{hi}"

def raw_inputs():
    data={k:{} for k in SETS}
    for row in stream(DEV):
        sid=row["id"]
        text=row["text"]
        doc=row["document"]
        require(data["DEV"].setdefault(sid,(doc,text))==(doc,text),sid+" DEV")
    for row in read(WEB/"panel.json"):
        sid=row["sentence"]
        require(sid not in data["P225"],sid)
        data["P225"][sid]=(row["document"],row["text"])
    for k in SETS:
        require(len(data[k])==SIZE[k] and len({d for d,_ in data[k].values()})==(36 if k=="DEV" else 512),
                k+" cümle ve belge sayısı")
    return {k:[dict(sentence=s,document=d,text=t) for s,(d,t) in sorted(v.items())] for k,v in data.items()}

def dev_reference():
    prior={}
    for line in stream(D250/"paired.jsonl.gz"):
        for w in line["dev"]:
            key=w["id"],w["token"]
            require(key not in prior,str(key))
            prior[key]=(w,line["text"])
    refs={}
    fields=("id","document","token","unit","raw","start","end","runtime_status",
            "overlapping_units","gold_key","source_label_resolved","reachable")
    for row in stream(DEV):
        sid=row["id"]
        old,text=prior.pop((sid,row["token"]))
        require(row["text"]==text and all(row[k]==old[k] for k in fields),sid+" P250")
        refs.setdefault(sid,[]).append(old)
    require(not prior and len(refs)==SIZE["DEV"] and sum(map(len,refs.values()))==WORDS["DEV"],"DEV referansı")
    return refs

def jsonlines(path):
    with path.open(encoding="utf-8-sig") as f:
        for line in f:
            yield json.loads(line)

def web_reference():
    refs=read(WEB/"reference.json")
    prior={}
    for row in jsonlines(W225/"pairs.jsonl"):
        key=row["sentence"],row["start"],row["end"]
        require(key not in prior,str(key))
        prior[key]=row
    result={}
    for sid,words in refs.items():
        result[sid]=[]
        for w in words:
            row=prior.pop((sid,w["start"],w["end"]))
            require(all(row[k]==v for k,v in w.items()),sid+" P225 kaynak")
            result[sid].append(row)
    archived={w["sentence"]:w["spans"] for w in jsonlines(W225/"P185.jsonl")}
    require(not prior and result.keys()==archived.keys() and len(result)==SIZE["P225"]
            and sum(map(len,result.values()))==WORDS["P225"],"Web referansı")
    return result,archived

def control():
    # P185'in ilk 484 kabulü ve daha sonra seçici düzeyinde değişen beş konum.
    initial={w["address"]:w for w in read(P545/"konumlar.json")}
    later={w["address"]:w for w in table(REPLAY)}
    items={}
    counts=Counter()
    for row in table(PANEL):
        k=row["address"]
        x=initial[k]
        w=later[k]
        kept=row["after"]=="True"
        prior=row["before"]=="True"
        require(k not in items and k==address(x["panel"],x["sentence"],x["start"],x["end"])
                and w["panel"]==x["panel"]==row["panel"] and w["raw"]==row["raw"]==x["raw"]
                and w["reference"]==row["reference"] and w["P185"]==row["selected_P185"]
                and w["after"]==w["cold_hit"]==row["after"] and (not prior or kept),k+" panel kimliği")
        subset="original" if prior else "additional" if kept else "open"
        counts[x["panel"],subset]+=1
        items[k]=dict(panel=x["panel"],sentence=x["sentence"],document=x["document"],raw=x["raw"],
             subset=subset,reference=row["reference"],p185=row["selected_P185"],ids=json.loads(row["ids_P185"]),
             expected_ids=json.loads(w["ids_after"]) if kept else None,
             web_ids=json.loads(row["web_reference_ids"]) if x["panel"]=="P225" else None,
             proposed=w["proposal"],context=row["context"])
    require(len(items)==515 and items.keys()==initial.keys()==later.keys() and
            counts=={("DEV","original"):388,("DEV","additional"):2,("DEV","open"):22,
                     ("P225","original"):96,("P225","additional"):3,("P225","open"):4},"515 adres")
    return items
