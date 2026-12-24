"""Öneriler kapandıktan sonra beklentiler ve kaynak yollarıyla karşılaştır."""
from collections import Counter
import csv
import io
from .bag import ACC, ADP, CAUS, MODES, existing, select, unpack
from .dosya import atomic, save
from .hazirla import HERE, RUN, read, lines, require


def score(item, trace, prior):
    sources = {z["position"]: z["source"] for z in item["positions"]}
    if prior:
        case = unpack(sources[item["right"]])[2][-1]
        role = "belirtili_nesne" if case == ACC else "kaynak"
        head = item["action"]
    else:
        case, role, head = item["case"], item["role"], item["head"]
    expected = dict(left=item["left"], right=item["right"], head=head, case=case, role=role)
    def evaluate(m):
        link = select(trace["relation"], trace["extension"], m)
        same = bool(link and all(link[f] == v for f, v in expected.items()))
        hits = {f: bool(link and link[f] == expected[f] and sources[expected[f]] in link[f+"_keys"])
                for f in ("left", "right", "head")}
        dims = [len(link[f+"_keys"]) for f in hits] if link else []
        return dict(proposed=bool(link), match=same, conflict=bool(link) and not same,
                    triple=same and all(hits.values()), unique=bool(link) and dims == [1, 1, 1],
                    dimensions=dims, **hits)
    scores = {m: evaluate(m) for m in MODES}
    link = trace["shared"]
    detail = link["detail"] if link else {}
    support = {}
    if prior:
        preferred = item["prior_317"]
        support["p317"] = bool(preferred and link and preferred in link["left_keys"]
                                and any(preferred in e["keys"] for e in detail.get("echo", [])))
    elif "list_probe" in item:
        scope = detail.get("list_scope")
        members = [item["list_probe"], item["left"], item["right"]]
        listed = bool(scores["ortak"]["match"] and scope and scope["owner"] == item["possessor"]
                      and list(scope["members"]) == members)
        support["list"] = dict(found=listed, first=item["list_probe"], owner=item["possessor"],
            sources=listed and sources[scope["owner"]] in scope["owner_keys"] and
                    all(sources[k] in scope["members"][k] for k in members))
    else:
        obj = item["object_control"]
        separate = bool(link and detail.get("object_control") == obj and link["head"] not in obj)
        support["adp"] = dict(separate=separate, object_control=obj,
            object_sources=separate and all(sources[k] in detail["paths"][k] for k in obj),
            imperative_candidate=bool(trace["extension"]["imperative_keys"]),
            imperative_used=bool(link and set(link["head_keys"]) & set(trace["extension"]["imperative_keys"])),
            outer_acc=bool(link and any(ACC in unpack(k)[2] for k in link["left_keys"]+link["right_keys"])))
    return dict(conjunction=item["conjunction"], raw=item["raw"], group="koruma" if prior else "ana",
                expected=expected, scores=scores, shared=link, support=support, sources=sources,
                reason=trace["extension"]["reason"] if not prior else trace["relation"]["reason"], applied=False)


def aggregate(rows):
    result = {}
    for m in MODES:
        counts = {f: sum(r["scores"][m][f] for r in rows)
                  for f in ("proposed", "match", "conflict", "triple", "unique", "left", "right", "head")}
        result[m] = dict(total=len(rows), deferred=len(rows)-counts["proposed"], **counts)
    return result


def table(rows):
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(["grup","bağlaç","metin","beklenen_sol","beklenen_sağ","beklenen_baş","görev",
                "sol","sağ","baş","önerilen_görev","mekanizma","gerekçe",*MODES,"sol_yol","sağ_yol",
                "baş_yolu","üç_yol","tek_üçlü","aday_sayıları","liste","ayrı_nesne","P317"])
    for r in rows:
        q, exp, supp = r["shared"] or {}, r["expected"], r["support"]
        v = r["scores"]["ortak"]
        def outcome(s):
            return "uyum" if s["match"] else "fark" if s["conflict"] else "erteleme"
        w.writerow([r["group"],r["conjunction"],r["raw"],exp["left"],exp["right"],exp["head"],exp["role"],
                    *(q.get(f) for f in ("left","right","head","role","mechanism")),r["reason"],
                    *(outcome(r["scores"][m]) for m in MODES),v["left"],v["right"],v["head"],v["triple"],
                    v["unique"]," × ".join(map(str,v["dimensions"])),supp.get("list",{}).get("found"),
                    supp.get("adp",{}).get("separate"),supp.get("p317")])
    return buf.getvalue().encode("utf-8-sig")


def summarize(out, checks):
    notes = read(HERE / "hedefler.json")
    traces = {t["position"]: t for t in lines(out / "izler.jsonl")}
    previous = {t["position"]: t for t in lines(RUN / "izler.jsonl")}
    links = {k: t for k, t in traces.items() if t["relation"]}
    require(len(traces) == len(previous) == 1220 and traces.keys() == previous.keys()
            and all({f: t[f] for f in previous[k]} == previous[k] for k,t in traces.items()), "P461 koruma")
    neg, count = notes["negative"], notes["counted"]
    remaining = notes["other_conjunctions"]
    require(len(links) == 38 and set(links) == set(notes["items"]) | set(notes["keep"]) | {neg} | set(remaining),
            "Bağlaç kapsamı")
    require(all(t["shared"] == select(t["relation"], t["extension"], "ortak") for t in links.values()),
            "Ortak karar")
    main = [score(item, links[k], False) for k,item in notes["items"].items()]
    keep = [score(item, links[k], True) for k,item in notes["keep"].items()]
    prior = {r["conjunction"]: r for r in read(RUN / "result.json")["rows"]}
    retained = [r["conjunction"] for r in keep if r["scores"]["ortak"]["match"] and
                r["shared"] == existing(prior[r["conjunction"]]["relation"])]
    triples = [r["conjunction"] for r in keep if r["scores"]["ortak"]["triple"]]
    echo = [r["conjunction"] for r in keep if r["support"]["p317"]]
    extra = {k: links[k]["shared"] for k in remaining if links[k]["shared"]}
    rivals = [k for k,t in links.items() if sum(bool(x) for x in (
        t["relation"]["branch"], t["extension"][CAUS], t["extension"][ADP])) > 1]
    change = {k: dict(before=links[k]["relation"]["reason"], after=links[k]["extension"]["reason"],
                      proposed=bool(links[k]["shared"])) for k in remaining}
    negative_clear = not links[neg]["shared"] and links[neg]["relation"]["reason"] == "ayri_eylem"
    counted = not traces[count]["relation"] and not traces[count]["shared"] and traces[count]["context"]["kind"] == "sayilan_ad"
    preservation = (sorted(retained) == sorted(notes["keep_matches"]) and sorted(triples) == sorted(notes["prior_triples"])
                    and sorted(echo) == sorted(notes["keep_317"]) and negative_clear and counted)
    control = dict(checks=checks, previous=read(RUN / "kontroller.json"), prior_run=RUN.name,
                   retained=retained, triples=triples, echo_317=echo, negative=dict(position=neg,avoided=negative_clear),
                   counted=dict(position=count,kept=counted), remaining=change, unscored=extra, rivals=rivals,
                   previous_main=notes["prior_focus"], previous_comparison=notes["prior_comparison"], applied=False)
    totals = dict(targets=len(main), controls=len(keep), traces=len(traces), conjunctions=len(links),
                  stages=aggregate(main), previous=aggregate(keep), retained=len(retained),
                  preserved=preservation, prior_triples=len(triples), echo_317=len(echo),
                  negative_clear=negative_clear, counted=counted, extra=len(extra), rivals=len(rivals))
    compare = dict(totals=totals, modes={m: [r["conjunction"] for r in main if r["scores"][m]["match"]]
                                       for m in MODES}, support={r["conjunction"]: r["support"] for r in main},
                   extra_reasons=dict(Counter(r["after"] for r in change.values())), proposed_other=list(extra))
    save(out / "kontroller.json", control)
    save(out / "karsilastirma.json", compare)
    atomic(out / "inceleme.tsv", table(main+keep))
    return dict(phase="P462", source_run=RUN.name, rows=main+keep, checks=checks, totals=totals,
                unscored=list(extra), competing=rivals, agent_draft=True, relation_gold=False, role_only=True,
                applied=False, independent_evaluation=False, sealed_test_used=False, training_applied=False,
                calibration_applied=False, production_changed=False)
