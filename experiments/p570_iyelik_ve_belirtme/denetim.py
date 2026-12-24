"""P569 tablosu, P545/P563 paneli ve mühürlü izlerle iki öneriyi denetle."""
import json
from collections import Counter,defaultdict
from experiments.p564_kabul_ve_ret.denetim import records
from .hazirla import ARMS,BASE,P545,RUN,FILES,TABLES,A1,FLAGS,read,table,require,stream,digest,pack
from .izler import closed
from .rapor import report

def hashes(out):
    return {name:digest(out/name) for name in FILES}

def audit(out,tag,cfg,checks):
    obj=read(out/"sonuclar.json")
    require(obj["phase"]=="P570" and obj["models"]==cfg["models"] and obj["preparation"]==tag
        and obj["a1_contract_id"]==A1 and obj["source_run"]==RUN.name
        and all(obj[k]==v for k,v in FLAGS.items()),"P570 kaydı")
    ev=obj["evaluation"]
    totals=ev["counts"]
    passed=read(out/"kontroller.json")["checks"]
    require(len(passed)==len(set(passed))==checks,"Sınama kaydı")
    meta=closed(out,tag)
    probes={}
    slots=0
    for line in stream(out/"izler.jsonl.gz"):
        slots+=line["slots"]
        for v in line["trace"].values():
            a=f"{line['panel']}/{line['sentence']}/{v['start']}:{v['end']}"
            require(a not in probes and (not v["dar"] or v["genis"]),a+" öneri kapsamı")
            probes[a]=v
    require(slots==meta["slots"] and len(probes)==meta["pairs"],"İz kapsamı")
    previous={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    panel={r["address"]:r for r in table(BASE/"panel_515.tsv")}
    bank=read(P545)
    parts=defaultdict(set)
    seen={}
    for r in records(out/"kararlar.tsv.gz"):
        a=r["address"]
        z=previous.pop(a)
        require(a not in seen and all(r[k]==v for k,v in z.items()),a+" P569 kaydı")
        seen[a]=r
        parts["all"].add(a)
        d=probes.pop(a,None)
        k=r["group"]
        state=z["p569_state"]
        require(bool(k)==bool(d),a+" hedef")
        if d:
            parts["focus"].add(a)
            parts[k].add(a)
            parts[r["panel"]].add(a)
            require((d["key"],d["alt"],pack(d["ids"]),pack(d["alt_ids"]),d["reason"],d["direction"])==
                    (z["p185"],z["alt"],z["p569_ids"],z["alt_ids"],r["evidence"],r["direction"]),
                    a+" iki okuma")
            x,y=json.loads(z["p185"]),json.loads(z["alt"])
            require(x[0]==y[0] and x[1]==x[3]==y[1]==y[3]=="NOUN" and x[2][:-1]==y[2][:-1]
                    and {x[2][-1][0],y[2][-1][0]}=={"POSS_3_SING","CASE_ACC"}
                    and y[2][-1][0]==r["direction"],a+" ek farkı")
            source=json.loads(r["reference_ids"])
            matched=z["alt"]==z["reference"] and (source is None or source==d["alt_ids"])
            expected=("belirsiz" if state=="unknown" else "koruma" if state=="correct"
                      else "fırsat" if matched else "üçüncü")
            require(k==expected and pack(d["third"])==r["plural_paths"] and
                    pack(d["left"])==r["left_cues"] and pack(d["right"])==r["right_cues"],a+" kanıt")
            if k=="fırsat":
                parts[r["direction"]].add(a)
            for v in d["third"]:
                p=json.loads(v["key"])
                require(p[:2]==x[:2] and p[3]==x[3] and p[2][:-1]==x[2][:-1]
                        and p[2][-1][0]=="POSS_3_PLUR",a+" üçüncü yol")
            hit=any(v["key"]==r["reference"] and v["ids"] and (source is None or source==v["ids"])
                    for v in d["third"])
            require((r["plural_match"]=="True")==hit,a+" çoğul iyelik")
            if k=="üçüncü":
                require(ev["third"]["address"]==a and ev["third"]["plural_match"]==hit,a+" rakip")
        else:
            parts["outside"].add(a)
        if state=="correct":
            parts["protected"].add(a)
        if z["P185_state"]=="wrong" and state=="bpe":
            parts["blocked"].add(a)
        if z["previous"] in ("gained","lost"):
            parts["gained" if z["previous"]=="gained" else "restored"].add(a)
        if z["subset"]:
            parts["panel"].add(a)
            b=panel.pop(a)
            v=bank.pop(a)
            require(b["subset"]==z["subset"],a+" panel")
            if b["historical_hit"]=="True":
                paths={x["key"]:x["ids"] for x in v["candidates"]}
                require(b["historical_ids"]==z["expected_ids"] and z["shadow_hit"]=="True"
                        and b["historical_choice"]==z["shadow"]==z["reference"]
                        and json.loads(z["expected_ids"]) in paths[z["shadow"]],a+" P546")
        for arm in ARMS:
            changed=bool(d and d[arm])
            require((r[arm+"_changed"]=="True")==changed and r[arm+"_route"]==z["p569_route"]
                    and r[arm+"_choice"]==(z["alt"] if changed else z["p185"])
                    and r[arm+"_ids"]==(z["alt_ids"] if changed else z["p569_ids"]),a+" "+arm+" kimlik")
            after=state
            effect="aynı"
            if changed:
                require(z["p569_route"]=="MORPH" and z["alt_ids"]!=z["p569_ids"],a+" kabul")
                after={"koruma":"wrong","fırsat":"correct","üçüncü":"wrong","belirsiz":"unknown"}[k]
                effect={"koruma":"kayıp","fırsat":"kazanım","üçüncü":"farklı yanlış","belirsiz":"belirsiz değişim"}[k]
            else:
                require(r[arm+"_root"]==z["p569_root"],a+" kök")
            require(r[arm+"_state"]==after and r[arm+"_effect"]==effect,a+" "+arm+" etki")
        if r["genis_changed"]=="True":
            parts["changed"].add(a)
            if k=="koruma":
                parts["losses"].add(a)
            if k=="fırsat":
                parts["wins"].add(a)
        if k=="fırsat" and r["dar_changed"]=="False":
            parts["remaining"].add(a)
    require(not previous and not probes and not panel and not bank and
            Counter(r["p569_state"] for r in seen.values())==ev["baseline"],"P569 arşivi")
    for k,n in dict(all=28450,focus=165,outside=28285,protected=22021,blocked=27,gained=46,restored=42,
                    panel=515,**cfg["groups"],**cfg["targets"]).items():
        require(len(parts[k])==n,k+" kapsam")
    for file,k in TABLES.items():
        if k=="all":
            continue
        remaining=parts[k].copy()
        for r in (records(out/file) if file.endswith(".gz") else table(out/file)):
            a=r["address"]
            remaining.remove(a)
            require(seen[a]==r,file)
        require(not remaining,file+" kapsam")
    for name,n in (("koruma_22021.tsv.gz","protected"),("engellenen_27.tsv","blocked"),
                   ("panel_515.tsv","panel"),("kazanim_46.tsv","gained"),("geri_alinan_42.tsv","restored")):
        addresses={r["address"] for r in (records(RUN/name) if name.endswith(".gz") else table(RUN/name))}
        require(addresses==parts[n],name+" P569 adresleri")
    require(sum(seen[a]["previous"]=="blocked" for a in parts["blocked"])==17 and
            sum(seen[a]["p566_state"]=="wrong" for a in parts["blocked"])==10,"Eski ve yeni engeller")
    for arm in ARMS:
        changed={a for a,r in seen.items() if r[arm+"_changed"]=="True"}
        require(changed<=parts["focus"] and not changed&parts["blocked"],arm+" sınır")
        for group,arms in totals.items():
            addresses=parts[group]
            c=arms[arm]
            wins=len(addresses&changed&parts["fırsat"])
            losses=len(addresses&changed&parts["koruma"])
            states=Counter(seen[a][arm+"_state"] for a in addresses)
            require(len(addresses)==c["n"] and len(addresses&changed)==c["changed"] and
                (wins,losses,wins-losses)==(c["wins"],c["losses"],c["net"]) and
                c["retained"]==len((addresses&parts["protected"])-changed) and
                c["kept_blocks"]==len(addresses&parts["blocked"]) and
                all(c[k]==states[k] for k in ("correct","wrong","bpe","unknown","split")),arm+" "+group)
        c=totals["all"][arm]
        hist={a for a in parts["panel"] if seen[a]["subset"] in ("original","additional")}
        require(len(hist)==489 and c["historical_kept"]==len(hist-changed) and
            c["accepted_panel"]==sum(seen[a][arm+"_ids"]==seen[a]["expected_ids"] and
            seen[a][arm+"_state"]=="correct" for a in hist) and c["correct"]==22021+c["net"],arm+" toplam")
        for dataset,field in (("DEV_full","state"),("P225_full","state"),("P225_root","root")):
            panel_name=dataset.split("_")[0]
            m=ev["levels"][dataset][arm]
            st=Counter(r[arm+"_"+field] for r in seen.values() if r["panel"]==panel_name)
            require(m["n"]==sum(st.values()) and all(m[k]==st[k] for k in ("correct","wrong","unknown","bpe","split")),
                    arm+" "+dataset)
    require((out/"SONUC.md").read_text("utf8")==report(obj),"Rapor")
