"""P567, P563 ve P545 arşivlerinden bağımsız adres ve çıktı denetimi."""
import json
from collections import Counter,defaultdict
from experiments.p564_kabul_ve_ret.denetim import records
from .hazirla import BASE,P545,ARMS,RUN,COHORT,TABLES,FILES,A1,FLAGS,require,read,digest,stream,table
from .izler import closed
from .rapor import report

def hashes(out):
    return {f:digest(out/f) for f in FILES}

def audit(out,tag,cfg,checks):
    obj=read(out/"sonuclar.json")
    require(obj["phase"]=="P568" and obj["models"]==cfg["models"] and obj["preparation"]==tag
        and obj["a1_contract_id"]==A1 and obj["source_run"]==RUN.name
        and all(obj[k]==v for k,v in FLAGS.items()),"P568 kaydı")
    ev=obj["evaluation"]
    passed=read(out/"kontroller.json")["checks"]
    require(len(passed)==len(set(passed))==checks,"Ön sınamalar")
    meta=closed(out,tag)
    slots=0
    spans={}
    for line in stream(out/"izler.jsonl.gz"):
        slots+=len(line["trace"])
        for t in line["trace"].values():
            if t["before"]!=t["route"]:
                require(t["before"]=="BPE" and t["route"]=="MORPH","P566 yoluna dönüş")
            addr=f"{line['panel']}/{line['sentence']}/{t['start']}:{t['end']}"
            require(addr not in spans,"Tekil karar")
            spans[addr]=t
    require(slots==meta["slots"],"İz sayısı")
    prev={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    cases={r["address"]:r["review_group"] for r in table(COHORT)}
    ref={r["address"]:r for r in table(BASE/"panel_515.tsv")}
    choices=read(P545)
    seen={}
    docs=defaultdict(Counter)
    parts=defaultdict(set)
    def snapshot(r,k):
        return tuple(r[k+"_"+x] for x in ("state","route","ids","root"))
    for r in records(out/"kararlar.tsv.gz"):
        a=r["address"]
        pr=prev.pop(a)
        require(a not in seen and all(r[k]==pr[k] for k in ("raw","subset","document","panel","a1",
            "reference","p185","expected_ids","previous","shadow_hit","shadow","alt","alternative","alt_ids"))
            and r["review_group"]==cases.get(a,""),a+" kaynak")
        seen[a]=r
        b=snapshot(r,"p566")
        old=snapshot(r,"p567")
        y=snapshot(r,"p568")
        require(all(snapshot(r,k)==snapshot(pr,k) for k in ("P185","p566","p567")) and
                (r["changed"]=="True")==(old!=y),a+" taban")
        d=spans.get(a)
        if d:
            require(d["reason"]==r["reason"] and d["prior_reason"]==pr["reason"] and
                    (d["before"],d["route"])==(old[1],y[1]),a+" iz")
        if old!=y:
            require(d and y==b and old[1]=="BPE" and y[1]=="MORPH" and
                    a in cases and cases[a] in ("engel","kayıp"),a+" kayıt dışı değişim")
            parts["changed"].add(a)
        if old[0]=="correct":
            parts["current"].add(a)
        if r["label_note"]:
            require(a in cases and r["pattern"],a+" etiket inceleme kapsamı")
            parts["review"].add(a)
        if r["contrast"]=="True":
            parts["conflicts"].add(a)
        for k in ARMS:
            docs[r["panel"]+"_full",r["document"],k][r[k+"_state"]]+=1
            if r["panel"]=="P225":
                docs["P225_root",r["document"],k][r[k+"_root"]]+=1
        for name in ("all",r["panel"],"restored" if r["previous"]=="lost" else r["previous"]):
            parts[name].add(a)
        if b[0]=="correct":
            parts["protected"].add(a)
        if a in cases:
            parts["focus"].add(a)
            parts[cases[a]].add(a)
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
    require(not prev and not ref and not choices and len(seen)==28450 and parts["focus"]==cases.keys()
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
    phrases=defaultdict(list)
    for a in parts["review"]:
        phrases[seen[a]["pattern"]].append(seen[a])
    require(len(phrases)==len(ev["review"]),"Etiket aileleri")
    for result in ev["review"]:
        lst=phrases.pop(result["phrase"])
        refs=sorted({r["reference"] for r in lst})
        require(len(lst)==result["positions"] and result["labels"]==refs and
                result["different"]==(len(refs)>1) and all((r["address"] in parts["conflicts"])==
                result["different"] for r in lst),"Etiket farkı")
    require(len(parts["current"])==22012 and not parts["outside"] & parts["changed"] and
        not parts["kontrol"] & parts["changed"] and len(parts["focus"])==27,"Kapsam sınırı")
    for name,arms in ev["counts"].items():
        for k,t in arms.items():
            addresses=parts[name]
            c=Counter(seen[a][k+"_state"] for a in addresses)
            require(len(addresses)==t["n"] and all(c[m]==t[m] for m in
                ("correct","wrong","unknown","bpe","split")),name+" "+k+" toplam")
            require(t["fixed"]==sum(seen[a]["p566_state"]=="wrong" and seen[a][k+"_state"]=="bpe"
                for a in addresses) and t["lost"]==sum(seen[a]["p566_state"]=="correct" and
                seen[a][k+"_state"]!="correct" for a in addresses),name+" engel ve kayıp")
            require(t["same567"]==sum(snapshot(seen[a],k)==snapshot(seen[a],"p567") for a in addresses)
                and t["reopened"]==sum(seen[a]["p567_state"]=="bpe" and seen[a][k+"_state"]=="wrong"
                for a in addresses),name+" P567 karşılaştırması")
            for field,group in (("retained","protected"),("gained_kept","gained"),("blocked_kept","blocked")):
                require(t[field]==sum(snapshot(seen[a],k)==snapshot(seen[a],"p566")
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
