"""P565, P563 ve P545 arşivlerinden bağımsız adres ve çıktı denetimi."""
import json
from collections import Counter,defaultdict
from experiments.p564_kabul_ve_ret.denetim import records
from .hazirla import BASE,old,ARMS,RUN,COHORT,TABLES,FILES,A1,FLAGS,require,read,digest,stream,table
from .izler import closed
from .rapor import report

def hashes(out):
    return {f:digest(out/f) for f in FILES}

def audit(out,tag,cfg,checks):
    obj=read(out/"sonuclar.json")
    require(obj["phase"]=="P566" and obj["models"]==cfg["models"] and obj["preparation"]==tag
        and obj["a1_contract_id"]==A1 and obj["source_run"]==RUN.name
        and all(obj[k]==v for k,v in FLAGS.items()),"P566 kaydı")
    ev=obj["evaluation"]
    passed=read(out/"kontroller.json")["checks"]
    require(len(passed)==len(set(passed))==checks,"Ön sınamalar")
    meta=closed(out,tag)
    slots=0
    changes=set()
    for line in stream(out/"izler.jsonl.gz"):
        slots+=len(line["trace"])
        for t in line["trace"].values():
            if t["before"]!=t["route"]:
                require(t["before"]=="MORPH" and t["route"]=="BPE" and t["derived"]
                     and not t["owner"] and t["noun_count"]>0 and not t["observed"],"Karar kanıtı")
                changes.add(f"{line['panel']}/{line['sentence']}/{t['start']}:{t['end']}")
    require(slots==meta["slots"],"İz sayısı")
    prev={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    cases={r["address"]:r["cohort"] for r in table(COHORT)}
    ref={r["address"]:r for r in table(BASE/"panel_515.tsv")}
    choices=read(old.old.OLD)
    seen={}
    docs=defaultdict(Counter)
    parts=defaultdict(set)
    def snapshot(r,k):
        return tuple(r[k+"_"+x] for x in ("state","route","ids","root"))
    for r in records(out/"kararlar.tsv.gz"):
        a=r["address"]
        pr=prev.pop(a)
        require(a not in seen and all(r[k]==pr[k] for k in ("raw","subset","document","panel","a1",
            "reference","p185","expected_ids","previous","shadow_hit","shadow"))
            and r["cohort"]==cases.get(a,""),a+" kaynak")
        seen[a]=r
        x=snapshot(r,"P185")
        b=snapshot(r,"p565")
        y=snapshot(r,"p566")
        require(x==snapshot(pr,"P185") and b==snapshot(pr,"p565") and
                (r["changed"]=="True")==(b!=y),a+" taban")
        if b!=y:
            require(y==x and b[1]=="MORPH" and y[1]=="BPE" and a in changes,a+" BPE yolu")
            parts["changed"].add(a)
        for k in ARMS:
            docs[r["panel"]+"_full",r["document"],k][r[k+"_state"]]+=1
            if r["panel"]=="P225":
                docs["P225_root",r["document"],k][r[k+"_root"]]+=1
        for name in ("all",r["panel"],"restored" if r["previous"]=="lost" else r["previous"]):
            parts[name].add(a)
        if b[0]=="correct":
            parts["protected"].add(a)
        if a in cases:
            parts["vn"].add(a)
            parts[cases[a]].add(a)
            if cases[a]!="dative":
                parts["controls"].add(a)
        else:
            parts["outside"].add(a)
        if r["subset"]:
            panel=ref.pop(a)
            candidate=choices.pop(a)
            parts["panel"].add(a)
            parts[r["subset"]].add(a)
            require(panel["subset"]==r["subset"],a+" panel")
            if panel["historical_hit"]=="True":
                paths={c["key"]:c["ids"] for c in candidate["candidates"]}
                require(panel["historical_ids"]==r["expected_ids"] and r["shadow_hit"]=="True"
                        and panel["historical_choice"]==r["shadow"]==r["reference"]
                        and json.loads(r["expected_ids"]) in paths[r["shadow"]],a+" P546 kimlikleri")
    parts["target"].add(ev["target"]["address"])
    require(not prev and not ref and not choices and len(seen)==28450 and parts["vn"]==cases.keys()
            and len(parts["protected"])==22021 and len(parts["panel"])==515
            and len(parts["blocked"])==17 and len(parts["gained"])==46 and len(parts["restored"])==42,
            "Kapsam ve koruma")
    for filename,key in TABLES.items():
        if key=="all":
            continue
        f=out/filename
        todo=parts[key].copy()
        for r in (records(f) if filename.endswith(".gz") else table(f)):
            todo.remove(r["address"])
            require(seen[r["address"]]==r,filename)
        require(not todo,filename+" eksik adres")
    target=seen[ev["target"]["address"]]
    require(all(target[k]==ev["target"][k] for k in ("p566_state","reason","raw","p566_ids","cohort")),
            "Hedef raporu")
    for name,arms in ev["counts"].items():
        for k,t in arms.items():
            addresses=parts[name]
            c=Counter(seen[a][k+"_state"] for a in addresses)
            require(len(addresses)==t["n"] and all(c[m]==t[m] for m in
                ("correct","wrong","unknown","bpe","split")),name+" "+k+" toplam")
            for field,group in (("retained","protected"),("gained_kept","gained"),("blocked_kept","blocked")):
                require(t[field]==sum(snapshot(seen[a],k)==snapshot(seen[a],"p565")
                    for a in addresses & parts[group]),name+" "+field)
            historical=addresses & (parts["original"]|parts["additional"])
            require(t["proposal"]==t["target"]==len(historical) and t["accepted"]==sum(
                    seen[a][k+"_ids"]==seen[a]["expected_ids"] and seen[a][k+"_state"]=="correct"
                    for a in historical),name+" panel")
    totals=defaultdict(Counter)
    for row in table(out/"belgeler.tsv"):
        key=row["dataset"],row["document"],row["arm"]
        c=docs.pop(key)
        require(sum(c.values())==int(row["n"]) and all(int(row[j])==c[j] for j in
                ("correct","wrong","unknown","bpe","split")),str(key))
        totals[key[0],key[2]].update(c)
    require(not docs,"Belge eksik")
    for name,arms in ev["levels"].items():
        for k,t in arms.items():
            c=totals[name,k]
            require(sum(c.values())==t["n"] and all(c[j]==t[j] for j in ("correct","wrong","bpe","unknown","split")),
                    name+" "+k)
    require((out/"SONUC.md").read_text("utf8")==report(obj),"Sonuç raporu")
