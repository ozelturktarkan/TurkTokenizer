"""Eski makbuzlar, fiziksel kimlikler ve iki ayrı sayım için çapraz denetim."""
import json
from collections import Counter,defaultdict
from experiments.p564_kabul_ve_ret.denetim import records
from .hazirla import BASE,COHORT,P545,RUN,FILES,TABLES,A1,FLAGS,read,table,require,stream,digest,pack
from .izler import closed
from .rapor import report

def hashes(out):
    return {name:digest(out/name) for name in FILES}

def audit(out,tag,cfg,checks):
    obj=read(out/"sonuclar.json")
    require(obj["phase"]=="P569" and obj["models"]==cfg["models"] and obj["preparation"]==tag
        and obj["a1_contract_id"]==A1 and obj["source_run"]==RUN.name
        and all(obj[k]==v for k,v in FLAGS.items()),"P569 kaydı")
    ev=obj["evaluation"]
    c=ev["counts"]
    passed=read(out/"kontroller.json")["checks"]
    require(len(passed)==len(set(passed))==checks,"Ön sınamalar")
    meta=closed(out,tag)
    probes={}
    slots=0
    for line in stream(out/"izler.jsonl.gz"):
        slots+=line["slots"]
        for v in line["probes"]:
            a=f"{line['panel']}/{line['sentence']}/{v['start']}:{v['end']}"
            require(a not in probes,a+" tekil öbek konumu")
            probes[a]=v
    require(slots==meta["slots"],"İz kapsamı")
    previous={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    panel={r["address"]:r for r in table(BASE/"panel_515.tsv")}
    choices=read(P545)
    seen={}
    parts=defaultdict(set)
    for r in records(out/"kararlar.tsv.gz"):
        a=r["address"]
        z=previous.pop(a)
        require(a not in seen and r["changed"]=="False" and all(
            r["p568_changed" if k=="changed" else k]==v for k,v in z.items()),a+" arşiv")
        require(all(r["p569_"+f]==z["p568_"+f] for f in ("ids","state","route","root","right_bpe")),
                a+" sabit fiziksel çıkış")
        seen[a]=r
        parts["all"].add(a)
        if r["p569_state"]=="correct":
            parts["correct"].add(a)
        if r["P185_state"]=="wrong" and r["p569_state"]=="bpe":
            parts["blocked"].add(a)
        if r["previous"] in ("gained","lost"):
            parts["gained" if r["previous"]=="gained" else "restored"].add(a)
            require(r["p569_state"]=="correct",a+" eski kazanım")
        if r["subset"]:
            parts["panel"].add(a)
            b=panel.pop(a)
            v=choices.pop(a)
            require(b["subset"]==r["subset"],a+" panel")
            if b["historical_hit"]=="True":
                paths={x["key"]:x["ids"] for x in v["candidates"]}
                require(b["historical_ids"]==r["expected_ids"] and r["shadow_hit"]=="True"
                        and b["historical_choice"]==r["shadow"]==r["reference"]
                        and json.loads(r["expected_ids"]) in paths[r["shadow"]],a+" P546")
    require(not previous and not choices and not panel and c["states"]==Counter(
        r["p569_state"] for r in seen.values()),"Arşiv kapsamı")
    for k,n in dict(all=28450,correct=22021,blocked=27,gained=46,restored=42,panel=515).items():
        require(len(parts[k])==c[k]==n,k+" koruma")
    require((c["older"],c["newer"],c["original"],c["additional"],c["historical"])==
            (17,10,484,5,489),"Geçmiş hedefler")
    former={a for a,r in seen.items() if r["previous"]=="blocked"}
    newer={a for a,r in seen.items() if r["p566_state"]=="wrong" and r["p569_state"]=="bpe"}
    require(former.isdisjoint(newer) and former|newer==parts["blocked"] and
            (len(former),len(newer))==(cfg["former_blocks"],cfg["new_blocks"]),"17 + 10 engel adresi")
    for file,k in TABLES.items():
        if k=="all":
            continue
        todo=parts[k].copy()
        for r in (records(out/file) if file.endswith(".gz") else table(out/file)):
            a=r["address"]
            todo.remove(a)
            require(seen[a]==r,file)
        require(not todo,file+" kapsam")
    scope={r["address"]:r for r in table(COHORT)}
    rr=table(out/"inceleme_15.tsv")
    groups=defaultdict(list)
    for r in rr:
        a=r["address"]
        expected=scope.pop(a)
        t=probes.pop(a)
        require(r["source_key"]==expected["reference"]==seen[a]["reference"] and
            r["emitted_ids"]==seen[a]["p569_ids"] and r["source_result"]==seen[a]["p569_state"]
            and r["phrase"]==expected["phrase"]==t["phrase"] and r["scope"]==expected["scope"]
            and (r["head"],r["role"])==(t["head"],t["role"]),a+" iki görünüm")
        for f in ("lexical","contextual"):
            key=t[f]["key"]
            ids=t[f]["ids"]
            require(key==r[f+"_key"] and pack(ids)==r[f+"_ids"],a+" aday izi")
            gold=json.loads(r["source_ids"])
            match=bool(ids) and key==r["source_key"] and (gold is None or ids==gold)
            accepted=bool(ids) and key==seen[a]["p185"] and pack(ids)==r["emitted_ids"] and r["route"]=="MORPH"
            require((r[f+"_source"]=="True")==match and (r[f+"_output"]=="True")==accepted,a+" iki yol")
        groups[r["phrase_id"]].append(a)
    require(not scope and set(probes)==set(ev["extra_probes"]) and len(groups)==10,"15 konum, 10 öbek")
    for r in table(out/"obekler_10.tsv"):
        require(groups.pop(r["phrase_id"])==json.loads(r["addresses"]),"Öbek adresleri")
    require(not groups,"Eksik öbek")
    for f,phrase in (("yer_alan_5.tsv","yer alan"),("sik_sik_10.tsv","sık sık")):
        require(table(out/f)==[r for r in rr if r["phrase"]==phrase],f)
    for row in ev["comparisons"]:
        items=[r for r in rr if r["phrase"]==row["phrase"] and row["dataset"] in ("all",r["panel"])]
        require(len(items)==row["positions"] and len({r["phrase_id"] for r in items})==row["phrases"]
            and all(sum(r[k]=="True" for r in items)==row[k] for k in
            ("lexical_source","contextual_source","lexical_output","contextual_output","both_verified")),
            "Ayrı okuma sayımları")
    require((out/"SONUC.md").read_text("utf8")==report(obj),"Sonuç raporu")
