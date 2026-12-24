"""P439 koşu makbuzu ve bağımsız çıktı sayımı. Deney kodunu çağırmaz."""
from collections import Counter
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, A1, PIN, ARCH, digest, read, require, lines
else:
    from hazirla import HERE, ROOT, A1, PIN, ARCH, digest, read, require, lines


def inspect_trial(t):
    def pairs(k):
        return set(map(tuple,t[k]))
    require(not t["applied"] and pairs("old")<=pairs("new")<=pairs("pairs"), "Küme ilişkisi")
    if t["state"] not in ("supported","hypothesis"):
        require(not t["new"], "Kapalı bağ değişti")
    else:
        require(pairs("new")<=pairs("before_person")<=pairs("pairs"), "K04.2 öncesi adaylar")
    for g,h in pairs("new")-pairs("old"):
        gl,gr,ge,gf=json.loads(g)
        _,hr,he,hf=json.loads(h)
        people={"ben":"POSS_1_SING","sen":"POSS_2_SING","biz":"POSS_1_PLUR","siz":"POSS_2_PLUR"}
        own=people.get(gl.translate(str.maketrans("Iİ","ıi")).lower())
        require(t["active"] and "dis_hal_yok" in t["signals"] and gr==gf=="PRON" and
                [e[0] for e in ge]==["CASE_GEN"] and hr==hf=="NOUN" and own and
                [e[0] for e in he] in ([own],["NUMBER_PL",own]),"Ek çiftin kişi veya hâl koşulu")


def audit(out):
    tag=HERE/"preparation.json"
    prep=read(tag)
    receipt=read(out/"receipt.json")
    require(digest(ARCH/"receipt.json")==PIN and receipt["preparation"]==digest(tag)
            and receipt["phase"]=="P439" and receipt["a1_contract_id"]==A1
            and not any(receipt[k] for k in ("training_applied","calibration_applied","sealed_test_used",
                                           "production_changed","applied")),"Makbuz")
    for key in ("sources","package"):
        for f,h in prep[key].items():
            require(digest(ROOT/f)==h, f)
    require(set(receipt["outputs"])=={"tasarim.jsonl","train.jsonl","inceleme.tsv","karsilastirma.json",
                                    "result.json","SONUC.md"},"Çıktı listesi")
    for f,h in receipt["outputs"].items():
        require(digest(out/f)==h,f)
    result=read(out/"result.json")
    t=Counter(result["totals"])
    state=Counter()
    n=Counter()
    for r in lines(out/"train.jsonl"):
        trial=r["trial"]
        inspect_trial(trial)
        state[trial["state"]]+=1
        n["active"]+=trial["active"]
        n["changed"]+=trial["old"]!=trial["new"]
        n["added_pairs"]+=len(trial["new"])-len(trial["old"])
    require(state==prep["inventory"]["states"]==result["states"] and sum(state.values())==t["all"] and
            state["hypothesis"]+state["supported"]==t["open"] and all(n[k]==t[k] for k in n),"TRAIN")
    require(t["open"]==t["source_present"]+t["candidate_gap"]+t["unscored"]==t["same"]+t["changed"]
            and t["source_pair"]==t["lost_new"]+t["new_kept"]==t["lost_old"]+t["old_kept"]
            and t["new_kept"]==t["old_kept"]+t["recovered"] and t["regression"]==0
            and all(t["lost_"+v]==t["person_loss_"+v]+t["other_rule_loss"] for v in ("old","new"))
            and t["changed"]==t["recovered"]+t["other_change"]+t["unscored_change"]
            and t["active_source_present"]==sum(p.get("source",0) for p in result["people"].values())
            and t["added_pairs"]==sum(p.get("added_pairs",0) for p in result["people"].values()),"Sayımlar")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table=list(csv.DictReader(f,delimiter="\t"))
    require(len(table)==t["open"] and sum(r["Fark"]!="unchanged" for r in table)==t["changed"]
            and sum(r["Kaynak_sonra"]=="1" for r in table)==t["new_kept"], "TSV")
    checks=read(out/"karsilastirma.json")
    require(len(checks["changes"])==t["changed"] and checks["design"]==result["design"]
            and len(result["design"])==45 and receipt["checks"]==len(result["checks"])
            and receipt["split_counts"]==result["totals"],"Karşılaştırma")
    traces=list(lines(out/"tasarim.jsonl"))
    require(len(traces)==44 and sum(r["case"]=="C" for r in traces)==1,"Tasarım")
    for row in traces:
        for edge in row["edges"]:
            inspect_trial(edge["trial"])
    anchor,=[r for r in result["design"] if r["case"]=="C"]
    require(anchor["active"] and not anchor["old"] and anchor["text"]=="Benim suç duyurum.",
            "P421 C başlangıcı")
    print("P439 makbuzu ve sayaçlar doğrulandı.")


if __name__=="__main__":
    name=(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()
    out=(HERE/"runs"/name).resolve()
    require(out.parent==HERE/"runs","Koşu dizini")
    audit(out)
