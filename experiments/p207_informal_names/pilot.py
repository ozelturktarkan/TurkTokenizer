from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path

from context_p21 import source_view, signature
from experiments.p180_bulk_admission.run import read, records
from experiments.p181_path_support.support import TRAIN
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p185_plural_owner import model as p185
from experiments.p185_plural_owner.run import verify as verify_parent
from experiments.p189_context_gate.pilot import P185_RUN
from morphology_p21 import source_path
from path_ranker_p21 import lower
from stable_p21 import ROOT, digest
from .probe import Probe, nominal, unmark

BASE = Path(__file__).resolve().parent
PANELS = ("natural_proper", "controlled_proper", "natural_common")
OUTPUTS = ("run.json", "result.json", "SONUC.md", "observations.jsonl.gz", "paths.jsonl.gz")


def verify():
    prep = BASE/"preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT/name) != expected:
            raise ValueError("P207 girdisi değişti " + name)
    receipt = read(P185_RUN/"receipt.json")
    if verify_parent() != receipt["preparation"] or any(
            digest(P185_RUN/name) != sha for name, sha in receipt["outputs"].items()):
        raise ValueError("P185 makbuzu uyuşmuyor")
    return digest(prep)


def panel(raw, ref):
    pos = ref["root_pos"]
    if pos != ref["final_pos"]:
        return None
    plain = raw.isalpha() and raw == lower(raw)
    if pos == "NOUN" and plain:
        return "natural_common"
    if pos != "PROPN" or not nominal(ref["events"]):
        return None
    if plain:
        return "natural_proper"
    parts = raw.replace("’", "'").split("'")
    if (len(parts) == 2 and parts[0].isalpha() and parts[0].istitle()
            and parts[1].isalpha() and parts[1] == lower(parts[1])):
        return "controlled_proper"
    return None


def inspect(panel_name, gold, observation, anchor=None):
    original, variants, complete = observation
    full_keys = {p.key for p in variants}
    new_keys = full_keys - original.keys
    new_physical = set(variants) - original.proper
    details = dict(complete=complete, original_reference=gold in original.keys,
                   new_paths=len(new_keys), new_physical=len(new_physical))
    if not complete:
        details["outcome"] = "incomplete"
    elif panel_name == "natural_common":
        details["outcome"] = "false_open" if new_keys else "no_false_open"
    elif gold in original.keys:
        details["outcome"] = "already_present"
    else:
        details["outcome"] = "recovered" if gold in new_keys else "missed"
    if anchor is not None:
        physical = {p for p in anchor.proper if p.key == gold}
        if not anchor.complete or not complete:
            exact = "incomplete"
        elif not physical:
            exact = "original_reference_unavailable"
        elif len(physical) > 1:
            exact = "original_physical_ambiguous"
        elif physical & original.proper:
            exact = "already_present"
        else:
            exact = "recovered" if physical & new_physical else "missed"
        details["physical_outcome"] = exact
    return details


def add_counts(counts, detail):
    counts["rows"] += 1
    counts[detail["outcome"]] += 1
    if detail["complete"]:
        counts["new_paths"] += detail["new_paths"]
        counts["new_physical"] += detail["new_physical"]
        counts["original_reference"] += int(detail["original_reference"])
        if detail["outcome"] == "false_open" and detail["original_reference"]:
            counts["false_with_noun"] += 1
    if "physical_outcome" in detail:
        counts["physical_" + detail["physical_outcome"]] += 1


def write_line(stream, obj):
    stream.write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")


def inventory_row(word, observed):
    base, variants, complete = observed
    return dict(input=word, complete=complete, baseline_complete=base.complete, baseline_keys=sorted(base.keys),
                baseline_proper=sorted(base.proper), variants=[
                    dict(key=p.key, ids=p.ids, spelling=variants[p]) for p in sorted(variants)])


def example(probe):
    raw = "tarkana"
    obs = probe.observe(raw)
    rows = inventory_row(raw, obs)
    ref = '["tarkan","PROPN",[["CASE_DAT","-"]],"PROPN"]'
    detail = inspect("controlled_proper", ref, obs, probe.inventory("Tarkan'a"))
    return dict(**rows, reference=ref, **{k:v for k,v in detail.items() if k != "complete"})


def execute(out, tick):
    tick("P185 yükleniyor ve fiziksel özel ad sözlüğü hazırlanıyor")
    runtime = p185.tokenizer()
    saved = read(P185_RUN/"result.json")
    ids = (runtime.a1_contract_id, runtime.scorer.model_id, runtime.gate.model_id)
    if ids != (saved["a1"], saved["a3"], saved["gate"]):
        raise ValueError("P185 A1/A3/A2 kimliği uyuşmuyor")
    probe = Probe(runtime)
    plan = plan_and_verify()
    outside_docs = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    outside_text = set(plan["context_by_id"].values())
    totals = {p:Counter() for p in PANELS}
    datives = {p:Counter() for p in PANELS}
    source, excluded = Counter(), Counter()
    forms_by_panel = defaultdict(Counter)
    emitted = set()
    tick("TRAIN sözcükleri · aynı yazım için aday araması bir kez yapılır")
    with (gzip.open(out/"observations.jsonl.gz", "wt", encoding="utf8", compresslevel=2) as rows_file,
          gzip.open(out/"paths.jsonl.gz", "wt", encoding="utf8", compresslevel=2) as paths_file):
        for n, sent in enumerate(records(TRAIN), 1):
            if sent["document"] in outside_docs:
                raise ValueError("Değerlendirme belgesi TRAIN içine girdi")
            tokens = sent["tokens"]
            ctx, bounds, _ = source_view(tokens)
            source["sentences"] += 1
            if signature(ctx) in outside_text:
                excluded["overlapping_sentences"] += 1
                continue
            for i, t in enumerate(tokens):
                source["source_tokens"] += 1
                if not t["gold"] or t["quality_status"] != "ORIGINAL" or t["gold"] != t["original_gold"]:
                    continue
                ref = source_path(t["gold"])
                if not ref or "UNSUPPORTED" in ref["key"] or ref.get("reviewed_expansion"):
                    continue
                raw = t["raw"]
                group = panel(raw, ref)
                if not group:
                    continue
                start, end, unit = bounds[i]
                if unit is None or ctx.units[unit].kind != "WORD":
                    excluded[group + "_unaligned"] += 1
                    continue
                if group != "natural_common" and ref["root"] not in probe.lemmas:
                    excluded[group + "_unknown_root"] += 1
                    continue
                word = unmark(raw)
                observed = probe.observe(word)
                if word not in emitted:
                    write_line(paths_file, inventory_row(word, observed))
                    emitted.add(word)
                anchor = probe.inventory(raw) if group == "controlled_proper" else None
                detail = inspect(group, ref["key"], observed, anchor)
                add_counts(totals[group], detail)
                if ("CASE_DAT", "-") in map(tuple, ref["events"]):
                    add_counts(datives[group], detail)
                forms_by_panel[group][word] += 1
                write_line(rows_file, dict(panel=group, document=sent["document"], id=sent["id"], token=i,
                           start=start, end=end, text=ctx.text, raw=raw, input=word, source_tag=t["gold"],
                           reference=ref["key"], **detail))
            if n % 500 == 0:
                tick(f"TRAIN · {n} cümle · {len(emitted)} farklı yazım")
    if not totals["controlled_proper"]["rows"] or not totals["natural_common"]["rows"]:
        raise ValueError("Kesme işaretli kaynak veya cins isim paneli boş")
    for group, counts in totals.items():
        valid = ("false_open", "no_false_open") if group == "natural_common" else ("already_present", "recovered", "missed")
        if counts["rows"] != sum(counts[k] for k in (*valid, "incomplete")):
            raise ValueError("Panel paydası uyuşmuyor " + group)
    proper_words = set(forms_by_panel["natural_proper"]) | set(forms_by_panel["controlled_proper"])
    shared = proper_words.intersection(forms_by_panel["natural_common"])
    shared_counts = Counter()
    for word in shared:
        original, variants, complete = probe.observe(word)
        count = forms_by_panel["natural_common"][word]
        shared_counts["rows"] += count
        if not complete:
            shared_counts["incomplete"] += count
        elif any(p.key not in original.keys for p in variants):
            shared_counts["false_open"] += count
    return dict(a1=ids[0], a3=ids[1], a2=ids[2], source=source, excluded=excluded, totals=totals, datives=datives,
                unique={g:len(forms_by_panel[g]) for g in PANELS}, shared_forms=len(shared), shared=shared_counts,
                names=len(probe.lemmas), diagnostic=example(probe))
