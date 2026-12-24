"""Join only archived P21 predictions. No ranker, analyzer or gate is instantiated."""
from collections import Counter
import gzip
import json

from context_p21 import prepare_text, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.run import store_marker, verified
from stable_p21 import ROOT, digest, verify_lock
from .material import (ARCHIVE, BASE, P21, P258, PLAN, UNITS, SOURCE, candidates,
                       read, records, training, verify_inputs)
from .audit import analyze, classify
from .report import examples

DATA = ("units.jsonl.gz","archive.json")
OUTPUTS = ("run.json", *DATA, "archive-receipt.json","KOKLER.md","result.json","SONUC.md")


def verify():
    verify_lock()
    return verify_inputs()


def compact(row):
    return {k:row[k] for k in ("id","document","unit","token","text","raw","start","end",
                              "source_alignment","gold_key","reachable","encodable","search_complete")}


def source_index(plan):
    indexed,counts,seen = {},Counter(),set()
    for w in records(SOURCE):
        token = w["id"],w["token"]
        if token in seen or w["document"] not in plan["roles"]:
            raise ValueError("Kaynak konumu yinelenmiş veya kapsam dışı")
        seen.add(token)
        counts[w["runtime_status"]] += 1
        if w["runtime_status"] == "EXACT_MORPH":
            loc = w["id"],w["unit"]
            if loc in indexed:
                raise ValueError("Yinelenen tam sözcük")
            indexed[loc] = (w["token"],w["start"],w["end"],w["raw"],w["gold_key"],w["correct"],w["reachable"])
    return indexed, dict(counts)


def extract(out,tick):
    plan = read(PLAN)
    tick("P259 · 220 belgenin ve P17 eğitim örneklerinin yüzey biçimleri")
    exposure,contexts,written,info = training(plan,tick)
    tick("P259 · P21 eğitim maskesi ve kayıtlı kanonik aday kümeleri")
    held,info["fit_examples"] = candidates(plan,exposure,contexts)
    info["held_candidate_records"] = len(held)
    index,info["source_counts"] = source_index(plan)
    counts = read(ARCHIVE)["models"]["aligned"]["counts"]
    outside = set(plan["excluded_cross_inner_context_signatures"] + plan["excluded_external_context_signatures"])
    tick("P259 · 51 iç belgedeki arşiv kararları okunuyor")
    sentences,docs,locations = {},set(),set()
    total = hits = unknown = unaligned = written_overlap = 0
    tmp = out / "units.jsonl.gz.tmp"
    with gzip.open(tmp,"wt",encoding="utf8",compresslevel=4) as stream:
        for row in records(UNITS):
            sid,doc = row["id"],row["document"]
            loc = sid,row["unit"]
            text = row["text"]
            if loc in locations or doc not in plan["roles"] or text[row["start"]:row["end"]] != row["raw"]:
                raise ValueError("Birim tekrarı, belge veya metin sınırı farklı " + sid)
            locations.add(loc)
            docs.add(doc)
            if sid not in sentences:
                sig = signature(prepare_text(text))
                if sig in contexts or sig in outside:
                    raise ValueError("İç eğitim bağlamıyla çakışma " + sid)
                sentences[sid] = doc,text,sig
            old_doc,old_text,sig = sentences[sid]
            if (old_doc,old_text) != (doc,text):
                raise ValueError("Aynı kimlikte farklı metin " + sid)
            if row["source_alignment"]=="EXACT_WORD" and any(ch.isalnum() for ch in row["raw"]):
                raw_record = (row["token"],row["start"],row["end"],row["raw"],row["gold_key"],
                              row["correct"],row["reachable"])
                if index.pop(loc,None) != raw_record:
                    raise ValueError("Kaynak ve iç birim kaydı farklı " + sid)
            meta = held.pop(loc,None)
            if meta and meta["context_signature"] != sig:
                raise ValueError("Aday kaydının bağlamı farklı " + sid)
            record = classify(row,exposure,meta)
            if sig in written:
                written_overlap += 1
                if record["eligible"]:
                    record.update(eligible=False,outcome="authored_overlap")
            record.update(compact(row),role=plan["roles"][doc],signature=sig,
                          boundary_allowed=row["boundary"]["allowed"],boundary_reason=row["boundary"]["reason"],
                          typed_root=json.dumps([record.get("root"),record.get("root_pos")],ensure_ascii=False))
            if record["competition"] or record["difference"] == "root_pos_same_end":
                record["candidate_keys"] = meta["keys"] if meta else None
            stream.write(json.dumps(record,ensure_ascii=False,separators=(",",":"))+"\n")
            hits += int(row["correct"])
            unknown += not row["source_label_resolved"]
            unaligned += row["source_alignment"]=="UNALIGNED_UNIT"
            total += 1
            if total % 5000 == 0:
                tick(f"P259 · {total}/{counts['units']} birim")
    actual = dict(units=total,source_words=sum(info["source_counts"].values()),selected_correct_units=hits,
                  unknown_units=unknown,unaligned_units=unaligned)
    if actual != counts or index or held or docs != set(plan["roles"]):
        raise ValueError(f"P21 iç kapsamı eksik {actual}, kalan kaynak {len(index)}, aday {len(held)}")
    info.update(counts=actual,held_docs=len(docs),sentences=len(sentences),authored_overlap_units=written_overlap,
                inner_weights=digest(P21 / "inner-weights.npy"),
                a1=read(ROOT/"releases/p21-stable/lock.json")["a1_contract_id"])
    tmp.replace(out / DATA[0])
    atomic_json(out / DATA[1],info)


def check_anchors(rows):
    lookup = {(r["id"],r["unit"]):r for r in rows}
    anchors = read(P258 / "cases.json")["rows"]
    tracked,prior_new,reincluded = [],[],[]
    for c in anchors:
        target = lookup[c["id"],c["unit"]]
        right = lookup[c["id"],c["right_unit"]]
        if (any(target[k]!=c[k] for k in ("document","text","start","raw","selected_key","gold_key","signature"))
                or (right["raw"],right["selected_key"],right["gold_key"],right["reachable"])
                != (c["right"],c["right_key"],c["right_gold_key"],c["right_reachable"])):
            raise ValueError("P258 kararı değişmiş " + c["id"])
        if c["exposure"]=="no_form":
            prior_new.append(c["n"])
            if right["seen"] or not right["eligible"]:
                reincluded.append(c["n"])
        if c["n"] in (15,28,53):
            if (right["difference"] != "root_pos_same_end" or not right["competition"]
                    or set(right["candidate_keys"]) != set(c["right_archived_candidates"])):
                raise ValueError("P258 kök türü karşılaştırması eksik")
            tracked.append(dict(n=c["n"],id=c["id"],unit=right["unit"],raw=right["raw"],seen=right["seen"]))
    if len(anchors)!=160 or len(tracked)!=3 or len(prior_new)!=15:
        raise ValueError("P258 bağlam kapsamı eksik")
    return dict(targets=len(anchors),prior_new=prior_new,outside_new_scope=reincluded,root_cases=tracked)


def execute(out,tick):
    prep = read(out / "run.json")["preparation"]
    marker = out / "archive-receipt.json"
    if not marker.exists():
        extract(out,tick)
        store_marker(marker,prep,[out / name for name in DATA])
    verified(marker,prep,DATA)
    tick("P259 · P258 bağlamları, tek ve çok adaylar, biçim ve belge ortalamaları")
    rows = list(records(out / DATA[0]))
    anchors = check_anchors(rows)
    summary = analyze(rows)
    info = read(out / DATA[1])
    if summary["total_units"] != info["counts"]["units"]:
        raise ValueError("P259 paydası eksik")
    tick("P259 · Kök türü ve ek dizisi uyuşmazlıkları yazılıyor")
    (out / "KOKLER.md").write_text(examples(rows),encoding="utf8")
    return dict(phase="P259",source="P21_INNER_ARCHIVE",training_run=False,inference_run=False,
                development_only=True,production_selected=False,sealed_used=False,
                archive=info,anchors=anchors,archive_receipt=digest(marker),**summary)
