"""Ten frozen TRAIN targets. Source annotations enter only after inspect returns."""
from collections import Counter
import json
from math import isclose
from pathlib import Path

from context_p21 import prepare_text, signature
from experiments.p173_vehicle_object.inputs import BASE as P173, ROOT, read_json
from experiments.p174_parallel_infinitives.rule import inspect
from stable_p21 import VERSION, digest

BASE = Path(__file__).resolve().parent
REVIEW = P173 / "reviews/mastara-baglanan-nesneler-train.json"
SCORES = P173 / "reviews/mastar-iyelik-on-kayit-p21-puanlari.json"
BOUN = ROOT / "data/a1a2a3-sources-v1/BOUN/tr_boun-ud-train.conllu"
FOCUS = "bio_118"
ABSTAIN = "ess_1858"


def key(path):
    return json.dumps(path, ensure_ascii=False, separators=(",", ":"))


def cases():
    source, scores = read_json(REVIEW), read_json(SCORES)
    if (source["p21_release"] != VERSION or scores["sources"]["release"] != VERSION or
            digest(REVIEW) != scores["sources"]["review_sha256"] or digest(BOUN) != source["input_fingerprints"]["BOUN"]):
        raise ValueError("TRAIN incelemelerinin kaynak zinciri uyuşmuyor")
    table = {c["sentence_id"]: c for c in source["records"]}
    selected = []
    for old in scores["rows"]:
        c = table[old["id"]]
        if (c["sentence"] != old["context"] or c["surface"] != old["token"] or
                c["predicate"] != old["verb"] or c["candidate_pair"] != old["candidate_pair"] or
                c["p21_top"] != old["top"] or not c["a2"]["accepted"] or c["route"] != "MORPH"):
            raise ValueError("Karşılaştırma satırı uyuşmuyor " + old["id"])
        selected.append(c)
    groups = Counter((c["review_class"], c["p21_top"]) for c in selected)
    wrong = {c["sentence_id"] for c in selected if c["review_class"] != c["p21_top"]}
    if (len({c["sentence_id"] for c in selected}) != 10 or
            groups != {("acc","acc"): 5, ("poss","poss"): 3, ("acc","poss"): 2} or wrong != {FOCUS, ABSTAIN}):
        raise ValueError("Dondurulmuş on hedef uyuşmuyor")
    return selected


def source_links(case, words, index):
    # Post-decision check: both object heads, the modifier and the coordination.
    with BOUN.open(encoding="utf8") as stream:
        for line in stream:
            if line.strip() == "# sent_id = " + FOCUS:
                break
        else:
            raise ValueError("BOUN odak cümlesi bulunamadı")
        block = []
        for line in stream:
            if not line.strip():
                break
            block.append(line.rstrip("\r\n"))
    if "# text = " + case["sentence"] not in block:
        raise ValueError("BOUN odak metni değişmiş")
    tokens = {int(t[0]): t for line in block if (t := line.split("\t"))[0].isdigit()}
    i = case["target_token"]
    if [tokens[j][1] for j in range(i-4,i+2)] != list(words[index-4:index+2]):
        raise ValueError("BOUN ve P21 yerel konumları uyuşmuyor")
    links = []
    for token, head, rel in ((i-4,i-3,"obj"), (i-1,i,"amod"), (i,i+1,"obj"), (i+1,i-3,"conj")):
        t = tokens[token]
        if (t[6:8] != [str(head), rel] or
                (rel == "obj" and "Case=Acc" not in t[5].split("|"))):
            raise ValueError("BOUN bağı uyuşmuyor " + t[1])
        links.append({"word": t[1], "head": tokens[head][1], "relation": rel})
    return links


def evaluate(tokenizer, case):
    sentence = case["sentence"]
    ctx = prepare_text(sentence)
    locations = [(j,u) for j,u in enumerate(ctx.units) if u.kind == "WORD" and
                 ctx.words(u)[u.index:u.index+2] == (case["surface"], case["predicate"])]
    if signature(ctx) != case["signature"] or len(locations) != 1:
        raise ValueError("Hedef konumu uyuşmuyor " + case["sentence_id"])
    j, u = locations[0]
    words, i = ctx.words(u), u.index
    live = tokenizer.analyze_sentence(sentence)
    span = live["spans"][j]
    if (live["tokenizer_version"] != VERSION or
            [span["start"],span["end"]] != [u.start,u.end] or
            span["proposal"]["path"]["key"] != key(case["p21_top_key"]) or
            (span["accepted_path"] or {}).get("key") != key(case["p21_top_key"]) or
            span["admission"] != case["a2"] or span["route"] != case["route"] or
            not isclose(span["proposal"]["margin"],case["p21_margin"],abs_tol=1e-5)):
        raise ValueError("Donmuş P21 seçim/kabul kaydı uyuşmuyor " + case["sentence_id"])
    keys, accepted = [None]*len(words), [None]*len(words)
    for n,t in enumerate(ctx.units):
        if t.group != u.group or t.index is None or not i-4 <= t.index <= i+1 or t.kind != "WORD":
            continue
        native = tokenizer.analyzer.candidates(words[t.index])
        if native["search_complete"]:
            keys[t.index] = sorted({p["key"] for p in native["paths"]})
        accepted[t.index] = (live["spans"][n]["accepted_path"] or {}).get("key")
        if keys[t.index] is not None and accepted[t.index] and accepted[t.index] not in keys[t.index]:
            raise ValueError("Komşu kabul yolu envanter dışında")
    if (keys[i] != sorted(map(key,case["native_keys"])) or
            keys[i+1] != sorted(map(key,case["predicate_keys"]))):
        raise ValueError("Hedef veya mastar envanteri değişmiş")
    result = inspect(words, i, keys, accepted)
    before = span["proposal"]["path"]["key"]
    after = result["proposal"] or before
    reference = key(case["candidate_pair"][case["source_side"]])
    sid = case["sentence_id"]
    window = range(max(0,i-4),i+2)
    return {"id": sid, "surface": case["surface"], "infinitive": case["predicate"], "sentence": sentence,
            "group": "focus" if sid == FOCUS else "abstain" if sid == ABSTAIN else "control_" + case["source_side"],
            "p21_key": before, "p21_admission": span["admission"], "p21_route": span["route"],
            "shadow_key": after, "reference_key": reference, "decision": result,
            "window": [{"word": words[t], "keys": keys[t], "p21_accepted_key": accepted[t]} for t in window],
            "source_links": source_links(case, words, i) if sid == FOCUS else []}


def summarize(rows):
    focus, = [r for r in rows if r["group"] == "focus"]
    abstain, = [r for r in rows if r["group"] == "abstain"]
    controls = [r for r in rows if r["group"].startswith("control_")]
    if Counter(r["group"] for r in controls) != {"control_acc": 5, "control_poss": 3} or len(rows) != 10:
        raise ValueError("Koruma paydası uyuşmuyor")

    def untouched(r):
        return (r["decision"]["structural_acc"] is None and r["decision"]["proposal"] is None
                and r["shadow_key"] == r["p21_key"])

    safe = sum(untouched(r) and r["p21_key"] == r["reference_key"] for r in controls)
    root_guard = untouched(abstain) and abstain["decision"]["reason"] == "Hedefte rakip kök var"
    matched = focus["decision"]["structural_acc"] == focus["reference_key"]
    corrected = focus["shadow_key"] == focus["reference_key"] != focus["p21_key"]
    conflict = focus["decision"]["proposal"] not in (None, focus["reference_key"])
    return {"controls_preserved": safe, "olayi_abstained": root_guard, "focus_structure_matches": matched,
            "focus_shadow_corrected": corrected, "guards_passed": safe == 8 and root_guard and not conflict}


def render(rows, counts):
    lines = ["# P174 · Paralel nesne–mastar", "",
             "Odak cümlesinde iki nesne, iki mastar ve niteleyici için aday yolları " +
             ("bulundu." if counts["focus_structure_matches"] else "birlikte doğrulanamadı."),
             "Odakta çevrimdışı öneri " + ("kaynak belirtme yoluyla eşleşti." if counts["focus_shadow_corrected"]
                                          else "doğru belirtme yoluna geçiş sağlamadı."),
             f"Sekiz kontrolden {counts['controls_preserved']} tanesi korundu. " +
             ("Olayı öğrenmek kaydında rakip kök çekimserliği doğrulandı." if counts["olayi_abstained"]
              else "Olayı öğrenmek koruması başarısız."), "",
             "| TRAIN kaydı | Bağlam | P21 | Pilot önerisi | Kaynak | Gerekçe |","|---|---|---|---|---|---|"]
    for r in rows:
        def suffix(k):
            return json.loads(k)[2][-1][0]
        decision = r["decision"]
        why = decision["reason"] + (" (" + ", ".join(decision["unresolved"]) + ")" if decision["unresolved"] else "")
        proposal = suffix(decision["proposal"]) if decision["proposal"] else "Çekimser"
        lines.append(f"| {r['id']} | {r['surface']} {r['infinitive']} | {suffix(r['p21_key'])} | "
                     f"{proposal} | {suffix(r['reference_key'])} | {why} |")
    return "\n".join(lines + ["", "Pilot tercihi yalnız çevrimdışı karşılaştırıldı. "
                              "Yayımlanan yol ve A2 kararı kilitli P21'e aittir.", ""])
