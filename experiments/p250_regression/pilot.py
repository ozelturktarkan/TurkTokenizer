"""Frozen paired regression with atomic, hash-checked batches."""
from collections import Counter, defaultdict
import gzip
import json

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from stable_p21 import digest
from .compare import ARMS, compare, load_models
from .material import BASE, P185, panel, parent, validate, verify_inputs

OUTPUTS = ("run.json", "paired.jsonl.gz", "decisions.json", "review.json", "result.json", "SONUC.md")
BATCH = 50


def verify():
    parent.verify()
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
                raise ValueError("P250 ara kayıt bütünlüğü bozuk " + path.name)
        else:
            temp = path.with_suffix(".tmp")
            with gzip.open(temp, "wt", encoding="utf8", compresslevel=3) as f:
                for item in chunk:
                    result = compare(*models, item)
                    f.write(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n")
            temp.replace(path)
            atomic_json(marker, dict(preparation=prep, start=start, size=len(chunk), sha256=digest(path)))
        tick(f"P250 · {start+len(chunk)}/{len(items)} farklı metin kaydedildi")
        with gzip.open(path, "rt", encoding="utf8") as f:
            for line, item in zip(f, chunk, strict=True):
                record = json.loads(line)
                if record["text"] != item["text"]:
                    raise ValueError("P250 ara kayıt sırası farklı")
                yield record, line


def summarize(records, out, identities):
    counts = {arm:Counter(words=0, correct=0, wrong=0, unknown=0, bpe=0, split=0, partial_morph=0)
              for arm in ARMS}
    transitions, wrong_a1, wrong_new_a1 = Counter(), Counter(), Counter()
    by_doc, replay = defaultdict(Counter), defaultdict(Counter)
    review, replays, changes = [], [], []
    dev_sids, triggered_texts, outside, text_count = set(), 0, 0, 0
    dev_triggers, dev_physical, changed_wrong = 0, 0, 0
    with gzip.open(out / "paired.jsonl.gz", "wt", encoding="utf8", compresslevel=4) as f:
        for record, line in records:
            f.write(line)
            text_count += 1
            triggered_texts += bool(record["triggers"])
            outside += len(record["outside"])
            if record["dev"]:
                dev_triggers += len(record["triggers"])
                dev_physical += len(record["changes"])
            if record["triggers"] or record["differences"]:
                changes.append({k:record[k] for k in ("text", "triggers", "changes", "outside", "differences")})
            for word in record["dev"]:
                dev_sids.add(word["id"])
                for arm in ARMS:
                    c = counts[arm]
                    c["words"] += 1
                    c[word[arm]["state"]] += 1
                    c["partial_morph"] += word[arm].get("partial", False)
                a, b = word["P185"], word["P249"]
                old, new = a["state"], b["state"]
                transitions[old + "->" + new] += 1
                doc = by_doc[word["document"]]
                doc["words"] += 1
                doc["correct_delta"] += int(new == "correct") - int(old == "correct")
                doc["wrong_delta"] += int(new == "wrong") - int(old == "wrong")
                if new == "wrong":
                    wrong_a1[word["a1"]] += 1
                    if old != "wrong":
                        wrong_new_a1[word["a1"]] += 1
                        doc["new_mismatches"] += 1
                if old == new == "wrong" and (a["ids"], a["key"]) != (b["ids"], b["key"]):
                    changed_wrong += 1
                if (old != new or new in {"unknown", "wrong"} or a.get("key") != b.get("key")
                        or a.get("ids") != b.get("ids") or a.get("parts") != b.get("parts")):
                    review.append(dict(text=record["text"], **word))
            for check in record["checks"]:
                replays.append(dict(text=record["text"], **check))
                family, group = check["family"], check["group"]
                for key in (family, family + "/" + group):
                    c = replay[key]
                    c["total"] += 1
                    c["matched"] += check["matched"]
                    if family == "P246":
                        c["unexpected_change"] += check["unexpected_change"]
                        c["new_adj"] += check["new_adj"]
                        c["lost_adj"] += check["lost_adj"]
                        c["source_conflict"] += check["new_adj"] and check["source_pos"] not in (None, "ADJ")
                        c["source_missing"] += check["new_adj"] and check["source_pos"] is None
                    if family == "P249" and group == "target":
                        c["noun_emitted"] += check["noun_emitted"]
                        c["source_conflict"] += check["noun_emitted"] and check["source_pos"] != "NOUN"
    reference = read(P185 / "result.json")["source"]["P185"]
    if (len(dev_sids), len(by_doc), sum(transitions.values()), len(replays)) != (1985, 36, 23478, 539):
        raise ValueError("P250 rapor kapsamı eksik")
    new_wrong = sum(wrong_new_a1.values())
    atomic_json(out / "decisions.json", dict(replays=replays, p249_changes=changes))
    atomic_json(out / "review.json", dict(
        new_mismatches=[w for w in review if w["P185"]["state"] != "wrong" and w["P249"]["state"] == "wrong"],
        withdrawn_correct=[w for w in review if w["P185"]["state"] == "correct" and w["P249"]["state"] != "correct"],
        rows=review))
    return dict(phase="P250", development_only=True, production_selected=False, models=identities,
                texts=text_count, dev_sentences=len(dev_sids), documents=len(by_doc), by_document=dict(by_doc),
                counts=counts, archived_p185=reference, p185_match=dict(counts["P185"]) == reference,
                transitions=transitions, new_wrong=new_wrong, changed_wrong=changed_wrong,
                wrong_a1=wrong_a1, new_wrong_a1=wrong_new_a1, replay=dict(replay),
                dev_triggers=dev_triggers, dev_physical=dev_physical, triggered_texts=triggered_texts,
                outside=outside)


def execute(out, tick):
    tick("DEV kaynak konumları ve önceki paneller denetleniyor")
    items = panel()
    validate(items)
    tick("P185 ve P249 yükleniyor. P248 kararları aynı ilk geçişten alınacak")
    old, new, ids = load_models()
    return summarize(batches(out, tick, (old, new), items), out, ids)
