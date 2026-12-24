"""Tamamlanan P498 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p498_eylem_adi_ve_bas.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, PANEL, SOURCES, REFERENCE, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P498" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"baglar.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","baglar.jsonl","dallar.tsv","adresler.tsv","uyarilar.tsv","kesisimler.tsv","bag_kontrol.tsv","koruma.tsv","okumalar.tsv","ciftler.tsv","k08.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    records=list(lines(out/"izler.jsonl"))
    links=list(lines(out/"baglar.jsonl"))
    require(len(records)==totals["inputs"]==393 and len(links)==totals["links"]==3532
            and not cmp["applied"] and not ctrl["applied"],"Kapsam")
    anchors={v["anchor"] for v in records}
    require(anchors=={k for vs in goal["anchors"].values() for k in vs} and len(anchors)==totals["anchors"]==310
            and len(set(goal["excluded"]))==55 and ctrl["excluded"]==goal["excluded"]
            and not anchors.intersection(goal["excluded"]),"Adresler")
    require(Counter(r["split"] for r in records)=={"TRAIN":385,"CALIB":8}
            and len({r["anchor"] for r in records if r["split"]=="CALIB"})==4,"Bölümler")
    groups={}
    for r in records:
        pos=r["position"]
        groups.setdefault((r["split"],pos),[]).append(r)
        require(not r["applied"] and r["anchor"] in goal["anchors"][str(r["package"])]
                and pos not in goal["excluded"] and set(r["paths"])<=set(r["keys"]),pos)
        available=set()
        for e in r["evidence"]:
            code=e["code"]
            given=set(r["branches"][code])
            missing=set(e["missing"])
            bad=set(e["mismatch"])
            good=set(e["valid"])
            require(code in goal["branches"] and len(given)==e["offered"] and missing==given-set(r["keys"])
                    and bad|good==given-missing and not bad&good,pos)
            available.update(good)
        if "detail" in r:
            available.update(r["detail"]["plain"])
        require(r["paths"]==([] if r["state"]=="incele" else sorted(available)),pos)
    entries=result["rows"]
    require(len(entries)==len(groups)==totals["targets"] and len({(v["split"],v["position"]) for v in entries})==len(groups),
            "Tekil ölçümler")
    old={v["position"]:v for v in lines(PANEL/"izler.jsonl")}
    require(len(old)==totals["current"]==5966 and totals["offered"]==293
            and sum(bool(v["modes"]["context"])for v in old.values())==293,"P496")
    for v in entries:
        pos=v["position"]
        rs=groups[v["split"],pos]
        active=[set(r["paths"]) for r in rs if r["paths"]]
        match=old.get(pos)
        same=bool(v["split"]=="TRAIN" and match and all(r["raw"]==match["raw"] for r in rs))
        require(v["same"]==same and v["p496"]==(match["modes"]["context"] if same else [])
                and len(active)==v["active"] and [r["package"] for r in rs]==v["packages"],pos)
        if v["state"] in ("yazım ayrışması","iz uyuşmazlığı") or not active:
            require(not v["paths"],pos)
        else:
            require(set(v["paths"])==set.intersection(*active),pos)
    train=[r for r in entries if r["split"]=="TRAIN"]
    require(totals["states"]==Counter(r["state"] for r in train) and totals["overlap"]==Counter(r["overlap"] for r in train)
            and totals["train"]==len(train) and totals["calib"]==len(entries)-len(train)
            and totals["single"]==sum(len(r["paths"])==1 for r in train)
            and totals["multiple"]==sum(len(r["paths"])>1 for r in train)
            and totals["active"]==totals["single"]+totals["multiple"]
            and totals["reviews"]==sum(r["state"] in ("incele","bağ yok") for r in records),"Kesişimler")
    require(len(cmp["branches"])==totals["branches"]==26 and
            {r["code"] for r in cmp["branches"]}==set(goal["branches"]),"Dal envanteri")
    require(len(cmp["pairs"])==len({tuple(r["positions"]) for r in links})==3532 and
            totals["link_status"]==Counter(r["status"] for r in cmp["pairs"])
            and totals["pair_count"]==sum(len(r["pairs"]) for r in links)
            and totals["rejected_pairs"]==sum(r["unmatched"] for r in links),"Bağ sayıları")
    for a,b in zip(links,cmp["pairs"]):
        require(not a["applied"] and [b["left"],b["right"]]==a["positions"]
                and set(map(tuple,a["plural"]))<=set(map(tuple,a["valid"]))<=set(map(tuple,a["pairs"]))
                and len(a["valid"])==b["valid"] and len(a["plural"])==b["plural"]
                and b["prior"]==b["valid"]+a["unmatched"],"Çift bütünlüğü")
    require(ctrl["rows"]==result["controls"] and totals["controls"]==Counter(r["group"] for r in ctrl["rows"])
            and totals["controls"]=={"çoklu":10,"açık ilişki":6,"varlık":60}
            and all(r["baseline"]==old[r["position"]]["modes"]["context"] for r in ctrl["rows"]),"Koruma")
    stats=totals["reading"]
    archive=read(RUN/"result.json")
    original=list(lines(RUN/"izler.jsonl"))
    refs=read(REFERENCE)["items"]
    detail={v["position"]:v for v in cmp["readings"]}
    require(set(detail)==set(refs)==set(goal["focus"]) and len(refs)==stats["focus"]==5
            and digest(out/"baglar.jsonl")==digest(RUN/"baglar.jsonl")
            and result["controls"]==archive["controls"] and len(original)==len(records),"Kontroller")
    prior={(v["split"],v["position"]):v for v in archive["rows"]}
    current={v["position"]:v for v in train}
    require(all(v==prior[v["split"],v["position"]] for v in entries if v["position"] not in refs)
            and stats["other_unchanged"]==343,"Hedef dışı değişim")
    alts={r["position"]:r["compound"]["ortak"] for r in lines(SOURCES[465]/"izler.jsonl") if r["position"] in refs}
    k08=[r for r in records if "K08.2" in r["branches"]]
    require(len(k08)==stats["traces"]==15 and len({r["position"] for r in k08})==stats["positions"]==14,"K08.2")
    for before,r in zip(original,records):
        if before["package"]!=465:
            require(r==before,"Değişen iz")
            continue
        pos=before["position"]
        require(all(before[k]==r[k] for k in ("package","position","anchor","split","keys","raw","role","links")),pos)
        d=r["detail"]
        m=detail[pos]
        ref=refs[pos]
        src=alts[pos]
        require(d["position"]==pos and d["anchor"]==src["anchor"] and not d["applied"]
                and d["scope_open"]==m["scope_open"]==src["scope_open"] and d["issues"]==m["issues"],pos)
        combos={(u["position"],k,u["anchor"],h) for u in src["alternatives"] for k in u["keys"] for h in u["heads"]}
        if d["issues"]:
            require(not r["paths"] and not d["pairs"] and r["state"]=="incele",pos)
        else:
            require({tuple(x[1:]) for x in d["pairs"]}==combos and set(r["paths"])==set(src["supported"])
                    and all((kind=="eş")==bool(owner!=pos) for kind,owner,k,a,h in d["pairs"]),pos)
        own={(k,h) for _,owner,k,_,h in d["pairs"] if owner==pos}
        common=set(current[pos]["paths"])
        def third(h):
            return any(t[0] in ("POSS_3_SING","POSS_3_PLUR") for t in json.loads(h)[2])
        modes={"birlikte":own,"kesisim":{(k,h) for k,h in own if k in common},
               "eylem":{(k,h) for k,h in own if k in d["verbal"]},
               "ucuncu":{(k,h) for k,h in own if third(h)}}
        match=ref["anchor"]==d["anchor"] and ref["anchor_raw"]==d["head"]
        for mode,ps in modes.items():
            require(m["scores"][mode]==dict(targets=len({a for a,b in ps}),heads=len({b for a,b in ps}),
                    pairs=len(ps),match=bool(match and (ref["source"],ref["anchor_source"]) in ps)),pos)
        require(m["not_shared"]==sorted({k for k,h in own}-common)
                and m["avoided"]==len({k for k,h in own})*len({h for k,h in own})-len(own)
                and m["source_after"]==(ref["source"] in common)
                and m["source_before"]==(ref["source"] in prior["TRAIN",pos]["paths"]),pos)
    for name,values in stats["modes"].items():
        require(all(v==sum(r["scores"][name][k] for r in detail.values()) for k,v in values.items()),name)
    require(stats["rows_with_peers"]==sum(len(r["detail"]["pairs"]) for r in records if "detail" in r)
            and stats["avoided"]==sum(r["avoided"] for r in detail.values())
            and stats["blocked"]==sum(bool(r["issues"])for r in detail.values())
            and stats["source_after"]==sum(r["source_after"]for r in detail.values())
            and stats["source_before"]==sum(r["source_before"]for r in detail.values())
            and stats["changed_links"]==sum(a!=b for a,b in zip(cmp["pairs"],archive["comparison"]["pairs"])),"Ölçüm")
    for f,n in (("okumalar.tsv",5),("k08.tsv",15),("ciftler.tsv",stats["rows_with_peers"]),("dallar.tsv",26),("adresler.tsv",len(entries)),("uyarilar.tsv",totals["reviews"]),
                ("kesisimler.tsv",len(cmp["overlaps"])),("bag_kontrol.tsv",3532),("koruma.tsv",76)):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P498 makbuzu, beş öbek, 15 iz, 26 dal ve 3.532 bağlantı doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
