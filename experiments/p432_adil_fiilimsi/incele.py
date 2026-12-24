"""P430 penceresinde sabit tamlayan anahtarları ile sonraki olası başları kaydet."""
from collections import Counter
import csv
import json
from experiments.p424_train_kapsam.tarama import load_cache
from experiments.p425_baglac_kapsami.incele import clean
from .kanit import observe, MODES
from .hazirla import RUN, P430, P429, REF, CONTROLS, HERE, read, require, lines


def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


def row(r,b,cache,reserved):
    require(all(b[k]==r[k] for k in ("addresses","signature","slot","j","i","sid","document")),r["sid"])
    j, end, words = r["j"],b["end"],b["words"]
    require(j<=end<=j+5 and r["head"]==words[j] and r["owner"]==words[r["i"]],r["sid"])
    def keys(n):
        entry = cache[words[n]]
        require(f"{r['sid']}/{n}" not in reserved and entry["search_complete"] and entry["candidate_keys"],n)
        return entry["candidate_keys"]
    e = b["evidence"]
    require(set(e["pronouns"])<=set(keys(j)) and
            all(a in keys(r["i"]) and k in keys(j) for a,k in r["pairs"]),r["addresses"])
    following = [keys(n) for n in range(j+1,end+1)]
    x = observe(r["pairs"],e["pronouns"],following,e["verbs"])
    require(x["objects"]==e["pronouns"] and all(1<=d<=len(following) for d in e["verbs"]),r["addresses"])
    for item in x["sites"]:
        n = j+item["distance"]
        item.update(raw=words[n],candidate_address=f"{r['sid']}/{n}")
    data = {k:r[k] for k in ("sid","document","addresses","signature","slot","owner","head","old_role","i","j")}
    data.update(evidence=x,prior_review=r["proof"]["review"],verbs=e["verbs"],end=end,
                context=" ".join(words[r["i"]:end+1]),applied=False)
    return data


def scan(out,tick):
    cache,_ = load_cache(read(REF)["inventory"],tick)
    groups = read(CONTROLS)["controls"]
    reserve = set(groups["spelling"]+groups["no_native_path"])
    control = read(RUN/"kontroller.json")
    require(len(reserve)==55 and control["inherited"]["reserved"]==groups,"P417")
    regression = [row(r,b,cache,reserve) for r,b in zip(control["comparison"],read(P429)["targets"],strict=True)]
    save(out/"kontroller.json",dict(inherited=control,regression=regression))
    with (out/"baglar.jsonl").open("w",encoding="utf8",newline="\n") as f:
        source = zip(lines(RUN/"baglar.jsonl"),lines(P430),strict=True)
        for n,(r,b) in enumerate(source,1):
            data = row(r,b,cache,reserve)
            f.write(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n")
            if n%1000==0 or n==3532:
                tick(f"P431 · {n}/3532 bağ")


def stats(rows):
    return dict(n=len(rows),unique=len({(r["signature"],*r["slot"]) for r in rows}),
                contents=len({r["signature"] for r in rows}),documents=len({r["document"] for r in rows}))


def summary(rows):
    return {m:stats([r for r in rows if r["evidence"]["flags"][m]]) for m in MODES}


def summarize(out,checks):
    rows = list(lines(out/"baglar.jsonl"))
    primary = [r for r in rows if r["old_role"]=="pronoun"]
    direct = [r for r in rows if r["evidence"]["objects"]]
    extra = [r for r in direct if r["old_role"]!="pronoun"]
    controls = read(out/"kontroller.json")["regression"]
    ids = read(HERE/"adresler.json")
    require(len(rows)==3532 and len(extra)==11 and sum(r["old_role"]=="pronoun" for r in controls)==3,"Toplam")
    for data,tag in [(primary,"primary"),(direct,"pronoun_candidates"),(controls,"regression")]:
        require([r["addresses"] for r in data]==ids[tag],tag)
    for r in rows+controls:
        x = r["evidence"]
        require(not x["selected"] and not r["applied"],"Uygulama")
        for hit in [x]+x["sites"]:
            f = hit["flags"]
            require(f["ADJACENT"]<=f["LOCAL"]<=f["EXTENDED"]<=f["OBJECT"]<=f["MATCH"]<=f["ANY"]
                    and f["PREDICATE"]<=f["EXTENDED"],r["addresses"])
    save(out/"karsilastirma.json",dict(primary=primary,extra=extra,regression=controls))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        t = csv.writer(f,delimiter="\t")
        t.writerow(["sol","baş","belge","imza","P430","adıl","fiilimsi","yerel","geniş",*MODES,"kesit"])
        for r in rows:
            x = r["evidence"]
            def names(k):
                return ", ".join(s["raw"] for s in x["sites"] if s["flags"][k])
            t.writerow(list(map(clean,[*r["addresses"],r["document"],r["signature"],r["old_role"],bool(x["objects"]),
                         names("ANY"),names("LOCAL"),names("EXTENDED"),*(x["flags"][m] for m in MODES),r["context"]])))
    return dict(phase="P432",totals=stats(rows),checks=checks,groups={k:summary(v) for k,v in
                (("all",rows),("primary",primary),("extra",extra),("regression",controls))},
                cases=direct,controls=[r for r in controls if r["old_role"]=="pronoun"],
                agent_draft=True,independent_evaluation=False,training_applied=False,applied=False,sealed_test_used=False)
