"""P427'nin kayıtlı konumlarından karşılaştırma üretir. Yeni yüklem aranmaz."""
from collections import Counter
import csv
import json

from experiments.p425_baglac_kapsami.incele import clean
from .hazirla import HERE, RUN, CACHE, CONTROLS, WINDOW, read, require
from .yuklem import inspect, states, HOLD, OPEN, MODES


def save(path, value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


def addr(r):
    return tuple(r["addresses"])


def scan(out, tick):
    old = read(RUN/"karsilastirma.json")
    index = read(HERE/"adresler.json")
    cache = read(CACHE)
    targets = {addr(r):r for r in old["targets"] if not r["source_review"]}
    require(set(targets) == set(map(tuple,index["targets"])) and len(targets) == 29, "Hedefler")
    controls = read(RUN/"kontroller.json")
    require(controls["reserved"] == read(CONTROLS)["controls"] and
            controls["source"] == index["source"] and controls["constructed"] == old["constructed"], "Kontroller")
    fixed = old["carried"]
    require(len(fixed) == 113 and all(set(r["states"].values()) == {HOLD} for r in fixed)
            and Counter(r["baseline"] for r in fixed) == {OPEN:98,HOLD:15}
            and len(old["anchors"]) == 4 and all(r in fixed for r in old["anchors"]), "Önceki 113")
    require(len(old["retained"]) == 2 and all(set(r["states"].values()) == {OPEN} for r in old["retained"])
            and len(old["constructed"]) == 5 and all(r["present"] for r in old["constructed"]), "P427")
    source = [r for r in old["targets"] if r["source_review"]]
    require([r["addresses"] for r in source] == index["source"] and
            source[0]["states"]["BIRLIKTE"] == OPEN, "Kaynak")
    save(out/"kontroller.json",dict(carried=fixed, anchors=old["anchors"], retained=old["retained"],
         source=source, constructed=old["constructed"], reserved=controls["reserved"], rescored=False))
    with (out/"baglar.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for count,(pair,r) in enumerate(targets.items(),1):
            info, words, j = r["info"], r["words"], r["j"]
            positions = set(info["indices"])
            def keys(n):
                if n not in positions:
                    return []
                entry = cache[words[n]]
                require(entry["search_complete"] and entry["candidate_keys"], (pair,n))
                return entry["candidate_keys"]

            sites = []
            for hit in info["predicates"]:
                n = hit["index"]
                require(j < n <= j+WINDOW and n in positions and n-1 in positions and
                        len(keys(n)) == hit["total"] and set(hit["keys"]) <= set(keys(n)), (pair,n))
                probe = inspect(keys(n),hit["keys"],keys(n-1),keys(n-2) if n-1 > j else [])
                sites.append(dict(index=n, raw=words[n], before=words[n-1], total=hit["total"], **probe))
            baseline = r["states"]["BIRLIKTE"]
            observed = states(baseline,sites)
            require(observed["P427"] == baseline and r["states"]["IKI_YAN"] in (HOLD,OPEN), pair)
            data = dict(addresses=pair, sites=sites, states=observed, applied=False)
            f.write(json.dumps(data,ensure_ascii=False)+"\n")
            if count in (10,20,29):
                tick(f"Kayıtlı TRAIN bağlantıları · {count}/29")


def stats(rows):
    return dict(n=len(rows), unique=len({(r["signature"],*r["slot"]) for r in rows}),
                contents=len({r["signature"] for r in rows}), documents=len({r["document"] for r in rows}))


def counts(rows, m):
    held = [r for r in rows if r["states"][m] == HOLD]
    opened = [r for r in rows if r["states"][m] == OPEN]
    changed = [r for r in opened if r["states"]["P427"] == HOLD]
    evidence = [s for r in rows for s in r["sites"]]
    return dict(held=stats(held), opened=stats(opened), changed=stats(changed),
                changed_addresses=[r["addresses"] for r in changed],
                sites=sum(s["evidence"][m] for s in evidence),
                paths=sum(len(s["kept"][m]) for s in evidence),
                total_hold=113+len(held), open_with_source=len(opened)+1)


def summarize(out, checks):
    old = read(RUN/"karsilastirma.json")
    prior = {addr(r):r for r in old["targets"] if not r["source_review"]}
    with (out/"baglar.jsonl").open(encoding="utf8") as f:
        rows = [json.loads(line) for line in f]
    require(len(rows) == 29 and set(map(addr,rows)) == set(prior), "İz kapsamı")
    for r in rows:
        prev = prior[addr(r)]
        r.update({k:prev[k] for k in ("signature","slot","sid","document","i","j","words","group","phrase")})
        r.update(previous=prev["states"], previous_reason=prev["info"]["reason"], stops=prev["info"]["stops"])
        require(not r["applied"] and r["states"]["P427"] == prev["states"]["BIRLIKTE"], addr(r))
        for s, hit in zip(r["sites"],prev["info"]["predicates"],strict=True):
            require(s["index"] == hit["index"] and s["kept"]["P427"] == hit["keys"]
                    and s["raw"] == r["words"][s["index"]] and not s["selected"], addr(r))
            sets = {m:set(s["kept"][m]) for m in MODES}
            require(sets["KABA"] <= sets["BAGLAM"] == (sets["EMIR"] & sets["COGUL"])
                    and all(v <= sets["P427"] for v in sets.values()), "Aday kümeleri")
            require(all(bool(sets[m]) == s["evidence"][m] for m in MODES), "Konum desteği")
        for m in MODES:
            expect = prev["states"]["IKI_YAN"] == HOLD and any(s["evidence"][m] for s in r["sites"])
            require(r["states"][m] == (HOLD if expect else OPEN), "Önceki koşullar")
    totals = stats(rows)
    methods = {m:counts(rows,m) for m in MODES}
    ref = methods["P427"]
    require(totals == dict(n=29,unique=28,contents=28,documents=8) and ref["sites"] == 26 and
            ref["paths"] == 41 and ref["held"]["n"] == 22 and ref["opened"]["n"] == 7 and
            ref["total_hold"] == 135 and ref["open_with_source"] == 8, "P427 tabanı")
    require(all(s["total_hold"]+s["open_with_source"] == 143 and
                s["held"]["n"]+s["changed"]["n"] == 22 and s["opened"]["n"] == 7+s["changed"]["n"]
                for s in methods.values()), "Toplamlar")
    repeated = [r for r in rows if r["addresses"][0] in {"2.1.4382/7","2.1.4987/7"}]
    require(len(repeated) == 2 and stats(repeated)["unique"] == 1 and
            repeated[0]["states"] == repeated[1]["states"] and repeated[0]["sites"] == repeated[1]["sites"],
            "Tekrarlı içerik")
    # İnceleme beklentileri kararlar kaydedildikten sonra sonuçla eşleştirilir.
    probes = read(HERE/"ornekler.json")
    examples = []
    for r in rows:
        a = r["addresses"][0]
        if a in probes:
            for site in r["sites"]:
                expected = probes[a][site["raw"]]
                examples.append(dict(address=a, raw=site["raw"], before=site["before"], expected=expected,
                                     observed=site["evidence"], states=r["states"]))
    require(len(examples) == sum(map(len,probes.values())) == 8, "İnceleme örnekleri")
    by_doc = {}
    for doc in sorted({r["document"] for r in rows}):
        sample = [r for r in rows if r["document"] == doc]
        by_doc[doc] = dict(n=len(sample),held={m:sum(r["states"][m] == HOLD for r in sample) for m in MODES})
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        table = csv.writer(f,delimiter="\t")
        table.writerow(["sol","baş","belge","imza","önceki_neden","kesit","P427_tanık","BAGLAM_tanık",
                        "BAGLAM_zayıf_konum","P427_yol","BAGLAM_yol",*MODES])
        for r in rows:
            sites = r["sites"]
            words = r["words"]
            end = max(prior[addr(r)]["info"]["indices"])+1
            row = [*r["addresses"],r["document"],r["signature"],r["previous_reason"],
                   " ".join(words[r["i"]-1:end]),", ".join(s["raw"] for s in sites),
                   ", ".join(s["raw"] for s in sites if s["evidence"]["BAGLAM"]),
                   ", ".join(s["raw"] for s in sites if not s["evidence"]["BAGLAM"]),
                   *(sum(len(s["kept"][m]) for s in sites) for m in ("P427","BAGLAM")),
                   *(r["states"][m] for m in MODES)]
            table.writerow(list(map(clean,row)))
    controls = read(out/"kontroller.json")
    save(out/"karsilastirma.json",dict(targets=rows, examples=examples, **controls))
    return dict(phase="P428", totals=totals, methods=methods, by_document=by_doc, checks=checks,
                cases=rows, examples=examples, source=controls["source"][0]["addresses"], carried=113,
                applied=False, selected=False, agent_draft=True, independent_evaluation=False,
                training_applied=False, sealed_test_used=False)
