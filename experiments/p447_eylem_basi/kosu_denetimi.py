"""Yalnız tamamlanmış P447 kayıtlarını karşılaştırır. Deneyi tekrarlamaz."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P447" and rc["preparation"]==digest(HERE/"preparation.json")
            and rc["source_run"]==prep["source_run"]==RUN.name and rc["a1_contract_id"]==A1
            and digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and rc["agent_draft"] and
            not any(rc[k] for k in ("training_applied","calibration_applied","production_changed",
                                    "sealed_test_used","applied")),"Makbuz")
    require(set(rc["outputs"])=={"izler.jsonl","inceleme.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"},
            "Çıktı kümesi")
    for folder,items in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(out,rc["outputs"])):
        for name,h in items.items():
            require(digest(folder/name)==h,name)
    result=read(out/"result.json")
    totals=result["totals"]
    rows=result["rows"]
    require(len(set(result["checks"]))==rc["checks"]==len(result["checks"]) and rc["checks"]>0
            and totals==rc["split_counts"] and len(rows)==45 and not result["applied"],"Sayaçlar")
    notes=read(HERE/"beklentiler.json")["items"]
    comp=read(out/"karsilastirma.json")
    require(comp["rows"]==rows and not comp["applied"] and {r["id"] for r in rows}==set(notes),"Sonuç")
    modes=("first","next","rank","joint")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        tab=list(csv.reader(f,delimiter="\t"))
    require(len(tab)==181 and all(len(v)==19 for v in tab),"45 × 4")
    index={(r[0],r[8]):r for r in tab[1:]}
    require(len(index)==180,"Tekil tablo")
    original={x["sid"]:x for x in lines(RUN/"izler.jsonl")}
    data=read(HERE/"girdiler.json")
    records=list(lines(out/"izler.jsonl"))
    require(len(records)==len(data)==39 and {x["sid"] for x in records}==set(data),"Cümleler")
    traces={}
    all_units={u["address"]:u for x in records for u in x["units"]}
    for x in records:
        sid=x["sid"]
        units=x["units"]
        if sid in original:
            old=original[sid]
            require(units==old["units"] and len(x["traces"])==len(old["traces"]),sid)
            for a,b in zip(old["traces"],x["traces"],strict=True):
                require(a["index"]==b["index"] and a["event"]==b["event"] and
                        a["modes"]["context"]==b["modes"]["first"],sid)
        else:
            for i,(a,b) in enumerate(zip(data[sid]["tokens"],units,strict=True)):
                require(a["raw"]==b["raw"] and a["state"]==b["state"] and b["address"]==f"{sid}/{i}"
                        and len(b["keys"])==(a["count"] or 0),sid)
        for t in x["traces"]:
            u=units[t["index"]]
            addr=u["address"]
            require(addr not in traces and set(t["modes"])==set(modes) and not t["applied"],sid)
            traces[addr]=t
            if t["later"]:
                start=next(i for i,z in enumerate(units) if z["address"]==t["event"])
                for later in t["later"]:
                    k=later["index"]
                    require(t["index"]<start<k<=start+4 and units[k]["address"]==later["head"]
                            and later["keys"] and set(later["keys"])<=set(units[k]["keys"])
                            and all(z["state"]=="word" and z["keys"] for z in units[start:k+1]),addr)
            for w in t["witness"]:
                require(w["keys"] and set(w["keys"])<=set(all_units[w["address"]]["keys"]),addr)
            for m,s in t["modes"].items():
                keys=set(u["keys"])
                link=s["linked"]
                require(not s["applied"] and set(s["compatible"])<=set(s["kept"])<=keys
                        and set(s["branches"])<={"K15.2","K15.3"},addr)
                if not link:
                    require(not s["compatible"] and set(s["kept"])==keys,addr)
                else:
                    require(s["compatible"] and link!=addr and link in all_units and all_units[link]["keys"]
                            and (link==t["modes"]["first"]["linked"] or link.split("/")[0]==sid),addr)
                if m=="joint" and s!=t["modes"]["rank"]:
                    require(s["reason"]=="equ_only" and not link and t["modes"]["rank"]["kind"]=="noun",addr)
                if m=="rank" and s!=t["modes"]["first"]:
                    require(t["competing"] and (s["reason"]=="terminal_mood" or
                            t["witness"] and link==t["later"][0]["head"]),addr)
    for r in rows:
        code=r["id"]
        q=notes[code]
        addr=q["position"]
        t=traces.get(addr)
        require(q==r["question"] and not r["applied"] and (t or q["group"]=="mood"),code)
        if q["group"]=="mood":
            require(q["head_source"] in all_units[q["anchor"]]["keys"] and
                    q["task"] in {e[0] for e in json.loads(q["head_source"])[2]},code)
        for m in modes:
            s=r["modes"][m]
            v=index[code,m]
            require(v[2]==addr and v[9]==(s["linked"] or "") and int(v[13])==s["ok"]
                    and int(v[17])==len(s["kept"]),code)
            if t:
                require(all(s[k]==t["modes"][m][k] for k in ("linked","kind","branches","kept","compatible")),code)
            src=q["source"]
            require(s["source_kept"]==((src in s["kept"]) if src in all_units[addr]["keys"] else None),code)
            group=q["group"]
            if group in ("miss","keep"):
                role="noun" if q["task"]=="noun" else "action"
                ok=s["linked"]==q["anchor"] and s["kind"]==role and q["expected"] in s["compatible"]
                require(s["correct"]==ok,code)
            elif group=="special":
                ok=q["expected"] in s["kept"] and (s["linked"] is None if q["task"]=="predicative"
                    else s["linked"]==q["anchor"] and s["kind"]=="noun")
            elif group=="extra":
                ok=s["linked"] is None and s["source_kept"] is True
            else:
                ok=s["linked"]==q["anchor"] and s["kind"]=="action" and "K15.2" in s["branches"]
            require(s["ok"]==ok,code)
    for m in modes:
        stats=totals["modes"][m]
        for g,n in prep["inventory"]["groups"].items():
            batch=[r["modes"][m] for r in rows if r["question"]["group"]==g]
            sub=stats["groups"][g]
            require(n==sub["n"]==len(batch) and sub["ok"]==sum(s["ok"] for s in batch)
                    and sub["source_kept"]==sum(s["source_kept"] is True for s in batch),g)
        require(stats["n"]==36 and stats["direct"]==34 and stats["distinct"]==33 and
                stats["correct"]==stats["groups"]["keep"]["ok"]+stats["groups"]["miss"]["ok"],m)
    require(totals["modes"]["first"]["correct"]==29 and
            totals["modes"]["first"]["groups"]["extra"]["ok"]==1,"P446")
    ctl=read(out/"kontroller.json")
    old=read(RUN/"kontroller.json")
    expected={(v["code"],tuple(v["pair"])) for v in old["rows"]}
    found={(v["code"],tuple(v["pair"])) for v in ctl["rows"]}
    require(expected==found and len(ctl["rows"])==len(found)==6 and not ctl["include_in_main"]
            and ctl["source_run"]==RUN.name and not ctl["applied"] and
            totals["controls"]==dict(n=6,kept=sum(r["kept"] for r in ctl["rows"])),"Ayrı kontroller")
    print("P447 makbuzu, 36 ana konum, üç ek biçim, altı kip kontrolü, 180 satır ve altı ayrı çift doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
