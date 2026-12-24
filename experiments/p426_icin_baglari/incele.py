"""Kapsam adresleri önceden sabittir. Önceki kararları gözlemden sonra birleştir."""
from collections import Counter
import csv
import json

from context_p21 import source_view, signature
from experiments.p425_baglac_kapsami.incele import clean
from .hazirla import HERE, RUN, CONTROLS, lines, read, require
from .ilgec import context, compare, MODES, FAMILIES


def evidence(words, index, cache, reserved, sid, sig=None):
    plan, _, mapping = source_view([dict(raw=w) for w in words])
    if sig is not None:
        require(signature(plan) == sig, sid + " P21 bağlamı")
    return context(plan, mapping, words, index, cache, reserved, sid)


def scan(out, tick):
    grouped = read(HERE / "adresler.json")
    identifiers = {tuple(pair) for pairs in grouped.values() for pair in pairs}
    cache = read(HERE / "onbellek.json")
    controls = read(CONTROLS)["controls"]
    reserved = set(controls["spelling"] + controls["no_native_path"])
    require(len(reserved) == 55, "P417")
    seen = set()
    with (out/"baglar.jsonl").open("w", encoding="utf8", newline="\n") as f:
        for old in lines(RUN / "baglar.jsonl"):
            pair = tuple(old["addresses"])
            if pair not in identifiers:
                continue
            require(pair not in seen and not reserved.intersection(pair), pair)
            sid, words, i, j = old["sid"], old["words"], old["i"], old["j"]
            require(pair == (f"{sid}/{i}", f"{sid}/{j}") and old["old"]["ek"] == "blocked", pair)
            info = evidence(words, i, cache, reserved, sid, old["signature"])
            require(info["roles"]["genitive"] and old["pairs"] and all(
                a in info["roles"]["genitive"] and b in cache[words[j]]["candidate_keys"]
                for a,b in old["pairs"]), pair)
            data = dict(addresses=pair, info=info, applied=False)
            f.write(json.dumps(data, ensure_ascii=False)+"\n")
            seen.add(pair)
            if len(seen) % 40 == 0 or seen == identifiers:
                tick(f"Kayıtlı TRAIN bağları · {len(seen)}/{len(identifiers)}")
    require(seen == identifiers, "Kayıt eksik")
    probes = []
    for case in read(HERE / "ornekler.json"):
        info = evidence(case["words"], case["i"], cache, reserved, "probe")
        probes.append(dict(tag=case["tag"], words=case["words"], i=case["i"], info=info))
    (out / "kontroller.json").write_text(json.dumps(probes, indent=2, ensure_ascii=False)+"\n", encoding="utf8")


def address(r):
    return tuple(r["addresses"])


def stats(group):
    return dict(n=len(group), unique=len({(r["signature"], *r["slot"]) for r in group}),
                sentences=len({r["sid"] for r in group}), contents=len({r["signature"] for r in group}),
                documents=len({r["document"] for r in group}))


def count_changes(rows, mode):
    return [r for r in rows if r["states"][mode] != r["states"]["EK"]]


def summarize(out, checks):
    from .rapor import REASON
    sources = {address(r): r for r in lines(RUN / "baglar.jsonl")}
    groups = read(HERE / "adresler.json")
    targets = {tuple(x) for x in groups["targets"]}
    controls = {tuple(x) for x in groups["controls"]}
    observed = list(lines(out / "baglar.jsonl"))
    require(len(observed) == 145 and {address(r) for r in observed} == targets | controls, "Bağ kapsamı")
    rows, kept = [], []
    for record in observed:
        pair, info = address(record), record["info"]
        old = sources[pair]
        states = compare(info, old["trial"]["ek"], old["pairs"])
        require(not record["applied"] and not info["selected"], "Uygulama")
        row = {k:old[k] for k in ("sid","signature","slot","document","words","addresses","i","j","phrase")}
        row.update(states=states, info=info, old_candidate=old["candidate"],
                   previous_reasons=old["trial"]["reasons"])
        if pair in targets:
            rows.append(row)
        else:
            require(old["candidate"] and set(states.values()) == {"hypothesis"}, pair)
            kept.append(row)
    totals = stats(rows)
    require(totals == dict(n=143, unique=141, sentences=143, contents=141, documents=36), "Payda")
    require(Counter(r["states"]["EK"] for r in rows) == {"defer":15,"hypothesis":128}, "Başlangıç")
    require(all(r["states"]["EK"] != "defer" or set(r["states"].values()) == {"defer"}
                for r in rows), "Eski askı")
    probes = read(out / "kontroller.json")
    expected = {q["tag"]: q for q in read(HERE/"ornekler.json")}
    require(len(probes) == len(expected) == 5 and {p["tag"] for p in probes} == expected.keys(), "Kurma kontroller")
    for p in probes:
        q = expected[p["tag"]]
        p["expected"] = q["expected"]
        p["present"] = bool(p["info"]["roles"][p["expected"]])
        require(p["words"] == q["words"] and p["present"] and not p["info"]["selected"], p["tag"])
        if p["expected"] in ("possessive","imperative"):
            require(not p["info"]["witnesses"], p["tag"] + " gereksiz uyarı")
    by_mode = {}
    for mode in MODES:
        delta = count_changes(rows, mode)
        by_mode[mode] = dict(states=Counter(r["states"][mode] for r in rows),
                added=stats(delta), immediate=sum(r["j"] == r["i"]+1 for r in delta),
                addresses=[r["addresses"] for r in delta])
    changed = {k: {address(r) for r in count_changes(rows,k)} for k in MODES}
    require(changed["ALL"] <= changed["COMMON"] <= changed["ANY"] and
            changed["MAK"] <= changed["ANY"], "Karşılaştırma")
    families = {f: dict(total=sum(f in r["info"]["witnesses"] for r in rows),
                        open=sum(f in r["info"]["witnesses"] and r["states"]["EK"]=="hypothesis"
                                 for r in rows)) for f in FAMILIES}
    examples = []
    for p in ("1.2.775/4", "1.3.142/13", "1.4.428/4", "1.8.386/7"):
        r, = [q for q in rows if q["addresses"][0] == p]
        examples.append(dict(addresses=r["addresses"], left=r["words"][r["i"]-1],
                phrase=r["phrase"], reason=r["info"]["reason"], families=list(r["info"]["witnesses"]),
                states=r["states"], old_candidate=r["old_candidate"]))
    require(examples[-1]["old_candidate"], "P425 yanıltıcı aday")
    with (out/"inceleme.tsv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(["Sol uç","Baş","Önceki sözcük","Öbek","Ara sözcük","Biçimler","Kanıt",
                         "Sol yol","Rakip yol",*MODES,"P425 inceleme adayı","Cümle"])
        for r in rows:
            i, j, info = r["i"], r["j"], r["info"]
            writer.writerow([clean(x) for x in [*r["addresses"], r["words"][i-1] if i else "",
                r["phrase"], j-i-1, " ".join(info["witnesses"]), REASON[info["reason"]],
                info["left_count"], len(info["competing"]),
                *["askıda" if r["states"][m] == "defer" else "açık" for m in MODES],
                "evet" if r["old_candidate"] else "hayır", " ".join(r["words"])]])
    details = dict(targets=rows, retained=kept, constructed=probes)
    (out/"karsilastirma.json").write_text(json.dumps(details, ensure_ascii=False, indent=2)+"\n",encoding="utf8")
    return dict(phase="P426", totals=totals, checks=checks, modes=by_mode, examples=examples,
                families=families, reasons=Counter(r["info"]["reason"] for r in rows),
                control_addresses=[r["addresses"] for r in kept],
                constructed=[dict(tag=p["tag"], text=" ".join(p["words"]), expected=p["expected"],
                         present=p["present"], reason=p["info"]["reason"]) for p in probes],
                applied=False, production_changed=False, agent_draft=True, training_applied=False,
                independent_evaluation=False, sealed_test_used=False)
