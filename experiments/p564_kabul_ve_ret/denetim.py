"""Sonuç dosyalarındaki adres, geçiş ve koruma sayılarının bağımsız denetimi."""
import csv
import gzip
from collections import Counter,defaultdict
from experiments.p543_kontrollu_a3.dosya import stream
from .hazirla import ARMS,MODES,FILES,FOCUS,FLAGS,RUN,require,table,digest,read
from .izler import closed
from .rapor import report

def hashes(out):
    return {name:digest(out/name) for name in FILES}

def records(f):
    with gzip.open(f,"rt",encoding="utf-8-sig",newline="") as fp:
        yield from csv.DictReader(fp,delimiter="\t")

def audit(out,tag,cfg,checks):
    result=read(out/"sonuclar.json")
    require(result["preparation"]==tag and result["models"]==cfg["models"] and
            all(result[k]==v for k,v in FLAGS.items()),"Sonuç kimliği")
    passed=read(out/"kontroller.json")["checks"]
    require(len(passed)==len(set(passed))==checks,"Sınamalar")
    meta=closed(out,tag)
    require(sum(len(x["actions"]) for x in stream(out/"izler.jsonl.gz"))==meta["slots"],"İz sayısı")
    ev=result["evaluation"]
    baseline={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    panel={r["address"]:r for r in table(RUN/"panel_515.tsv")}
    source={r["address"] for r in table(FOCUS)}
    counts=defaultdict(Counter)
    docs=defaultdict(Counter)
    seen={}
    scopes=defaultdict(set)
    for r in records(out/"kararlar.tsv.gz"):
        a=r["address"]
        ref=baseline.pop(a)
        require(a not in seen and all(r[j]==ref[j] for j in ("raw","panel","document","a1","reference",
                "P185_ids","P185_state","P185_route","A_state","B_state")) and r["p185"]==ref["P185_choice"],a)
        seen[a]=r
        x=r["P185_state"]
        keys=["all",r["panel"],"focus" if a in source else "outside"]
        if x=="correct":
            keys.append("protected")
            if ref["A_state"]==ref["B_state"]=="bpe":
                keys.append("shared")
        if a in source:
            if x=="wrong":
                label="veto"
            elif "correct" in (ref["A_state"],ref["B_state"]):
                label="opportunity"
            elif "unknown" in (ref["A_state"],ref["B_state"]):
                label="unknown"
            else:
                label=ref["a1"]
            require(r["group"]==label,a+" inceleme")
            keys.append(label)
        if a in panel:
            require(r["subset"]==panel[a]["subset"] and r["expected_ids"]==panel[a]["historical_ids"],a+" panel")
            keys.extend(["panel",r["subset"]])
        require(bool(r["group"])==(a in source) and bool(r["subset"])==(a in panel)
                and (r["shared"]=="True")==("shared" in keys),a+" gruplar")
        diff=any(r[k+"_route"]!=r["P185_route"] or r[k+"_ids"]!=r["P185_ids"] for k in MODES)
        require((r["changed"]=="True")==diff,a+" değişim")
        if diff:
            scopes["changed"].add(a)
        for name in keys:
            scopes[name].add(a)
        for k in ARMS:
            y=r[k+"_state"]
            ids=r[k+"_ids"]
            if r["P185_route"]=="MORPH" and r[k+"_route"]=="BPE":
                require(ids==ref["A_ids"]==ref["B_ids"] and ref["A_route"]==ref["B_route"]=="BPE",a+" BPE")
            if r["P185_route"]=="BPE" and r[k+"_route"]=="MORPH":
                require(ids==ref["P185_chosen_ids"] and any(ids==ref[j+"_ids"] and
                        ref[j+"_route"]=="MORPH" for j in ("A","B")),a+" P185 yolu")
            if r[k+"_route"]==r["P185_route"]=="MORPH":
                require(ids==ref["P185_ids"] and y==x,a+" değişmeyen kabul")
            for name in keys:
                c=counts[name,k]
                c["n"]+=1
                c[y]+=1
                c["gained"]+=int(y=="correct" and x!="correct")
                c["lost"]+=int(y!="correct" and x=="correct")
                c["retained"]+=int(y==x=="correct" and ids==ref["P185_ids"])
                c["blocked"]+=int(x=="wrong" and y=="bpe")
                c["added_wrong"]+=int(x!="wrong" and y=="wrong")
                c["added_unknown"]+=int(x!="unknown" and y=="unknown")
                c["correct_rejected"]+=int(r[k+"_right_bpe"]=="True")
                if a in panel and panel[a]["historical_hit"]=="True":
                    c["target"]+=1
                    c["same"]+=int(y=="correct" and ids==panel[a]["historical_ids"])
                    c["shadow"]+=int(r["shadow_hit"]=="True")
            docs[r["panel"]+"_full",r["document"],k][y]+=1
            if r["panel"]=="P225":
                docs["P225_root",r["document"],k][r[k+"_root"]]+=1
    require(len(seen)==28450 and not baseline and len(scopes["changed"])==ev["changed"],"28.450 adres")
    limits=Counter(seen[a]["opportunity_path"] for a in scopes["opportunity"])
    require(sum(limits.values())==66 and limits==Counter(ev["limits"]),"Fırsatlarda yol ayrımı")
    require(scopes["focus"]==source and scopes["panel"]==panel.keys() and
            len(source & panel.keys())==30 and len(scopes["shared"])==4218 and
            len(scopes["protected"])==21975,"Hedefler")
    for name,arms in ev["counts"].items():
        for k,t in arms.items():
            require(all(counts[name,k][j]==v for j,v in t.items()),name+" "+k)
    for filename,group in (("koruma_21975.tsv.gz","protected"),("ortak_ret_4218.tsv.gz","shared"),
            ("panel_515.tsv","panel"),("bes_ek.tsv","additional"),("inceleme_258.tsv","focus"),
            ("degisenler.tsv","changed")):
        f=out/filename
        pending=scopes[group].copy()
        for r in (records(f) if filename.endswith(".gz") else table(f)):
            pending.remove(r["address"])
            require(seen[r["address"]]==r,filename)
        require(not pending,filename+" eksik adres")
    totals=defaultdict(Counter)
    for w in table(out/"belgeler.tsv"):
        key=w["dataset"],w["document"],w["arm"]
        c=docs.pop(key)
        require(sum(c.values())==int(w["n"]) and all(c[j]==int(w[j]) for j in
                 ("correct","wrong","bpe","unknown","split")),str(key))
        totals[key[0],key[2]].update(c)
    require(not docs,"Eksik belge")
    for name,arms in ev["levels"].items():
        for k,t in arms.items():
            c=totals[name,k]
            require(t["n"]==sum(c.values()) and all(t[j]==c[j] for j in
                     ("correct","wrong","bpe","unknown","split")),name+" toplam")
    require((out/"SONUC.md").read_text("utf8")==report(result),"Rapor")
