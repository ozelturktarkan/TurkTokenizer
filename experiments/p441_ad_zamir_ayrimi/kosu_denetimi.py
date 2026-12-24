"""P441 çıktı denetimi. Karar modülünü ve çözümleyiciyi çalıştırmaz."""
from collections import Counter
import csv
import json
if __package__:
    from .hazirla import ROOT,HERE,PREV,RUN,LEDGER,PIN,A1,digest,read,lines,require
else:
    from hazirla import ROOT,HERE,PREV,RUN,LEDGER,PIN,A1,digest,read,lines,require

MODES=("base","agreement","form","cautious")


def verify_edge(trace,baseline):
    def pairs(seq):
        s=set(map(tuple,seq))
        require(len(s)==len(seq),"Tekrarlı çift")
        return s
    old=pairs(baseline["after"])
    opts=[pairs(trace["modes"][m]) for m in MODES]
    require(not trace["applied"] and trace["gate"]==baseline["gate"] and
            opts[0]==old and opts[0]>=opts[1]>=opts[2]>=opts[3],"Alt küme zinciri")
    rivals=pairs(trace["rivals"])
    matches=pairs(trace["personal_pairs"])
    special=pairs(trace["special"])
    require(old-opts[3]==rivals and special<=rivals and matches<=opts[3],"Aday ayrımı")
    require(opts[1]==(old-rivals if matches else old) and opts[2]==opts[1]-special,"Kol ayrımı")
    if not rivals:
        return
    require(trace["gate"]=="hypothesis" and trace["pronouns"],"Kapsam değişti")
    for left,right in rivals:
        _,a,seq,b=json.loads(left)
        require(a==b=="NOUN" and seq[-1][0]=="CASE_GEN" and
                any(k in ("POSS_3_SING","POSS_3_PLUR") for k,_ in json.loads(right)[2]),"Rakip türü")
    for left,right in special:
        require(trace["licenses"].get(left) and
                any(json.loads(owner)[0].casefold()==json.loads(left)[0].casefold()
                    for owner in trace["pronouns"]),"Özel ilgi kanıtı")


def audit(out):
    prep=read(HERE/"preparation.json")
    rc=read(out/"receipt.json")
    require(rc["phase"]=="P441" and rc["preparation"]==digest(HERE/"preparation.json") and
            digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and rc["source_run"]==RUN.name and
            rc["a1_contract_id"]==A1 and not any(rc[k] for k in
            ("training_applied","calibration_applied","applied","production_changed","sealed_test_used")),"Makbuz")
    for key in ("package","sources"):
        for name,h in prep[key].items():
            require(digest(ROOT/name)==h,name)
    require(set(rc["outputs"])=={"train.jsonl","tasarim.jsonl","inceleme.tsv","odak.json",
                                "result.json","SONUC.md"},"Çıktı dosyaları")
    for name,h in rc["outputs"].items():
        require(digest(out/name)==h,name)
    result=read(out/"result.json")
    totals=result["totals"]
    focus=read(out/"odak.json")
    require(rc["split_counts"]==totals and len(result["checks"])==rc["checks"],"Sınama sayısı")
    train=list(lines(out/"train.jsonl"))
    targets={tuple(x["addresses"]) for x in read(PREV/"kosu_incelemesi.json")["owner_review"]["rows"]}
    ids={a for x in train if x["gate"] in {"supported","hypothesis"} for a in x["addresses"]}
    refs={x["address"]:x for x in lines(LEDGER) if x["address"] in ids}
    counts={m:Counter() for m in MODES}
    for r,b in zip(train,lines(RUN/"train.jsonl"),strict=True):
        require(all(r[k]==b[k] for k in ("addresses","signature","slot","raw")),"Konumlar")
        verify_edge(r,b)
        if not b["live"]:
            continue
        inside=tuple(r["addresses"]) in targets
        src=[refs[a] for a in r["addresses"]]
        comparable=all(x["status"] in ("unique","multiple") for x in src)
        ref=[x["gold_key"] for x in src]
        for m,seq in r["modes"].items():
            c=counts[m]
            c["kept"]+=comparable and ref in seq
            c["focus_kept"]+=inside and comparable and ref in seq
            c["loss"]+=comparable and ref in b["after"] and ref not in seq
            c["held"]+=len(b["after"])-len(seq)
            c["deferred"]+=bool(b["after"]) and not seq
            c["focus_deferred"]+=inside and bool(b["after"]) and not seq
            c["changed"]+=b["after"]!=seq
            c["single"]+=len(seq)==1
            c["multiple"]+=len(seq)>1
    require(len(train)==totals["all"]==18376 and totals["live"]==3532 and totals["focus"]==23,"Kapsam")
    require({tuple(x["addresses"]) for x in focus["train"]}==targets and len(focus["train"])==23,"23 kayıt")
    for m,c in counts.items():
        require(all(result["train"][m][k]==v for k,v in c.items()) and
                c["kept"]+c["loss"]==2779 and c["single"]+c["multiple"]+c["deferred"]==3532,m)
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table=list(csv.DictReader(f,delimiter="\t"))
    require(len(table)==3532 and sum(int(r["Odak"]) for r in table)==23 and all(
            sum(r["kaynak_"+m]=="1" for r in table)==counts[m]["kept"] for m in MODES),"Tablo")
    previous={r["case"]:r["edges"] for r in lines(RUN/"onceki.jsonl")}
    for r in lines(RUN/"tasarim.jsonl"):
        previous[r["id"]]=[dict(r["edge"],i=0,j=1)] if r["edge"] else []
    records=list(lines(out/"tasarim.jsonl"))
    require(len(records)==len(previous)==109 and set(previous)=={r["case"] for r in records},"Tasarım kimlikleri")
    for r in records:
        for e,b in zip(r["edges"],previous[r["case"]],strict=True):
            require(e["slot"]==[b["i"],b["j"]],r["case"])
            verify_edge(e,b)
    checks=focus["design"]
    require(len(checks)==110 and sum(r["positive"] for r in checks)==45
            and [r for r in checks if r["focus"]]==result["risks"] and len(result["risks"])==9,"Tasarım")
    for m in MODES:
        s=result["design"][m]
        require(s["positive"]==sum(x["scores"][m] for x in checks if x["positive"])
                and s["risk"]==sum(x["sizes"][m]>0 for x in checks if not x["positive"])
                and s["risk"]+s["deferred"]==9,"Olumlu ve olumsuz beklentiler")
    print("P441 makbuzu, aday çiftleri ve sayımlar doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
