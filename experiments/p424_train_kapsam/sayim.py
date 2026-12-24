"""Sayım ikinci geçişte yapılır. Arşiv ve tekrar bilgisi karar üretimine girmez."""
from collections import Counter, defaultdict
import json

from .hazirla import RUN, CARDS, P418, read, require

GENERAL = ("p418", "rf_open", "tk_open", "zed_open", "ek_open")
FUNNEL = ("adjacent", "linked", "reviewable", "eligible", "open", "parallel", "person", "changed")
OTHER = ("dual", "signal", "signal_blocked", "signal_held", "without_prior", "without_cards",
         "new_changed", "new_change_no_card")


def lines(file):
    with file.open(encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


class Count:
    def __init__(self):
        self.n = 0
        self.sentences, self.contents, self.docs, self.unique = set(), set(), set(), set()
        self.roots = {key: Counter() for key in ("gen", "bare", "heads")}

    def add(self, row, r):
        self.n += 1
        self.sentences.add(row["sid"])
        self.contents.add(row["signature"])
        self.docs.add(row["document"])
        slot = r["slot"]
        self.unique.add((row["signature"], tuple(slot) if isinstance(slot, list) else slot))
        for key, counter in self.roots.items():
            counter.update(set(r.get(key, [])))

    def summary(self):
        return dict(n=self.n, unique=len(self.unique), sentences=len(self.sentences),
                    contents=len(self.contents), documents=len(self.docs),
                    **{key: len(v) for key, v in self.roots.items()})


def stages(item, edge):
    result = ["adjacent"]
    if not edge:
        return result, "no_link"
    result.append("linked")
    if edge["rf"] != "hypothesis":
        return result, edge["rf"]
    result.append("reviewable")
    if not item["eligible"]:
        return result, "other_tk"
    result.append("eligible")
    if edge["zed"] != "hypothesis":
        return result, "held"
    result.append("open")
    o = item["observation"]
    if o["E"] is not True:
        return result, "no_parallel" if o["E"] is False else "unavailable"
    result.append("parallel")
    if o["K"] == "unknown":
        return result, "no_person"
    result.append("person")
    if edge["ek"] == edge["zed"]:
        return result, "compatible"
    require(o["EK"] == "split_weaker" and edge["ek"] == "defer", "Karar farkı")
    result.append("changed")
    return result, "changed"


def history(path):
    cards = {p for card in lines(CARDS) for p in card["positions"]}
    old = {(r["owner"], r["head"]): r for r in lines(RUN/"baglar.jsonl")
           if r["kind"] == "edge" and r["source"] == "P420"}
    source = read(P418.parent / "p422_belirtisiz_tamlama/kesitler.json")
    excerpts = set(source)
    anchors = {(k, v["start"]): "T+" if k == "2.1.3367" else k for k, v in source.items()}
    anchors.update({(r["sid"], int(r["owner"].split("/")[-1])): r["sid"]
                    for r in old.values() if r["observation"]})
    pilot = {s["sid"] for s in read(P418 / "metinler.json")}
    require(len(old) == 196 and len(pilot) == 97 and len(excerpts) == 2, "P418 ve TRAIN geçmişi")
    prior = pilot | excerpts
    signatures = {r["sid"]: r["signature"] for r in lines(path) if r["sid"] in prior}
    require(signatures.keys() == prior, "TRAIN geçmiş adresleri")
    return cards, old, pilot, prior, set(signatures.values()), anchors


def summarize(out, inventory, checks):
    path = out / "tarama.jsonl"
    cards, old, pilot, prior, prior_signatures, anchors = history(path)
    known = read(RUN / "result.json")["observations"]
    comparisons = {tag: dict(sid=sid, i=i, found=False) for (sid, i), tag in anchors.items()}
    counters = {k: Count() for k in GENERAL + FUNNEL + OTHER}
    docs, contents, ids = set(), Counter(), set()
    seen, mismatches = set(), []
    losses, blocks, signals, barriers = Counter(), Counter(), Counter(), Counter()
    cuts, coverage, history_counts = Counter(), Counter(), Counter()
    stage_states = defaultdict(Counter)
    examples = defaultdict(list)
    tokens = 0
    with (out / "adaylar.jsonl").open("w", encoding="utf8", newline="\n") as dest:
        for row in lines(path):
            sid, sig = row["sid"], row["signature"]
            require(sid not in ids and not row["applied"], sid)
            ids.add(sid)
            docs.add(row["document"])
            contents[sig] += 1
            tokens += row["tokens"]
            coverage.update(row["counts"])
            for entry in row["dual"]:
                counters["dual"].add(row, entry)
            edges = {(r["i"], r["j"]): r for r in row["edges"]}
            require(len(edges) == len(row["edges"]), sid)
            for (i, j), e in edges.items():
                key = (f"{sid}/{i}", f"{sid}/{j}")
                counters["p418"].add(row, e)
                stage_states["p418"][e["p418"]] += 1
                for stage in ("rf", "tk", "zed", "ek"):
                    stage_states[stage][e[stage]] += 1
                    if e[stage] in {"hypothesis", "supported"}:
                        counters[stage+"_open"].add(row, e)
                if sid in pilot:
                    seen.add(key)
                    before = old.get(key, {})
                    prev = before.get("baseline", {})
                    if (e["tk"], e["zed"], e["ek"]) != (prev.get("TK"), prev.get("ZED"), before.get("shadow")):
                        mismatches.append(list(key))
            for item in row["local"]:
                i, j = item["i"], item["j"]
                addresses = (f"{sid}/{i}", f"{sid}/{j}")
                e = edges.get((i, j))
                progress, stop = stages(item, e)
                for name in progress:
                    counters[name].add(row, item)
                losses[stop] += 1
                if stop == "blocked":
                    blocks.update(e["remaining"])
                if stop == "no_person":
                    cuts[item["observation"]["predicate"]["reason"]] += 1
                sig_type = item["observation"]["EK"]
                tag = anchors.get((sid, i))
                if tag:
                    sigs = {k: item["observation"][k] for k in ("E", "K", "EK")}
                    comparisons[tag].update(found=True, stop=stop, observed=sigs,
                        previous={k: known[tag][k] for k in sigs},
                        matches=all(known[tag][k] == v for k, v in sigs.items()))
                signals[sig_type] += 1
                if sig_type == "split_weaker":
                    counters["signal"].add(row, item)
                    if stop in ("blocked", "no_link"):
                        counters["signal_blocked"].add(row, item)
                        barriers.update(e["remaining"] if e else ["no_link"])
                    elif stop != "changed":
                        counters["signal_held"].add(row, item)
                prior_content = sig in prior_signatures
                on_card = any(p in cards for p in addresses)
                tags = dict(prior_sid=sid in prior, prior_content=prior_content, old_pair=addresses in old,
                            owner_card=addresses[0] in cards, head_card=addresses[1] in cards)
                history_counts.update(k for k, v in tags.items() if v)
                if not prior_content:
                    counters["without_prior"].add(row, item)
                    if stop == "changed":
                        counters["new_changed"].add(row, item)
                    if not on_card:
                        counters["without_cards"].add(row, item)
                        if stop == "changed":
                            counters["new_change_no_card"].add(row, item)
                if len(examples[stop]) < 3:
                    examples[stop].append(dict(address=list(addresses), phrase=" ".join(item["phrase"])))
                dest.write(json.dumps(dict(sid=sid, document=row["document"], signature=sig,
                        addresses=addresses, local=item, edge=e, history=tags, stages=progress, stop=stop,
                        applied=False), ensure_ascii=False, separators=(",", ":")) + "\n")
    counts = {k: v.summary() for k, v in counters.items()}
    n = {k: v["n"] for k, v in counts.items()}
    require(sum(losses.values()) == sum(signals.values()) == n["adjacent"], "Yerel kapsam toplamı")
    require(all(n[a] >= n[b] for a, b in zip(FUNNEL, FUNNEL[1:])), "Aşama sırası")
    require(n["signal"] == n["changed"] + n["signal_held"] + n["signal_blocked"], "Tanık ayrımı")
    require(n["zed_open"] - n["ek_open"] == n["changed"] and
            n["changed"] == losses["changed"], "Karar farkları")
    require(tokens == sum(coverage.values()) and dict(coverage) == inventory["positions"], "Konum toplamı")
    missing = sorted(set(old) - seen)
    regression = dict(reference=len(old), observed=len(seen), missing=missing, differences=mismatches,
                      exact=not missing and not mismatches and seen == old.keys())
    totals = dict(sentences=len(ids), tokens=tokens, documents=len(docs), unique_contents=len(contents),
                  duplicate_rows=len(ids)-len(contents), repeated_contents=sum(v > 1 for v in contents.values()))
    summary = dict(phase="P424", totals=totals, inventory=inventory, checks=checks, counts=counts,
          states=stage_states, stops=losses, reasons=blocks, signal_barriers=barriers, signals=signals,
          no_person=cuts, history=history_counts, prior_sentences=len(prior), prior_contents=len(prior_signatures),
          regression=regression, anchors=comparisons, examples=examples, applied=False, production_changed=False,
          training_applied=False, agent_draft=True, independent_evaluation=False, sealed_test_used=False)
    roots = {k: {label: dict(sorted(c.items())) for label, c in v.roots.items()} for k, v in counters.items()}
    return summary, roots
