"""Kapalı izlerde olası kaynak uyuşmazlıklarını işaretle. Kararlara geri besleme yok."""
from collections import defaultdict
import json
from .bag import MODES

LABELS={
    "karışık":"Aynı öneri ve sağ sözcük için farklı kaynak yolları",
    "tarz":"Tarz öbeğinden önce kaynakta çekimli fiil",
    "durum":"Yönelmeli durum adı ve gelmek",
    "sözlük":"İyelikli adın önünde sözlük adı ve çekim rekabeti",
    "kök":"Farklı kök ile yerel fiil bağlantısı",
    "sınır":"Yinelenen başlıktan sonra yargı sınırı",
    "yönelme":"Yönelmeli adın yükleme bağlanma olasılığı",
    "eski":"Önceki kaynak inceleme grubu",
}
COLS="address raw context prior_reason ek30 ek30_state gold issues peers source_end current_end".split()+[
    name for k in MODES[1:] for name in (k,k+"_state")]


def pair(r):
    # Kısa pencere yalnız bir işarettir. Tam bağlamlar farklı olabilir.
    text=r["context"].rpartition("["+r["raw"]+"]")[2].split()
    return r["ek30"],text[0] if text else ""


def classify(rows):
    buckets=defaultdict(list)
    for r in rows:
        if r["ek30_state"] in {"doğru","yanlış"} and pair(r)[1]:
            buckets[pair(r)].append(r)
    mixed={k:sorted(x["address"] for x in block) for k,block in buckets.items()
           if len({x["gold"] for x in block})>1}
    result=[]
    for r in rows:
        if r["ek30_state"] not in {"doğru","yanlış"}:
            continue
        now=json.loads(json.loads(r["ek30"])[0])
        gold=json.loads(r["gold"])
        f=json.loads(r["facts31"])
        z=f.get("proof",{})
        peers=mixed.get(pair(r),[])
        tags=[]
        if peers:
            tags.append("karışık")
        if r["code31"]=="zaman ve tarz" and gold[-1]=="VERB" and now[-1]=="ADJ":
            tags.append("tarz")
        if "state" in z and "change" in z:
            tags.append("durum")
        if "owned" in z and now[1]=="NOUN" and not now[2] and gold[-1]=="VERB":
            tags.append("sözlük")
        if gold[0]!=now[0] and ("object" in z or "dative" in z or "owner" in z):
            tags.append("kök")
        if f.get("echo"):
            tags.append("sınır")
        if r["head_link"]=="yönelme ve yüklem" and now[-1]=="ADJ":
            tags.append("yönelme")
        if r["review_topic"]:
            tags.append("eski")
        if tags:
            extra=dict(issues=" | ".join(tags),peers=" ".join(peers),source_end=gold[-1],current_end=now[-1])
            result.append({k:extra[k] if k in extra else r[k] for k in COLS})
    return result


def counts(items):
    sets=defaultdict(list)
    for r in items:
        for tag in r["issues"].split(" | "):
            sets[tag].append(r)
    return [dict(code=k,topic=v,n=len(sets[k]),
                 prior_open=sum(r["ek30_state"]=="yanlış" for r in sets[k]),
                 fixed=sum(r["ek30_state"]=="yanlış" and r["ek31_state"]=="doğru" for r in sets[k]),
                 lost=sum(r["ek30_state"]=="doğru" and r["ek31_state"]=="yanlış" for r in sets[k]),
                 still_open=sum(r["ek31_state"]=="yanlış" for r in sets[k])) for k,v in LABELS.items()]
