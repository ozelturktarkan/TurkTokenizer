"""P430'un penceresi, P431 karşı kanıtları ve P432 inceleme kuyruğu."""
from collections import Counter
import csv
import json
from experiments.p424_train_kapsam.tarama import load_cache
from experiments.p425_baglac_kapsami.incele import clean
from .kanit import MODES, alternatives, ending
from .hazirla import RUN,P431,P430,P429,REF,HERE,CONTROLS,read,require,lines


def save(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


def examine(r,b,cache,reserved):
    require(all(r[k]==b[k] for k in ("addresses","sid","signature","i","j","slot","document")),r["addresses"])
    words = b["words"]
    i,j,end = r["i"],r["j"],b["end"]
    require(i<j<=end<=j+5 and words[i]==r["owner"] and words[j]==r["head"],r["sid"])
    def keys(n):
        c = cache[words[n]]
        require(c["search_complete"] and c["candidate_keys"] and f"{r['sid']}/{n}" not in reserved,n)
        return c["candidate_keys"]
    require(all(a in keys(i) and v in keys(j) for a,v in r["pairs"]),r["sid"])
    e = b["evidence"]
    require(e["role"]==r["old_role"] and bool(e["frames"])==e["flags"]["PHRASE"],"P430")
    terminal = ending(words,end)
    proof = alternatives(r["pairs"],keys(i),[keys(n) for n in range(i+1,j)],
                         [keys(n) for n in range(j+1,end+1)],e["frames"],e["verbs"],terminal)
    result = {k:r[k] for k in ("addresses","i","j","sid","signature","slot","document","owner","head","old_role")}
    return dict(**result,prior=r["proof"]["review"],proof=proof,context=" ".join(words[i:end+1]),
                end=end,terminal=terminal,verbs=e["verbs"],applied=False)


def scan(out,tick):
    cache,_ = load_cache(read(REF)["inventory"],tick)
    controls = read(P431/"kontroller.json")
    groups = read(CONTROLS)["controls"]
    reserve = set(groups["spelling"]+groups["no_native_path"])
    require(groups==controls["inherited"]["reserved"] and len(reserve)==55,"Kontroller")
    comparison = [examine(r,b,cache,reserve) for r,b in
                  zip(controls["comparison"],read(P429)["targets"],strict=True)]
    save(out/"kontroller.json",dict(regression=comparison,inherited=read(RUN/"kontroller.json")))
    with (out/"baglar.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for n,(r,b,last) in enumerate(zip(lines(P431/"baglar.jsonl"),lines(P430),
                                          lines(RUN/"baglar.jsonl"),strict=True),1):
            record = examine(r,b,cache,reserve)
            require(last["addresses"]==record["addresses"] and last["context"]==record["context"],n)
            f.write(json.dumps(record,ensure_ascii=False,separators=(",",":"))+"\n")
            if n%1000==0 or n==3532:
                tick(f"TRAIN · {n}/3532 bağlantı")


def stats(batch):
    return dict(n=len(batch),unique=len({(r["signature"],*r["slot"]) for r in batch}),
                documents=len({r["document"] for r in batch}),contents=len({r["signature"] for r in batch}))


def summarize(out,checks):
    rows = list(lines(out/"baglar.jsonl"))
    ids = read(HERE/"adresler.json")
    primary = [r for r in rows if r["prior"]=="rival" and r["old_role"]=="modifier"]
    guard = [r for r in rows if r["prior"] in ("quantifier","outer_case","both")]
    regression = read(out/"kontroller.json")["regression"]
    groups = dict(all=rows,primary=primary,guard=guard,regression=regression)
    require(len(rows)==3532 and stats(primary)["unique"]==16,"Örnekler")
    require(all([r["addresses"] for r in groups[k]]==v for k,v in ids.items()),"Adresler")
    for r in rows+regression:
        proof = r["proof"]
        f = proof["flags"]
        require(not proof["selected"] and not r["applied"] and
                f["LOCAL"]==(f["ADJ_END"] or f["INF_END"] or f["WHOLE"]),r["addresses"])
    counts = {g:{m:stats([r for r in group if r["proof"]["flags"][m]]) for m in MODES}
              for g,group in groups.items()}
    save(out/"karsilastirma.json",dict(primary=primary,guard=guard,regression=regression))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t = csv.writer(f,delimiter="\t")
        t.writerow(["sol","baş","belge","imza","P430","P431","son",*MODES,"kesit"])
        for r in rows:
            t.writerow(list(map(clean,[*r["addresses"],r["document"],r["signature"],r["old_role"],
                         r["prior"],r["terminal"],*(r["proof"]["flags"][m] for m in MODES),r["context"]])))
    return dict(phase="P433",totals=stats(rows),primary=stats(primary),checks=checks,counts=counts,
                cases=primary,agent_draft=True,independent_evaluation=False,training_applied=False,
                applied=False,sealed_test_used=False)
