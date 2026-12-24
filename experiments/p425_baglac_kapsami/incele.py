"""P424 adreslerinde P418–P423'ü koruyarak eşgüdüm varsayımlarını karşılaştır."""
from collections import Counter, defaultdict
import csv
import gzip
import json

from context_p21 import source_view, signature
from experiments.p418_tamlayan_tamlanan.bag import connect, stream_from_plan
from experiments.p419_bas_ve_fiilimsi.kapsam import assess
from experiments.p420_tamlayan_turu_kisi.uyum import review
from experiments.p422_belirtisiz_tamlama.baglam import Unit, inspect, decide
from experiments.p423_obek_siniri_kisi.sinir import observe
from experiments.p424_train_kapsam.hazirla import TRAIN, CONTROL_FILE
from experiments.p424_train_kapsam.tarama import load_cache, roots
from .hazirla import HERE, PREV, RUN, read, lines, require
from .esgudum import margins, classify, exclusions


def trial(mid, e, by_pair, words, index, seq):
    i, j = index[e["owner"]], index[e["head"]]
    if [index[p] for p in e["between"]] != list(range(i+1, j)):
        return dict(tk="out_of_scope", zed="out_of_scope", ek="out_of_scope", reasons=["discontinuous"])
    # RF kaydının yalnız yerel kopyasında ve yalnız tek engelde durum değişir.
    rf = mid["modes"]["RF"]
    if rf["remaining"]:
        require(rf["remaining"] == ["coordination"] and rf["state"] == "blocked", "RF kapsamı")
        mid = dict(mid, modes=dict(mid["modes"], RF=dict(rf, state="hypothesis", remaining=[])))
    view = review(mid, e, by_pair, words, index)
    tk = view["modes"]["TK"]
    result = dict(tk=tk["state"], zed=tk["state"], ek=tk["state"], reasons=tk["reasons"])
    if tk["reasons"] == ["bare_compound"]:
        info = inspect(seq, j)
        result["zed"] = decide(tk, info)["ZED"]
        observation = observe(seq, i, j, view["pos"]["compound"], info)
        result["ek"] = "defer" if observation["EK"] == "split_weaker" else result["zed"]
        result.update(info=info, observation=observation)
    return result


def analyze(raw, ref, requested, cache, controls):
    sid = ref["sid"]
    plan, bounds, mapping = source_view([{"raw": w} for w in raw])
    require(len(bounds) == ref["tokens"] and signature(plan) == ref["signature"], sid)
    stream = list(stream_from_plan(plan, mapping, sid, cache))
    aligned = {w.position: w for w in stream if w and w.position}
    edges, gaps = connect(stream, controls)
    markers, sides = margins(stream, {f"{sid}/{i}": i for i in range(len(raw))}, controls)
    index = {f"{sid}/{i}": i for i in range(len(raw))}
    words, seq = {}, []
    for p, i in index.items():
        w = aligned.get(p)
        ready = bool(w and w.complete and w.keys and p not in controls)
        if ready and p not in gaps:
            words[i] = w
        seq.append(Unit(raw[i], w.keys if w else (), ready, gaps.get(p, "")))
    by_pair = {(e["owner"], e["head"]): e for e in edges}
    saved = {(e["i"], e["j"]): e for e in ref["edges"]}
    require({(index[a], index[b]) for a,b in by_pair} == saved.keys(), sid + " P418")
    local = {(e["i"], e["j"]) for e in ref["local"]}
    pool, guards = {}, []
    for tag in ("targets", "controls"):
        for a, b in requested[tag]:
            pair = (index[a], index[b])
            i, j = pair
            old, e = saved[pair], by_pair[a,b]
            mid = assess(e, edges, aligned, controls)
            mid["phrase"] = " ".join(raw[i:j+1])
            rf = mid["modes"]["RF"]
            require((rf["state"], rf["remaining"], e["scope"]) ==
                    (old["rf"], old["remaining"], old["scope"]), a + " P419")
            require((rf["remaining"] == ["coordination"]) == (tag == "targets"), a)
            paths = mid["joint_nonfinite_free"] or e["support_pairs"]
            result = trial(mid, e, by_pair, words, index, seq)
            detail = dict(sid=sid, document=ref["document"], signature=ref["signature"],
                          slot=old["slot"], addresses=[a,b], i=i, j=j, phrase=mid["phrase"],
                          gen=old["gen"], heads=old["heads"], pairs=paths, local=pair in local,
                          old=old, lifted=rf["lifted"], rivals=mid["rivals"], weak=mid["weak"], trial=result, applied=False)
            if tag == "controls":
                require(all(result[k] == old[k] for k in ("tk", "zed", "ek")), a + " eski karar")
                guards.append(detail)
            else:
                require(roots(e["support_pairs"]) == (old["gen"], old["heads"]), "P424 kökleri")
                pool[pair] = detail
    for r in pool.values():
        r.update(classify(r, pool.values(), markers, sides, words))
    for r in pool.values():
        r["excluded"] = exclusions(r, pool)
        r["candidate"] = not r["excluded"]
        # İkinci, dar sayaçta iki ucun bütün yollarının uyumlu olması aranır.
        r["unanimous"] = r["candidate"] and "not_unanimous" not in r["weak"]
        if r["unanimous"] and r["category"] == "parallel":
            other = tuple(r["margins"][0]["evidence"]["parallel"][0]["pair"])
            r["unanimous"] = "not_unanimous" not in pool[other]["weak"]
    return pool.values(), guards


def scan(out, tick):
    chosen = {r["sid"]: r for r in read(HERE/"adresler.json")}
    prior = {r["sid"]: r for r in lines(RUN/"tarama.jsonl") if r["sid"] in chosen}
    cache, _ = load_cache(read(PREV/"preparation.json")["inventory"], tick)
    reserved = read(CONTROL_FILE)["controls"]
    controls = set(reserved["spelling"]+reserved["no_native_path"])
    require(len(controls) == 55 and chosen.keys() == prior.keys(), "Kapsam")
    seen, guards = set(), []
    with gzip.open(TRAIN, "rb") as source, (out/"baglar.jsonl").open("w", encoding="utf8", newline="\n") as f:
        for line in source:
            record = json.loads(line)
            sid = record["id"]
            if sid not in chosen:
                continue
            require(sid not in seen and record["document"] == prior[sid]["document"], sid)
            seen.add(sid)
            raw = [t["raw"] for t in record["tokens"]]
            try:
                batch, keep = analyze(raw, prior[sid], chosen[sid], cache, controls)
                for r in batch:
                    r["words"] = raw
                    f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":"))+"\n")
                guards.extend(keep)
            except Exception as exc:
                raise RuntimeError(f"{sid} · {exc}") from exc
            if len(seen) % 200 == 0 or len(seen) == len(chosen):
                f.flush()
                tick(f"Eşgüdüm · {len(seen)}/{len(chosen)} TRAIN kaydı")
    require(seen == chosen.keys(), "Eksik TRAIN cümlesi")
    (out/"kontroller.json").write_text(json.dumps(guards, ensure_ascii=False, indent=2)+"\n", encoding="utf8")


def stats(rows):
    return dict(n=len(rows), unique=len({(r["signature"], *r["slot"]) for r in rows}),
                sentences=len({r["sid"] for r in rows}), contents=len({r["signature"] for r in rows}),
                documents=len({r["document"] for r in rows}),
                roots=len({v for r in rows for v in r["gen"]+r["heads"]}))


def clean(value):
    text = str(value)
    if text.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + text
    return text


def summarize(out, checks):
    from .rapor import LABELS, SIDES
    rows = list(lines(out/"baglar.jsonl"))
    guards = read(out/"kontroller.json")
    inventory = read(HERE/"preparation.json")["inventory"]
    totals = stats(rows)
    expected = read(PREV/"kosu_incelemesi.json")["coordination_only"]
    require(all(totals[k] == n for k, n in inventory["target"].items())
            and totals["roots"] == expected["union"], "Sayım paydası")
    for field, items in (("targets", rows), ("controls", guards)):
        wanted = {tuple(p) for r in read(HERE/"adresler.json") for p in r[field]}
        require(len(wanted) == len(items) and {tuple(r["addresses"]) for r in items} == wanted
                and all(not r["applied"] for r in items), field)
    require(sum(r["local"] for r in rows) == inventory["local"] and
            sum(r["old"]["ek"] == "hypothesis" for r in guards) == 23, "Yerel ve ayrı kontroller")
    group = {k: stats([r for r in rows if r["category"] == k]) for k in LABELS}
    require(sum(v["n"] for v in group.values()) == totals["n"], "Sınıflar")
    candidates = [r for r in rows if r["candidate"]]
    strong = [r for r in rows if r["unanimous"]]
    loose = [r for r in rows if r["trial"]["ek"] == "hypothesis"]
    require(all(r["trial"]["ek"] == "hypothesis" for r in candidates) and
            all(r["candidate"] for r in strong), "Kapsam sırası")
    matched = Counter(r["direction"] for r in candidates if r["category"] == "parallel")
    require(matched["left"] == matched["right"], "İki taraflı eşleşme")
    sample = defaultdict(list)
    for r in rows:
        if len(sample[r["category"]]) < 2:
            lo = min(r["i"], *(m["index"] for m in r["margins"]))
            hi = max(r["j"], *(m["index"] for m in r["margins"]))
            text = " ".join(r["words"][max(0,lo-3):hi+4])
            sample[r["category"]].append(dict(address=r["addresses"], text=text))
    with (out/"inceleme.tsv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(["Tamlayan","Baş","Öbek","Bağlaç","Yön","Yorum","TK","ZED","EK",
                         "İnceleme adayı","Tüm yollar uyumlu aday","Dışlama","Cümle"])
        for r in rows:
            writer.writerow([clean(x) for x in [*r["addresses"],r["phrase"],
                " / ".join(m["raw"] for m in r["margins"]),SIDES[r["direction"]],LABELS[r["category"]],
                *[r["trial"][k] for k in ("tk","zed","ek")],
                "evet" if r["candidate"] else "hayır","evet" if r["unanimous"] else "hayır",
                " ".join(r["excluded"]), " ".join(r["words"])]])
    anchor, = [r for r in rows if r["addresses"] == ["2.1.3367/0", "2.1.3367/1"]]
    return dict(phase="P425", totals=totals, checks=checks, classes=group, samples=sample,
          sides=Counter(r["direction"] for r in rows),
          forms=Counter(m["form"] for r in rows for m in r["margins"]),
          marker_types=Counter(m["certainty"] for r in rows for m in r["margins"]),
          directions_by_class={k: Counter(r["direction"] for r in rows if r["category"]==k) for k in LABELS},
          exclusions=Counter(x for r in rows for x in r["excluded"]),
          earlier_rivals=stats([r for r in rows if r["rivals"]]),
          earlier_scope=Counter(x for r in rows for x in r["lifted"]),
          paired_units=sum(r["direction"] == "right" and r["category"] == "parallel" for r in candidates),
          trial={k: Counter(r["trial"][k] for r in rows) for k in ("tk","zed","ek")},
          loose=stats(loose), candidates=stats(candidates), unanimous=stats(strong),
          candidate_classes=Counter(r["category"] for r in candidates),
          local=stats([r for r in rows if r["local"]]), local_candidates=sum(r["local"] for r in candidates),
          guards=Counter(r["old"]["ek"] for r in guards),
          anchor={k:anchor[k] for k in ("addresses","category","trial","candidate","excluded")},
          applied=False, agent_draft=True, independent_evaluation=False,
          training_applied=False, production_changed=False, sealed_test_used=False)
