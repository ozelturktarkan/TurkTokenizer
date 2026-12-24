"""Ana TRAIN üzerinde etiket, kart ve önceki karar okumayan tarama geçişi."""
from collections import Counter
import gzip
import json

from context_p21 import source_view, signature
from experiments.p418_tamlayan_tamlanan.bag import connect, stream_from_plan, THIRD, lower
from experiments.p419_bas_ve_fiilimsi.kapsam import assess
from experiments.p420_tamlayan_turu_kisi.uyum import parse, review, paths, exact_nouns
from experiments.p422_belirtisiz_tamlama.baglam import Unit, inspect, decide
from experiments.p423_obek_siniri_kisi.sinir import observe

from .hazirla import HERE, P418, PARENT, DELTA, TRAIN, CONTROL_FILE, read, require


def load_cache(expected, tick):
    data = {}
    sizes = {}
    for source, filename in (("parent", PARENT), ("delta", DELTA)):
        seen = set()
        with gzip.open(filename, "rb") as f:
            for line in f:
                row = json.loads(line)
                w = row["raw"]
                require(w not in seen and type(row["search_complete"]) is bool, w)
                seen.add(w)
                # P21 farkı yalnız TRAIN yazımı üzerinde P11 satırının yerine geçer.
                if source == "delta" and w not in data:
                    continue
                data[w] = dict(candidate_keys=tuple(sorted({p["key"] for p in row["paths"]})),
                               search_complete=row["search_complete"], source=source)
        sizes[source] = len(seen)
        require(len(seen) == expected[source], source)
        tick(f"{source} · {len(seen)} kayıt")
    for row in read(P418 / "onbellek.json"):
        item = data[row["raw"]]
        require(list(item["candidate_keys"]) == row["candidate_keys"] and
                item["search_complete"] == row["search_complete"], row["raw"])
    sizes["replaced"] = sum(r["source"] == "delta" for r in data.values())
    return data, sizes


def roots(pairs):
    return sorted({lower(parse(a).lemma) for a, _ in pairs}), sorted({lower(parse(b).lemma) for _, b in pairs})


def alternatives(word):
    # P420.pos_evidence ile aynı yalın ad koşulu. Burada henüz sağ baş aranmıyor.
    bare = exact_nouns(word)
    if not bare:
        return []
    return [(b, p.key) for b in bare for p in paths(word)
            if p.owners & THIRD and lower(parse(b).lemma) != lower(p.lemma)]


def local_scan(words):
    dual, adjacent = [], {}
    for i, word in words.items():
        left = alternatives(word)
        if not left:
            continue
        dual.append(dict(i=i, bare=sorted({lower(parse(b).lemma) for b, _ in left}),
                         gen=sorted({lower(parse(g).lemma) for _, g in left})))
        triples = [[b, g, p.key] for b, g in left for p in paths(words.get(i+1))
                   if p.final == "NOUN" and p.poss in parse(g).owners and p.poss in THIRD
                   and p.events[-1] == p.poss]
        if triples:
            adjacent[i, i+1] = triples
    return dual, adjacent


def sentence(sid, doc, raw, cache, controls):
    plan, bounds, mapping = source_view([{"raw": w} for w in raw])
    stream = list(stream_from_plan(plan, mapping, sid, cache))
    aligned = {w.position: w for w in stream if w and w.position}
    edges, gaps = connect(stream, controls)
    index = {f"{sid}/{i}": i for i in range(len(raw))}
    used, words, seq = Counter(), {}, []
    for position, i in index.items():
        w = aligned.get(position)
        if position in controls:
            code = "control"
        elif w is None:
            code = "not_mapped" if bounds[i][2] is None else "non_morph"
        elif w.raw not in cache:
            code = "no_cache"
        elif not w.complete:
            code = "incomplete"
        elif not w.keys:
            code = "no_keys"
        else:
            code = "ready"
            if position not in gaps:
                words[i] = w
        used[code] += 1
        seq.append(Unit(raw[i], w.keys if w else (), code == "ready", gaps.get(position, "")))
    dual, adjacent = local_scan(words)
    slots = {}
    for rank, unit in enumerate(u for u in plan.units if u.kind != "LAYOUT"):
        slots[unit.start, unit.end] = rank
    ordinal = {i: slots.get((lo, hi), i) for i, (lo, hi, _) in enumerate(bounds)}
    for entry in dual:
        entry["slot"] = ordinal[entry["i"]]
    by_pair = {(e["owner"], e["head"]): e for e in edges}
    require(len(by_pair) == len(edges), sid)
    compact, focus = {}, {}
    for e in edges:
        a, b = e["owner"], e["head"]
        i, j = index[a], index[b]
        mid = assess(e, edges, aligned, controls)
        rf = mid["modes"]["RF"]
        mid["phrase"] = " ".join(raw[i:j+1])
        first, last = roots(e["support_pairs"])
        item = dict(i=i, j=j, slot=[ordinal[i], ordinal[j]], gen=first, heads=last, p418=e["state"], rf=rf["state"],
                    remaining=rf["remaining"], scope=e["scope"])
        view = None
        if rf["state"] == "hypothesis":
            if [index[p] for p in e["between"]] != list(range(i+1, j)):
                item.update(tk="out_of_scope", reasons=["discontinuous"])
            else:
                view = review(mid, e, by_pair, words, index)
                tk = view["modes"]["TK"]
                item.update(tk=tk["state"], reasons=tk["reasons"])
        else:
            item.update(tk=rf["state"], reasons=rf["remaining"])
        item.update(zed=item["tk"], ek=item["tk"])
        compact[i, j] = item
        if view and view["pos"]["compound"]:
            require((i, j) in adjacent, "P420 yerel önkoşulu " + a)
        if (i, j) in adjacent:
            accepted = view["pos"]["compound"] if view else []
            require(set(map(tuple, accepted)) <= set(map(tuple, adjacent[i, j])), a)
            focus[i, j] = accepted

    details = []
    for (i, j), triples in adjacent.items():
        item = compact.get((i, j))
        live = focus.get((i, j), [])
        # Kapalı çiftlerdeki işaret ayrı bir gözlemdir. Bağ engeli kaldırılmaz.
        info = inspect(seq, j)
        observation = observe(seq, i, j, live or triples, info)
        eligible = bool(item and item["tk"] == "defer" and item["reasons"] == ["bare_compound"])
        if eligible:
            require(live, "Eksik P420 tanığı")
            tk = dict(state=item["tk"], reasons=item["reasons"])
            item["zed"] = decide(tk, info)["ZED"]
            item["ek"] = "defer" if observation["EK"] == "split_weaker" else item["zed"]
        pairs = [(g, h) for _, g, h in triples]
        first, last = roots(pairs)
        # Tam metin yerine konum ve gözlemin dayandığı sıralı adaylar tutulur.
        details.append(dict(i=i, j=j, slot=[ordinal[i], ordinal[j]], phrase=raw[i:j+1], gen=first, heads=last,
                            bare=sorted({lower(parse(b).lemma) for b, _, _ in triples}),
                            raw_pairs=triples, active_pairs=live, eligible=eligible,
                            info=info, observation=observation))
    return dict(sid=sid, document=doc, signature=signature(plan), tokens=len(raw),
                counts=used, gap_counts=Counter(gaps.values()), dual=dual,
                edges=list(compact.values()), local=details, applied=False)


def scan(dest, tick):
    expected = read(HERE / "preparation.json")["inventory"]
    cache, sizes = load_cache(expected, tick)
    separated = read(CONTROL_FILE)["controls"]
    controls = set(separated["spelling"] + separated["no_native_path"])
    require(len(controls) == 55, "Ayrı kontroller")
    processed, seen, counts = set(), set(), Counter()
    with gzip.open(TRAIN, "rb") as f, dest.open("w", encoding="utf8", newline="\n") as out:
        for n, line in enumerate(f, 1):
            data = json.loads(line)
            sid, doc = data["id"], data["document"]
            require(sid and sid not in processed and isinstance(doc, str) and doc, sid)
            processed.add(sid)
            raw = [t["raw"] for t in data["tokens"]]
            seen.update(f"{sid}/{i}" for i in range(len(raw)) if f"{sid}/{i}" in controls)
            try:
                row = sentence(sid, doc, raw, cache, controls)
            except Exception as error:
                raise RuntimeError(f"TRAIN satırı {n} · {sid} · {error}") from error
            counts.update(row["counts"])
            out.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
            if n % 1000 == 0 or n == expected["sentences"]:
                out.flush()
                tick(f"TRAIN · {n}/{expected['sentences']} cümle · {sum(counts.values())} konum")
    require(len(processed) == expected["sentences"] and sum(counts.values()) == expected["tokens"],
            "TRAIN makbuzuyla satır veya konum farkı")
    return dict(cache=sizes, positions=dict(counts),
                controls={k: dict(total=len(v), present=len(set(v) & seen),
                                  absent=sorted(set(v) - seen)) for k, v in separated.items()})
