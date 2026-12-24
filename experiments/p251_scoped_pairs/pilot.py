"""P251 regression, with no model fitting or threshold changes."""
from collections import Counter, defaultdict
import gzip
import json

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from stable_p21 import digest
from .compare import compare, load_router
from .material import BASE, P250, panel, previous, verify_inputs

OUTPUTS = previous.OUTPUTS
BATCH = 50


def verify():
    previous.verify()
    return verify_inputs()


def batches(out, tick, models, items):
    root = out / "batches"
    root.mkdir(exist_ok=True)
    prep = read(out / "run.json")["preparation"]
    for start in range(0, len(items), BATCH):
        chunk = items[start:start+BATCH]
        path = root / f"{start:05d}.json.gz"
        marker = path.with_suffix(".sha.json")
        if marker.exists():
            info = read(marker)
            if (info["preparation"] != prep or info["start"] != start or info["size"] != len(chunk)
                    or info["sha256"] != digest(path)):
                raise ValueError("P251 ara kayıt bütünlüğü bozuk " + path.name)
        else:
            temp = path.with_suffix(".tmp")
            with gzip.open(temp, "wt", encoding="utf8", compresslevel=3) as f:
                for item in chunk:
                    result = compare(*models, item)
                    f.write(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n")
            temp.replace(path)
            atomic_json(marker, dict(preparation=prep, start=start, size=len(chunk), sha256=digest(path)))
        tick(f"P251 · {start+len(chunk)}/{len(items)} farklı metin kaydedildi")
        with gzip.open(path, "rt", encoding="utf8") as f:
            for line, item in zip(f, chunk, strict=True):
                record = json.loads(line)
                if record["text"] != item["text"]:
                    raise ValueError("P251 ara kayıt sırası farklı")
                yield record, line


def physical_key(state):
    if "parts" in state:
        return [(p["route"], p["ids"]) for p in state["parts"]]
    return state["route"], state["ids"]


def summarize(records, out, layers):
    totals = {k:Counter(words=0, correct=0, wrong=0, unknown=0, bpe=0, split=0, partial_morph=0)
              for k in ("P185", "P249", "P251")}
    tr = {k:Counter() for k in ("P185", "P249")}
    cohorts, docs, panels = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    flows, new_wrong_a1, cache = Counter(), Counter(), Counter()
    review, checks, routed = [], [], []
    with gzip.open(out / "paired.jsonl.gz", "wt", encoding="utf8", compresslevel=4) as stream:
        for r, line in records:
            stream.write(line)
            cache["cached_texts" if r["cached"] else "live_texts"] += 1
            cache["cached_words" if r["cached"] else "live_words"] += len(r["dev"])
            cache["dev_physical"] += len(r["changes"]) if r["dev"] else 0
            if r["routed"] or r["blocked"]:
                routed.append({k:r[k] for k in ("text","routed","blocked","changes")})
            for route in r["routed"]:
                flows.update(route["reasons"])
            for w in r["dev"]:
                for k,c in totals.items():
                    c["words"] += 1
                    c[w[k]["state"]] += 1
                    c["partial_morph"] += w[k].get("partial", False)
                a,b,c = (w[k]["state"] for k in ("P185", "P249", "P251"))
                for name in tr:
                    tr[name][w[name]["state"]+"->"+c] += 1
                if w["owner"] == "P185" and any(w["P251"][k] != v for k,v in w["P185"].items() if k != "score"):
                    raise ValueError("P185 varsayılan kararı değişti " + w["id"])
                if a != "wrong" and c == "wrong":
                    new_wrong_a1[w["a1"]] += 1
                doc = docs[w["document"]]
                doc["words"] += 1
                doc["correct_delta"] += int(c == "correct") - int(a == "correct")
                doc["wrong_delta"] += int(c == "wrong") - int(a == "wrong")
                for key, match in (("lost_436", a == "correct" and b != "correct"),
                                   ("new_wrong_53", a != "wrong" and b == "wrong"),
                                   ("gained_194", a != "correct" and b == "correct"),
                                   ("removed_wrong_26", a == "wrong" and b != "wrong")):
                    if match:
                        cohorts[key][c] += 1
                if (a != b or a != c or c in {"wrong","unknown"} or w["owner"] != "P185"
                        or physical_key(w["P185"]) != physical_key(w["P251"])):
                    review.append(dict(text=r["text"], **w))
            for check in r["checks"]:
                checks.append(dict(text=r["text"], **check))
                family, group = check["family"], check["group"]
                for name in (family, family+"/"+group):
                    m = panels[name]
                    m["total"] += 1
                    m["p250_match"] += check["p250_match"]
                    m["matched"] += check["matched"]
                    m["physical"] += check.get("physical", False)
                    m["regressed"] += check["p250_match"] and not check["matched"]
                    m["restored"] += check["matched"] and not check["p250_match"]
                    if family == "P246":
                        m["unexpected"] += check["unexpected_change"]
                        m["new_adj"] += check["new_adj"]
                        m["lost_adj"] += check["lost_adj"]
                        m["type_conflicts"] += check["new_adj"] and check["source_pos"] not in (None, "ADJ")
                        m["unknown_source"] += check["new_adj"] and check["source_pos"] is None
                    if family == "P249" and group == "target":
                        m["emitted"] += check["noun_emitted"]
                        m["conflicts"] += check["noun_emitted"] and check["source_pos"] != "NOUN"

    frozen = read(P250 / "result.json")["counts"]
    for arm in ("P185", "P249"):
        if dict(totals[arm]) != frozen[arm]:
            raise ValueError("P250 toplamları farklı " + arm)
    if (len(checks), len(docs), totals["P251"]["words"]) != (539, 36, 23478):
        raise ValueError("P251 karşılaştırma paneli eksik")
    sizes = {k:sum(c.values()) for k,c in cohorts.items()}
    if sizes != dict(lost_436=436, new_wrong_53=53, gained_194=194, removed_wrong_26=26):
        raise ValueError("P250 karşılaştırma grupları uyuşmuyor")
    atomic_json(out / "decisions.json", dict(replays=checks, routes=routed))
    atomic_json(out / "review.json", dict(
        new_mismatches=[w for w in review if w["P185"]["state"] != "wrong" and w["P251"]["state"] == "wrong"],
        withdrawn_correct=[w for w in review if w["P185"]["state"] == "correct" and w["P251"]["state"] != "correct"],
        rows=review))
    return dict(phase="P251", baseline="P185", comparison="P249", development_only=True,
                production_selected=False, layers=layers, p250_receipt=digest(P250 / "receipt.json"),
                counts=totals, transitions=tr, cohorts=dict(cohorts), panels=dict(panels), by_document=dict(docs),
                new_wrong_a1=new_wrong_a1, cache=cache, scope_counts=flows)


def execute(out, tick):
    tick("P250 konumları ve eşleştirilmiş karar kayıtları doğrulanıyor")
    items = panel()
    tick("Donmuş P185 ve P249 karar bileşenleri yükleniyor")
    rt = load_router()
    return summarize(batches(out, tick, (rt,), items), out, rt.layers)
