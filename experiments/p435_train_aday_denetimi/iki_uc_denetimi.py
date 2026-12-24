"""P435 koşu sonrası denetimi. Kayıtlı önerilerin ve referansların aynı aday çiftinde olup olmadığı."""
from collections import Counter
from hazirla import HERE, RUN, lines, read, digest, write, require


def main():
    run = HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text().strip()
    for base in (run,RUN):
        receipt=read(base/"receipt.json")
        for file in ("baglar.jsonl","kontroller.json"):
            require(digest(base/file)==receipt["outputs"][file],file)
    rows = []
    alerts = Counter()
    cases = Counter()
    unique = Counter()
    for a,b in zip(lines(RUN/"baglar.jsonl"),lines(run/"baglar.jsonl"),strict=True):
        require(a["addresses"]==b["addresses"] and a["signature"]==b["signature"] and
                a["slot"]==b["slot"] and a["alert"]==b["alert"],"Bağ")
        pairs = {tuple(pair) for pair in a["pairs"]}
        require(bool(pairs),"Boş çift kümesi")
        if len(pairs)==1:
            unique[b["compatibility"]]+=1
        l,r = b["left"],b["right"]
        if l["selector"] not in {"match","different"} or r["selector"] not in {"match","different"}:
            continue
        gold = (l["gold_key"],r["gold_key"])
        prediction = (l["proposal_key"],r["proposal_key"])
        require((gold in pairs)==(b["compatibility"]=="pair") and
                all(k in end["keys"] for end,k in zip([l,r],prediction)),"Aday")
        diff = [name for name,k,v in zip(("left","right"),gold,prediction) if k!=v]
        status = "same" if not diff else "different"
        membership = ("both" if prediction in pairs else "reference_only") if gold in pairs else (
            "proposal_only" if prediction in pairs else "neither")
        cases[status+"_"+membership]+=1
        alerts[status]+=int(a["alert"])
        rows.append(dict(addresses=b["addresses"],signature=b["signature"],slot=b["slot"],document=l["document"],
                         role=l["role"],alert=a["alert"],different=diff,context=b["context"],
                         pair_count=len(pairs),membership=membership,reference=gold,proposal=prediction))
    subset = [r for r in rows if r["different"]]
    def stats(batch):
        return dict(n=len(batch),unique=len({(r["signature"],*r["slot"]) for r in batch}),
            documents=len({r["document"] for r in batch}),roles=Counter(r["role"] for r in batch))
    data = dict(phase="P435",run=run.name,posthoc=True,training_applied=False,rerun=False,
                all_single_pair=unique,comparable=stats(rows),different=stats(subset),
                pairs=cases,alerts=alerts,rows=rows)
    file = HERE/"iki_uc.json"
    if file.exists():
        require(read(file)==data,"Mevcut çapraz döküm")
    else:
        write(file.name,data)
    print(data["comparable"],data["different"],cases,alerts)


if __name__=="__main__":
    main()
