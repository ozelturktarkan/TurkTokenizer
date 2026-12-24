"""Kayıt denetimi. Morfolojik çözümleyici ve karar modüllerini çağırmaz."""
from collections import Counter
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, PIN, RUN, FOCUS, A1, lines, read, digest, require
else:
    from hazirla import HERE, ROOT, PREV, PIN, RUN, FOCUS, A1, lines, read, digest, require


def check_edge(r,t):
    def pairs(lst):
        return set(map(tuple,lst))
    live = t["state"] in {"hypothesis","supported"} and r["gate"] in {"hypothesis","supported"}
    old = pairs(t["new"]) if live else set()
    new = pairs(r["after"])
    extra = pairs(r["added"])
    require(not r["applied"] and r["live"]==live and r["active"]==(live and t["active"])
            and pairs(r["base"])==old and old<=new and new-old==extra
            and len(new)==len(r["after"]) and len(extra)==len(r["added"]),"Önceki çiftler")
    if extra:
        require(r["active"] and "dis_hal_yok" in t["signals"]
                and extra<=pairs(t["before_person"])<=pairs(t["pairs"]),"Dal ve kapsam")
    owners={"ben":"POSS_1_SING","sen":"POSS_2_SING","biz":"POSS_1_PLUR","siz":"POSS_2_PLUR"}
    for left,right in extra:
        lemma,root,events,end=json.loads(left)
        _,start,tail,final=json.loads(right)
        person=owners.get(lemma.translate(str.maketrans("Iİ","ıi")).lower())
        require(person and root==end=="PRON" and [e[0] for e in events]==["CASE_GEN"]
                and start==final=="PROPN" and [e[0] for e in tail] in ([person],["NUMBER_PL",person]),
                "Özel ad ek çift koşulu")


def audit(out):
    path=HERE/"preparation.json"
    prep=read(path)
    rc=read(out/"receipt.json")
    require(digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and rc["phase"]=="P440"
            and rc["a1_contract_id"]==A1 and digest(path)==rc["preparation"]
            and rc["source_run"]==RUN.name and not any(rc[k] for k in ("applied","training_applied",
            "calibration_applied","production_changed","sealed_test_used")), "P440 makbuzu")
    for key in ("sources","package"):
        for name,h in prep[key].items():
            require(digest(ROOT/name)==h,name)
    require(set(rc["outputs"])=={"train.jsonl","onceki.jsonl","tasarim.jsonl","bes_bag.json",
                                "result.json","inceleme.tsv","SONUC.md"},"Dosya listesi")
    for name,h in rc["outputs"].items():
        require(digest(out/name)==h,name)
    result=read(out/"result.json")
    totals=Counter(result["totals"])
    require(rc["split_counts"]==result["totals"] and rc["checks"]==len(result["checks"]), "Sayaçlar")
    tally,states=Counter(),Counter()
    focus={}
    for old,r in zip(lines(RUN/"train.jsonl"),lines(out/"train.jsonl"),strict=True):
        require(all(r[k]==old[k] for k in ("addresses","signature","slot","raw")) and
                r["gate"]==old["trial"]["state"], "TRAIN adresi")
        check_edge(r,old["trial"])
        states[r["gate"]]+=1
        tally["all"]+=1
        tally["active"]+=r["active"]
        tally["live"]+=r["live"]
        tally["added"]+=len(r["added"])
        tally["changed"]+=bool(r["added"])
        if tuple(r["addresses"]) in FOCUS:
            focus[tuple(r["addresses"])]=r
    require(states==result["states"]==prep["inventory"]["states"] and
            all(totals[k]==n for k,n in tally.items()),"Bağ sayıları")
    require(totals["live"]==totals["present"]+totals["gap"]+totals["outside"]
            and totals["after"]==totals["base"]+totals["recovered"] and totals["lost"]==0
            and totals["prior_ten"]==10 and totals["prior_heads"]==22
            and totals["changed"]==len(result["changes"]), "Kaynak çiftleri")
    five=read(out/"bes_bag.json")
    require(five==result["focus"] and [tuple(x["addresses"]) for x in five]==list(FOCUS),"Beş kayıt")
    for x in five:
        require(all(x[k]==v for k,v in focus[tuple(x["addresses"])].items()), x["addresses"])
        for col,key in (("base","pre"),("after","post")):
            if x[key] is not None:
                require(x[key]==(x["source"] in x[col]),"Baş ve tamlayan")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        ts=list(csv.DictReader(f,delimiter="\t"))
    require(len(ts)==totals["live"] and sum(int(r["Eklendi"]) for r in ts)==totals["added"]
            and sum(r["Kaynak_sonra"]=="1" for r in ts)==totals["after"],"Tablo")
    n=0
    for r,old in zip(lines(out/"onceki.jsonl"),lines(RUN/"tasarim.jsonl"),strict=True):
        n+=1
        require(r["case"]==old["case"],"Eski tasarım")
        for e,o in zip(r["edges"],old["edges"],strict=True):
            require((e["i"],e["j"],e["gate"])==(o["i"],o["j"],o["gate"]) and not e["added"],r["case"])
            check_edge(e,o["trial"])
    require(n==44 and result["prior"]["expectations"]==45,"Eski ilişkiler")
    specs=read(HERE/"beklentiler.json")
    texts=read(HERE/"metinler.json")
    for r,s,d in zip(lines(out/"tasarim.jsonl"),specs,result["design"],strict=True):
        require(r["id"]==s["id"]==d["id"] and texts[r["id"]]==r["raw"] and
                s["positive"]==d["positive"] and s["kind"]==d["group"],s["id"])
        edge=r["edge"]
        if edge:
            check_edge(edge,edge["trial"])
        require(d["added"]==d["extra_risk"]+d["exact_added"]==(len(edge["added"]) if edge else 0),d["id"])
    require(len(result["design"])==65 and sum(x["positive"] for x in result["design"])==25
            and not result["overall"].get("lost",0), "Tasarım sayıları")
    print("P440 dosya, kapsam ve sayaç denetimi geçti.")


if __name__=="__main__":
    tag=(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()
    out=(HERE/"runs"/tag).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
