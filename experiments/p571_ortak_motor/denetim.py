"""Sonucu P568 ve P569 adres listelerinden yeniden say. Farklar raporda kalsın."""
from collections import Counter
import json
from experiments.p564_kabul_ve_ret.denetim import records
from .hazirla import A1,FLAGS,BASE,P545,P568,P569,RUN,FILES,TABLES,read,table,digest,require
from .olcum import snapshot
from .rapor import report

def hashes(out):
    return {f:digest(out/f) for f in FILES}

def audit(out,tag,cfg,checks):
    obj=read(out/"sonuclar.json")
    require(obj["phase"]=="P571" and obj["preparation"]==tag and obj["source_run"]==RUN.name and
        obj["a1_contract_id"]==A1 and obj["engine"]==cfg["engine"] and obj["models"]==cfg["models"]
        and all(obj[k]==v for k,v in FLAGS.items()),"P571 kimliği")
    passed=read(out/"kontroller.json")["checks"]
    require(len(passed)==len(set(passed))==checks,"P571 sınamaları")
    ev=obj["evaluation"]
    c=ev["counts"]
    old={r["address"]:r for r in records(P568/"kararlar.tsv.gz")}
    prev={r["address"]:r for r in records(P569/"kararlar.tsv.gz")}
    panel={r["address"]:r for r in table(BASE/"panel_515.tsv")}
    bank=read(P545)
    seen={}
    parts={v:set() for v in TABLES.values()}
    hist=set()
    for r in records(out/"kararlar.tsv.gz"):
        a=r["address"]
        require(a not in seen,a+" çift kayıt")
        seen[a]=r
        z=old.pop(a)
        b=prev.pop(a)
        parts["all"].add(a)
        require(all(z[k]==r[k]==b[k] for k in ("raw","panel","document","reference","context","previous",
                "p185","subset","expected_ids","shadow_hit","shadow")) and
                snapshot(r,"p568")==snapshot(z,"p568")==snapshot(b,"p569") and
                snapshot(r,"P185")==snapshot(z,"P185"),a+" P568 ve P569")
        same=snapshot(r,"p571")==snapshot(z,"p568") and r["p571_choice"]==z["p185"]
        delta=snapshot(r,"p571")!=snapshot(z,"P185")
        require((r["same"]=="True")==same and (r["changed_vs_p185"]=="True")==delta,a+" geçiş")
        if r["stages"]:
            stages=json.loads(r["stages"])
            require(len(stages)==len(json.loads(r["reasons"]))==6 and stages[-1]==r["p571_route"],a+" aşama")
        if not same:
            parts["diff"].add(a)
        if delta:
            parts["delta"].add(a)
        if z["p568_state"]=="correct":
            parts["correct"].add(a)
            if not same:
                parts["loss"].add(a)
        if z["P185_state"]=="wrong" and z["p568_state"]=="bpe":
            parts["blocks"].add(a)
        if z["previous"] in ("gained","lost"):
            parts["gain" if z["previous"]=="gained" else "recovery"].add(a)
        if z["subset"]:
            parts["panel"].add(a)
            v=panel.pop(a)
            pp=bank.pop(a)
            require(v["subset"]==z["subset"],a+" panel")
            if v["historical_hit"]=="True":
                paths={x["key"]:x["ids"] for x in pp["candidates"]}
                require(v["historical_ids"]==z["expected_ids"] and z["shadow_hit"]=="True" and
                        v["historical_choice"]==z["shadow"]==z["reference"] and
                        json.loads(z["expected_ids"]) in paths[z["shadow"]],a+" tarihsel yol")
                hist.add(a)
    require(not old and not prev and not bank and not panel and len(hist)==489,"Tüm adresler")
    require(len(hist-parts["diff"])==c["historical"] and c["panel_correct"]==sum(
        seen[a]["p571_state"]=="correct" and seen[a]["p571_ids"]==seen[a]["expected_ids"] for a in hist)
        and c["external_bpe"]==sum(seen[a]["subset"]=="additional" for a in hist-parts["diff"]),
        "Tarihsel panel")
    for name,k in TABLES.items():
        require(len(parts[k])==c["sizes"][k] and len(parts[k]-parts["diff"])==c["same"][k],name+" toplam")
        if k=="all":
            continue
        left=parts[k].copy()
        for r in (records(out/name) if name.endswith(".gz") else table(out/name)):
            a=r["address"]
            left.remove(a)
            require(seen[a]==r,name+" satır")
        require(not left,name+" eksik")
        if k in ("correct","blocks","panel","gain","recovery"):
            ref=records(P569/name) if name.endswith(".gz") else table(P569/name)
            require({x["address"] for x in ref}==parts[k],name+" P569")
    for k,n in dict(all=28450,blocks=27,correct=22021,panel=515,gain=46,recovery=42).items():
        require(len(parts[k])==n,k+" sabit kapsam")
    for k in ("P185","p568","p571"):
        require(c["states"][k]==Counter(r[k+"_state"] for r in seen.values()),k+" tam yol")
        for panel_name,level,field in (("DEV","full","state"),("P225","full","state"),("P225","root","root")):
            counts=Counter(r[k+"_"+field] for r in seen.values() if r["panel"]==panel_name)
            m=ev["levels"][panel_name+"_"+level][k]
            require(m["n"]==sum(counts.values()) and all(m[s]==counts[s] for s in
                    ("correct","wrong","unknown","bpe","split")),k+" "+panel_name+" "+level)
    transitions=Counter((r["P185_state"],r["p571_state"]) for r in seen.values())
    require(c["gains"]==transitions["bpe","correct"] and c["blocks"]==transitions["wrong","bpe"]
        and c["losses"]==sum(n for (u,v),n in transitions.items() if u=="correct" and v!="correct"),
        "P185 farkları")
    sentences=table(out/"cumleler.tsv")
    require(len({(r["panel"],r["sentence"]) for r in sentences})==len(sentences)==c["sentences"]==2497
            and sum(int(r["slots"]) for r in sentences)==c["slots"]==28065 and
            sum(int(r["n"]) for r in table(out/"rotalar.tsv"))==28065,"Cümle sayıları")
    require(sum(r["same_output"]=="True" for r in sentences)==c["same_sentences"] and
            all(sum(r[k]=="True" for r in sentences)==n for k,n in c["arms"].items()),"Canlı model izleri")
    exact=(not parts["diff"] and c["same_sentences"]==2497 and min(c["arms"].values())==2497 and
           all(v["p568"]==v["p571"] for v in ev["levels"].values()))
    require(exact==ev["exact"] and (out/"SONUC.md").read_text("utf8")==report(obj),"Rapor")
