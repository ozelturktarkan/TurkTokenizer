"""Kaynak etiketlerine başvurmadan P571 çıktısı ve P597 geniş seçimini birleştir."""
import gzip
from collections import Counter
from codec_p21 import Tokenizer
from experiments.p563_uc_sistem_dev_web.hazirla import pack, SETS
from experiments.p571_ortak_motor.izler import predictions, closed
from experiments.p597_coklu_fiziksel_yol.izler import signature, choice_signature
from .hazirla import C, RUN, CHECK, POOL, PINS, SCOPE, read, stream, require, digest, save, atomic


def originals(data):
    for panel in SETS:
        for doc,live in zip(data[panel],predictions(C,panel,data[panel]),strict=True):
            yield panel,doc,live


def applied(d):
    if "genis" in d["arms"]:
        return d["alt"],d["representatives"][d["alt"]]
    return d["key"],d["ids"]


def rebuild(spans,trace):
    result = list(spans)
    for j,d in trace.items():
        i = int(j)
        s = spans[i]
        require(s["route"]=="MORPH" and (s["start"],s["end"])==(d["start"],d["end"])
                and s["ids"] in d["paths"][s["chosen"]] and d["ids"] in d["paths"][d["key"]],
                j+" · iki seçimin fiziksel yolları")
        if (s["chosen"],s["ids"])!=(d["key"],d["ids"]):
            result[i] = dict(s,chosen=d["key"],ids=d["ids"],chosen_ids=d["ids"],reason="P597_REPLAY",
                             prob=None,risk=None)
    return result


def seal(out,tag,counts):
    return dict(phase="P600", preparation=tag, receipts=PINS, hash=digest(out/"izler.jsonl.gz"),
                counts=counts)


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    proof = out/"iz_makbuzu.json"
    if proof.is_file():
        old = read(proof)
        require(old==seal(out,tag,old["counts"]), "P600 iz makbuzu")
        tick("Kapalı izler doğrulandı. Kaynak karşılaştırmasından devam")
        return old["counts"]
    codec = Tokenizer()
    require(len(codec.entries)==345127,"P21 kimlik sayısı")
    counts = Counter()
    lines = []
    archives = [stream(p/"izler.jsonl.gz") for p in (POOL,RUN,CHECK)]
    for (panel,doc,live),pool,wide,check in zip(originals(data),*archives,strict=True):
        sid,text = doc["sentence"],doc["text"]
        orig = live["spans"]
        keys = {str(i) for i,s in enumerate(orig) if s["route"]=="MORPH"}
        require(all((x["panel"],x["sentence"])==(panel,sid) and x["trace"].keys()==keys
                    for x in (pool,wide,check)),sid+" · iz sırası ve kapsam")
        trace = {}
        for j,d in wide["trace"].items():
            s = orig[int(j)]
            p = pool["trace"][j]
            c = check["trace"][j]
            paths = {item["key"]:item["paths"] for item in p["choices"]}
            key,ids = applied(d)
            require(len(paths)==len(p["choices"])==d["candidates"] and sorted(paths)==s["keys"]
                    and s["complete"] and s["boundary"] and s["chosen_ids"]==s["ids"],
                    sid+"/"+j+" · P578 adayları")
            require((s["start"],s["end"])==(p["start"],p["end"])==(d["start"],d["end"])
                    ==(c["start"],c["end"]) and d["raw"]==c["raw"]==text[s["start"]:s["end"]],
                    sid+"/"+j+" · aralık")
            require((key,ids)==(c["key"],c["ids"]) and not any(z["ids"] for z in c["decisions"].values()),
                    sid+"/"+j+" · P599 kontrolü")
            trace[j] = dict(start=s["start"],end=s["end"],key=key,ids=ids,paths=paths)
            counts["candidates"] += len(paths)
            counts["ambiguous"] += int(len(paths)>1)
            counts["paths"] += sum(map(len,paths.values()))
        final = rebuild(orig,trace)
        hashes = dict(p571=signature(orig),genis=signature(final))
        choices = dict(p571=choice_signature(orig),genis=choice_signature(final))
        for name,values in (("hashes",hashes),("choice_hashes",choices)):
            require(values["genis"]==wide[name]["genis"]==check[name]["p597"]==check[name]["genis"]
                    ==check[name]["dar"],sid+" · "+name)
        for arm,spans in (("p571",orig),("genis",final)):
            ids = [i for s in spans for i in s["ids"]]
            require(codec.decode(ids)==text,sid+" · "+arm+" tam metin geri çözümü")
            counts[arm+"_tokens"] += len(ids)
        counts["sentences"] += 1
        counts["slots"] += len(live["stages"])
        counts["accepted"] += len(keys)
        counts["changed_sentences"] += int(hashes["p571"]!=hashes["genis"])
        counts["changed_choices"] += int(choices["p571"]!=choices["genis"])
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes,choice_hashes=choices))+"\n")
        if counts["sentences"]%500==0 or counts["sentences"]==SCOPE["sentences"]:
            tick(f"{panel} · {counts['sentences']}/2497 cümle · {counts['accepted']} kabul · {counts['candidates']} aday")
    for k in ("sentences","slots","accepted","candidates","ambiguous"):
        require(counts[k]==SCOPE[k],"P600 iz sayısı · "+k)
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),compresslevel=3,mtime=0))
    save(proof,seal(out,tag,dict(counts)))
    return dict(counts)
