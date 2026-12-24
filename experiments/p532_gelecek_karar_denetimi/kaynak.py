"""Kararlar kapandıktan sonra eski ve yeni inceleme işaretlerini birleştir."""
from collections import defaultdict
import json
from .bag import MODES

LABELS={"önceki":"P531 inceleme işareti",
        "tekrar":"Yinelenen başlıkta farklı kaynak yolları",
        "bağ":"İyelik ve dış hâli hemen izleyen çekim",
        "ayrışma":"Yerel ve ortak koşulun farklı kararları",
        "durum":"Durum değişiminde çekim ve sıfat-fiil rekabeti"}
COLS=("address raw context gold prior_reason reason issues prior_issues peer peer_gold "
      "ek30 ek30_state").split()+[v for m in MODES for v in (m,m+"_state")]


def classify(rows,prior):
    # Karar işlevi bu listeleri ya da kaynak yollarını almaz.
    lookup={r["address"]:r for r in rows}
    peers={}
    for a,r in lookup.items():
        f=json.loads(r["facts32"])
        if f.get("peer") is None:
            continue
        b=a.rsplit("/",1)[0]+"/"+str(f["peer"])
        if b in lookup and r["raw"]==lookup[b]["raw"] and r["gold"]!=lookup[b]["gold"]:
            peers[a]=b
            peers[b]=a
    result=[]
    for a,r in lookup.items():
        if r["ek31_state"] not in {"doğru","yanlış"}:
            continue
        f=json.loads(r["facts32"])
        tags=[]
        if a in prior:
            tags.append("önceki")
        if a in peers:
            tags.append("tekrar")
        if r["code32"]=="aktarım" and {"oblique","finite"}<=f["proof"].keys():
            tags.append("bağ")
        if r["yerel32"]!=r["ek32"]:
            tags.append("ayrışma")
        if r["code32"]=="durum":
            tags.append("durum")
        if tags:
            peer=peers.get(a,"")
            extra=dict(issues=" | ".join(tags),peer=peer,peer_gold=lookup[peer]["gold"] if peer else "",
                       prior_issues=prior.get(a,{}).get("issues",""))
            result.append({k:extra[k] if k in extra else r[k] for k in COLS})
    return result


def counts(items):
    sets=defaultdict(list)
    for r in items:
        for tag in r["issues"].split(" | "):
            sets[tag].append(r)
    return [dict(code=k,topic=v,n=len(sets[k]),
                 prior_open=sum(r["ek31_state"]=="yanlış" for r in sets[k]),
                 fixed=sum(r["ek31_state"]=="yanlış" and r["ek32_state"]=="doğru" for r in sets[k]),
                 lost=sum(r["ek31_state"]=="doğru" and r["ek32_state"]=="yanlış" for r in sets[k]),
                 still_open=sum(r["ek32_state"]=="yanlış" for r in sets[k])) for k,v in LABELS.items()]
