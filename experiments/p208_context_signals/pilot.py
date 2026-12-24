"""Paired TRAIN diagnostic on the frozen P207 inventories."""
from collections import Counter, defaultdict
import gzip
import json

from stable_p21 import ROOT, digest, verify_lock
from .lexicon import BASE, build, fingerprint, unmark
from .signals import Peers, decide, root, view

ARCHIVE = ROOT / "experiments/p207_informal_names/runs/20261206T095410221221Z"
PARENT = ROOT / "experiments/p185_plural_owner/runs/20261201T144819024492Z"
OUTPUTS = ("run.json", "decisions.jsonl", "by-form.json", "result.json", "SONUC.md")
ARMS = ("person", "coordination", "combined", "capital", "connector")
POSITIVE = "controlled_proper"
NEGATIVE = "natural_common"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def verify():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P208 girdisi değişti " + name)
    verify_lock()
    for directory in (ARCHIVE, PARENT):
        receipt = read(directory / "receipt.json")
        if receipt["preparation"] != digest(directory.parents[1] / "preparation.json"):
            raise ValueError("Kaynak hazırlığı uyuşmuyor " + str(directory))
        for name, expected in receipt["outputs"].items():
            if digest(directory / name) != expected:
                raise ValueError("Kaynak çıktısı uyuşmuyor " + name)
    origin, parent = read(ARCHIVE / "result.json"), read(PARENT / "result.json")
    if [origin[k] for k in ("a1", "a3", "a2")] != [parent[k] for k in ("a1", "a3", "gate")]:
        raise ValueError("P207 ile P185 A1/A3/A2 kimlikleri uyuşmuyor")
    return digest(prep)


def records(name):
    with gzip.open(ARCHIVE / name, "rt", encoding="utf8") as stream:
        for line in stream:
            yield json.loads(line)


def cohort():
    observed = defaultdict(set)
    for r in records("observations.jsonl.gz"):
        observed[r["input"]].add((r["panel"], r["outcome"]))
    signature = {(POSITIVE, "recovered"), (NEGATIVE, "false_open")}
    words = {w for w, labels in observed.items() if labels == signature}
    rows = [r for r in records("observations.jsonl.gz") if r["input"] in words]
    panels = Counter(r["panel"] for r in rows)
    if (len(words), panels[POSITIVE], panels[NEGATIVE]) != (56, 105, 208):
        raise ValueError("P207 ortak yazım paneli değişti")
    if len({(r["document"], r["id"], r["token"]) for r in rows}) != len(rows):
        raise ValueError("Yinelenen kaynak konumu")
    pools = {}
    for p in records("paths.jsonl.gz"):
        w = p["input"]
        if w not in words:
            continue
        if w in pools or not (p["complete"] and p["baseline_complete"]):
            raise ValueError("Eksik veya tekrarlı aday envanteri " + w)
        baseline = set(p["baseline_keys"])
        common = {k for k in baseline if root(k)[1] == json.loads(k)[3] == "NOUN"}
        ids = defaultdict(set)
        for v in p["variants"]:
            if v["key"] not in baseline:
                if unmark(v["spelling"]) != w or root(v["key"])[1] != "PROPN" or not v["ids"]:
                    raise ValueError("Kaynak özel ad yolu uyuşmuyor " + w)
                ids[v["key"]].add(tuple(v["ids"]))
        pools[w] = dict(noun=sorted(common), proper={k:sorted(s) for k, s in ids.items()})
    if words != pools.keys():
        raise ValueError("Yazım envanteri eksik")
    for r in rows:
        proper = r["panel"] == POSITIVE
        if (not r["complete"] or r["raw"] != r["text"][r["start"]:r["end"]] or
                (proper and (r.get("physical_outcome") != "recovered" or
                             r["reference"] not in pools[r["input"]]["proper"]))):
            raise ValueError("Konum ve tam yol tanığı uyuşmuyor " + str(r["id"]))
    return rows, pools


class NeighborAnalyzer:
    def __init__(self):
        self.analyzer = None

    def __call__(self, raw):
        if self.analyzer is None:
            from typed_candidates_p21 import Analyzer
            self.analyzer = Analyzer()
        native = self.analyzer.candidates(raw)
        if not native["search_complete"]:
            return ()
        return {root(p["key"]) for p in native["paths"] if p["final_pos"] == p["root_pos"]}


def tally(counts, gold, response, pool):
    tag = root(gold)[1]
    stance, keys = response["stance"], response["keys"]
    counts[tag] += 1
    counts[tag + "/" + stance] += 1
    if stance not in {"PROPN", "NOUN"}:
        return
    if len(keys) == 1:
        correct = keys[0] == gold
        counts["single_correct" if correct else "single_wrong"] += 1
        if correct and tag == "PROPN" and len(pool["proper"][gold]) == 1:
            counts["one_physical_proper_correct"] += 1
    else:
        counts["multiple"] += 1
        counts["multiple_with_reference"] += int(gold in keys)


def counters():
    return {a:Counter() for a in ARMS}


def measure(rows, pools, lex, peers, out):
    totals = counters()
    per_form = {w:counters() for w in sorted(pools)}
    per_doc = {}
    agreement = Counter()
    kinds = defaultdict(Counter)
    examples = defaultdict(list)
    with (out / "decisions.jsonl").open("w", encoding="utf8") as trace:
        for r in rows:
            w, doc = r["input"], r["document"]
            pool = pools[w]
            left, right = view(r["text"], r["start"], r["end"], w)
            decisions = decide(left, right, pool["noun"] + list(pool["proper"]), lex, peers)
            gold = r["reference"]
            if doc not in per_doc:
                per_doc[doc] = counters()
            for arm, decision in decisions.items():
                for block in (totals, per_form[w], per_doc[doc]):
                    tally(block[arm], gold, decision, pool)
                if arm in {"person", "coordination"} and decision["evidence"]:
                    tag, stance = root(gold)[1], decision["stance"]
                    kinds[(arm, decision["reason"])][tag + "/" + stance] += 1
                    bucket = examples[(arm, tag, stance)]
                    if len(bucket) < 2 and all(e["input"] != w for e in bucket):
                        context = " ".join((*left[-8:], "[" + w + "]", *right[:8]))
                        witnesses = [e.get("anchor", e.get("peer", "")) for e in decision["evidence"]]
                        bucket.append(dict(input=w, context=context, witnesses=witnesses, sentence=r["id"]))
            agreement[" / ".join((root(gold)[1], decisions["person"]["stance"],
                                  decisions["coordination"]["stance"]))] += 1
            audit = {k:r[k] for k in ("document","id","token","panel","input","text","start","end","reference")}
            trace.write(json.dumps(dict(**audit, decisions=decisions), ensure_ascii=False) + "\n")
    spread = {}
    for arm in ARMS:
        differences = []
        paired = 0
        for block in per_form.values():
            c = block[arm]
            differences.append(c["PROPN/PROPN"] / c["PROPN"] - c["NOUN/PROPN"] / c["NOUN"])
            paired += int(c["PROPN/PROPN"] > 0 and c["NOUN/NOUN"] > 0)
        spread[arm] = dict(macro_gap_pp=round(100 * sum(differences) / len(differences), 2),
                           both_classes_correct_forms=paired,
                           positive_docs=sum(b[arm]["PROPN/PROPN"] > 0 for b in per_doc.values()),
                           false_positive_docs=sum(b[arm]["NOUN/PROPN"] > 0 for b in per_doc.values()))
    by_form = {w:dict(inventory=pools[w], counts=block) for w, block in per_form.items()}
    (out / "by-form.json").write_text(json.dumps(by_form, ensure_ascii=False, indent=2), encoding="utf8")
    return dict(totals=totals, spread=spread, agreement=agreement, documents=per_doc,
                mechanisms=[dict(arm=a, reason=s, counts=c) for (a,s),c in sorted(kinds.items())],
                examples=[dict(arm=a, reference=t, stance=s, items=items)
                          for (a,t,s),items in sorted(examples.items())],
                forms=len(pools), rows=len(rows),
                noun_reference_missing=sum(root(r["reference"])[1]=="NOUN" and
                    r["reference"] not in pools[r["input"]]["noun"] for r in rows))


def execute(out, tick):
    tick("P207 kayıtlarından iki taraflı 56 yazım ve fiziksel yol denetimi")
    rows, pools = cohort()
    tick("Yerel ad ve öğe sözlükleri, örtüşen UD TRAIN belgelerinin ayrılması")
    lex, provenance = build({fingerprint(r["text"]) for r in rows})
    tick("Aynı 313 konumda iki işaret, birleşimleri ve yüzey kontrolleri")
    result = measure(rows, pools, lex, Peers(lex, NeighborAnalyzer()), out)
    return dict(**result, lexical_sources=provenance, p207_run=ARCHIVE.name,
                p185={k:read(PARENT / "result.json")[k] for k in ("a1","a3","gate")})
