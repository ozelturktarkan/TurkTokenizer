"""Önceki adayları ve yüklem koşullarını sabit tutan sağ baş karşılaştırması."""
from collections import Counter
import csv
import json
from experiments.p425_baglac_kapsami.incele import clean
from .hazirla import HERE, RUN, PRIOR, CACHE, read, require
from .bas import inspect, MODES


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n",encoding="utf8")


def scan(out,tick):
    old = read(RUN/"karsilastirma.json")
    prior = {tuple(r["addresses"]):r for r in read(PRIOR)["targets"] if not r["source_review"]}
    cache = read(CACHE)
    controls = read(RUN/"kontroller.json")
    require(all(old[k] == v for k,v in controls.items()), "Önceki kontroller")
    save(out/"kontroller.json", controls)
    with (out/"baglar.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for count,r in enumerate(old["targets"],1):
            a, j, w = r["addresses"],r["j"],r["words"]
            info = prior[tuple(a)]["info"]
            end = max(info["indices"])
            kept = [s for s in r["sites"] if s["evidence"]["BAGLAM"]]
            distances = [s["index"]-j for s in kept]
            require(end <= j+5 and all(1 <= d <= end-j for d in distances),a)
            follow = [cache[w[n]]["candidate_keys"] for n in range(j+1,end+1)]
            x = inspect(cache[w[j]]["candidate_keys"],info["linked"],follow,distances)
            require(set(x["possessive"]) == set(info["linked"]) and not x["selected"],a)
            row = dict(addresses=a, evidence=x, previous=r["states"]["BAGLAM"],
                       retained_sites=kept, end=end, applied=False)
            f.write(json.dumps(row,ensure_ascii=False)+"\n")
            if count in (10,20,29):
                tick(f"Sağ başlar · {count}/29")


def stats(rows):
    return dict(n=len(rows),unique=len({(r["signature"],*r["slot"]) for r in rows}),
                contents=len({r["signature"] for r in rows}),documents=len({r["document"] for r in rows}))


def summarize(out,checks):
    old = read(RUN/"karsilastirma.json")
    with (out/"baglar.jsonl").open(encoding="utf8") as f:
        rows = [json.loads(line) for line in f]
    require(len(rows)==29, "Kapsam")
    probes = read(HERE/"ornekler.json")
    examples = []
    for r,b in zip(rows,old["targets"],strict=True):
        x = r["evidence"]
        require(r["addresses"] == b["addresses"] and r["previous"] == b["states"]["BAGLAM"]
                and r["retained_sites"] == [s for s in b["sites"] if s["evidence"]["BAGLAM"]], "P428")
        require(x["flags"]["JOINT"] == (x["flags"]["PHRASE"] or x["flags"]["PRON"]) and
                (not x["flags"]["NEXT"] or x["flags"]["PHRASE"]) and
                (not x["flags"]["JOINT"] or x["flags"]["ANY"]), "Yöntemler")
        r.update({k:b[k] for k in ("sid","signature","slot","document","i","j","phrase","words","group")})
        a = r["addresses"][0]
        if a in probes:
            examples.append(dict(address=a,word=r["words"][r["j"]],expected=probes[a],
                                 observed=x["role"],match=probes[a]==x["role"]))
    require(len(examples)==len(probes),"Örnekler")
    require(sum(len(r["retained_sites"]) for r in rows) == 21 and
            sum(len(s["kept"]["BAGLAM"]) for r in rows for s in r["retained_sites"]) == 35,"Yüklem izi")
    same = [r for r in rows if r["addresses"][0] in {"2.1.4382/7","2.1.4987/7"}]
    require(len(same)==2 and stats(same)["unique"]==1 and same[0]["evidence"]==same[1]["evidence"],"Tekrar")
    methods = {}
    for m in MODES:
        marked = [r for r in rows if r["evidence"]["flags"][m]]
        prior_open = [r for r in marked if r["previous"]=="hypothesis"]
        methods[m] = dict(marked=stats(marked), already_deferred=len(marked)-len(prior_open),
                          previously_open=len(prior_open), addresses=[r["addresses"] for r in marked])
    controls = read(out/"kontroller.json")
    save(out/"karsilastirma.json",dict(targets=rows, examples=examples, **controls))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        table = csv.writer(f,delimiter="\t")
        table.writerow(["sol","baş","belge","imza","kesit","P428","yüklem","iyelik_yolu","rakip",*MODES])
        for r in rows:
            x = r["evidence"]
            vals = [*r["addresses"],r["document"],r["signature"]," ".join(r["words"][r["i"]-1:r["end"]+1]),
                    r["previous"],", ".join(s["raw"] for s in r["retained_sites"]),len(x["possessive"]),
                    x["role"],*(x["flags"][m] for m in MODES)]
            table.writerow(list(map(clean,vals)))
    return dict(phase="P429",totals=stats(rows), checks=checks, methods=methods, cases=rows, examples=examples,
                by_role=Counter(r["evidence"]["role"] for r in rows), previous=Counter(r["previous"] for r in rows),
                agent_draft=True, independent_evaluation=False, applied=False, training_applied=False, sealed_test_used=False)
