"""P442 sonuçlarını çözümleme veya deney tekrarı olmadan doğrula."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, RUN, PREV, LEDGER, PIN, A1, digest, focus, lines, read, require, subset
else:
    from hazirla import HERE, ROOT, RUN, PREV, LEDGER, PIN, A1, digest, focus, lines, read, require, subset


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P442" and rc["preparation"]==digest(HERE/"preparation.json")
            and rc["source_run"]==prep["source_run"]==RUN.name and rc["a1_contract_id"]==A1
            and digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and rc["agent_draft"] and
            not any(rc[k] for k in ("training_applied","calibration_applied","production_changed",
                                    "sealed_test_used","applied")),"Makbuz")
    require(set(rc["outputs"])=={"izler.jsonl","inceleme.tsv","oneriler.json","result.json","SONUC.md"},
            "Çıktılar")
    for folder,items in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(out,rc["outputs"])):
        for name,h in items.items():
            require(digest(folder/name)==h,name)
    result=read(out/"result.json")
    totals=result["totals"]
    rows=result["rows"]
    require(len(set(result["checks"]))==rc["checks"]==len(result["checks"]) and rc["checks"]>0
            and totals==rc["split_counts"] and totals["all"]==len(rows)==10,"Sayaçlar")
    by_sid,changes=focus()
    refs={v["address"]:v["gold_key"] for v in subset(LEDGER,by_sid)}
    base={tuple(v["addresses"]):v for v in read(RUN/"odak.json")["train"]}
    cards={r["address"]:r for r in read(HERE/"baglam_notlari.json")["items"]}
    require({tuple(r["addresses"]) for r in rows}==set(by_sid.values()),"Odak adresleri")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table=list(csv.reader(f,delimiter="\t"))
    require(len(table)==11 and all(len(v)==18 for v in table),"Tablo")
    proposals=read(out/"oneriler.json")
    require(proposals["agent_draft"] and not proposals["applied"] and not proposals["automatic_acceptance"]
            and proposals["items"]==[r for r in rows if tuple(r["addresses"]) in changes],"Öneriler")
    for r,inp,t,v in zip(rows,read(HERE/"girdiler.json"),lines(out/"izler.jsonl"),table[1:],strict=True):
        ids=tuple(r["addresses"])
        prior=base[ids]
        source=[refs[k] for k in ids]
        require(r["addresses"]==inp["addresses"]==t["addresses"]==v[:2]
                and t["signature"]==prior["signature"]==inp["signature"]
                and r["reference"]==source==prior["source"] and r["note"]==cards[ids[1]]
                and r["group"]==("review" if ids in changes else "control")
                and r["p441"]==prior["modes"]["form"] and (source in r["p441"])==(ids not in changes),ids)
        trace=t["trace"]
        require(not trace["applied"] and not r["applied"] and trace["modes"]==r["modes"],"İz")
        keys={a["index"]:set(a["keys"]) for a in t["window"]}
        owners=keys[inp["i"]]
        heads=keys[inp["j"]]
        require(source[0] in owners and source[1] in heads
                and all(l in owners and h in heads for l,h in prior["modes"]["base"]),ids)
        nouns={k for k in heads if json.loads(k)[-1]=="NOUN"}
        require(nouns=={a["key"] for a in trace["heads"]},"Ad yolları")
        expected={k for k in nouns if json.loads(k)[2] and json.loads(k)[2][-1][0]==r["note"]["case"]}
        require(sorted(expected)==r["case_candidates"] and r["source_case_match"]==(source[1] in expected),
                "Hâl karşılaştırması")
        choices=r["modes"]["person"]
        require(all(a in owners and b in nouns for a,b in choices) and
                r["p441_match"]==(choices==r["p441"]) and
                r["joint"]==[p for p in choices if p[1] in expected],"Aynı adayda kesişim")
        sizes=[len(nouns),len(expected),len(choices),len(r["joint"])]
        require([int(n) for n in v[5:9]]==sizes==list(r["counts"].values()),"Tablo sayıları")
        last=set()
        for m in ("direct","modifier","compound","person"):
            pairs=set(map(tuple,r["modes"][m]))
            require(last<=pairs and len(pairs)==len(r["modes"][m]),m)
            last=pairs
    for name,s in totals["modes"].items():
        opts=[r["joint"] if name=="joint" else r["modes"][name] for r in rows]
        require(s["one"]==sum(len(o)==1 for o in opts) and s["many"]==sum(len(o)>1 for o in opts)
                and s["held"]==sum(not o for o in opts)
                and s["preserved"]==sum(r["group"]=="control" and r["reference"] in o for r,o in zip(rows,opts))
                and s["conflicts"]==sum(r["group"]=="review" and bool(o) and r["reference"] not in o
                                        for r,o in zip(rows,opts)),name)
    print("P442 makbuzu, kaynaklar, on bağlantı ve beş öneri kaydı doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
