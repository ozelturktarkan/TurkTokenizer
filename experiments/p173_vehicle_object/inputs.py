"""Rebuild the small TRAIN input from the frozen sources, without running the rule."""
from pathlib import Path

from experiments.p172_talep.inputs import (
    CACHE, DELTA, META, P162, P171_BASE, ROOT, SOURCE, affected, pairs, read_json,
    records, signature, source_path, source_view, uid,
)

BASE = Path(__file__).resolve().parent
REVIEW = P171_BASE / "reviews/arac-nesnesi-train-20261129.json"
CASES = {
    "1.5.124": ("target", 2, "kamyonu"),
    "1.5.336": ("target", 2, "kamyonu"),
    "3.12.19": ("veda", 1, "turları"),
    "3.162.16": ("compound", 1, "otobüsü"),
    "3.134.20": ("unmarked", 5, "otobüs"),
    "1.5.335": ("seed", 5, "kamyonu"),
}


def build():
    review = read_json(REVIEW)
    audit = read_json(P162 / "split-audit.json")
    plan = read_json(ROOT / "results_architecture_p21/document-plan.json")
    blocked = set(audit["blocked_contexts"]) | set(plan["excluded_external_context_signatures"]) | set(
        plan["excluded_cross_inner_context_signatures"])
    if set(review["sonuc"]["yeni_temiz_cumle"]) != {s for s, c in CASES.items() if c[0] == "target"}:
        raise ValueError("İncelenen iki hedef uyuşmuyor")
    reviewed = review["hedef_metaveri_kontrolu"]
    meta = {uid(m): m for m in records(META) if m["id"] in CASES}
    rows, needed, expected = {}, set(), {}
    for s in records(SOURCE):
        sid = s["id"]
        if sid not in CASES:
            continue
        group, token, word = CASES[sid]
        ctx, bounds, _ = source_view(s["tokens"])
        unit = bounds[token][2]
        u = ctx.units[unit]
        words = ctx.words(u)
        sig = signature(ctx)
        if (sid in rows or sig in blocked or s["document"] not in audit["documents"]["train"]
                or words[u.index] != word):
            raise ValueError(f"TRAIN bağlamı uyuşmuyor {sid}")
        src = s["tokens"][token]
        ref = source_path(src["gold"])["key"]
        if src["raw"] != word or src["quality_status"] != "ORIGINAL" or src["gold"] != src["original_gold"]:
            raise ValueError(f"Özgün hedef uyuşmuyor {sid}")
        if sid in reviewed:
            r, m = reviewed[sid], meta[sid, unit]
            if (not r["metadata_exact"] or m["inner_group"] != 0 or m["label_origin"] != "EXACT_WORD"
                    or not (sig == m["context_signature"] == r["sig"])
                    or not (r["doc"] == m["document"] == s["document"])
                    or not (r["index"] == m["token"] == token) or not (u.index == m["context_index"])
                    or not (m["raw"] == r["surface"] == word) or r["unit"] != unit
                    or not (ref == m["gold_key"] == r["reference"]) or r["line"] != src["source_line"]):
                raise ValueError(f"İnceleme ve metaveri uyuşmuyor {sid}")
            expected[sid] = set(m["keys"])
        elif group != "unmarked":
            raise ValueError(f"İnceleme kaydı eksik {sid}")
        lo = max(0, u.index - 3)
        window = list(words[lo:u.index + 4])
        needed.update(w for w in window if any(ch.isalnum() for ch in w))
        refs = {}
        if group == "target":
            positions = [token + 1, token + 2] if sid == "1.5.124" else [token - 2, token - 1, token + 1]
            for j in positions:
                t = s["tokens"][j]
                k = ctx.units[bounds[j][2]].index - lo
                if t["quality_status"] != "ORIGINAL" or t["gold"] != t["original_gold"] or window[k] != t["raw"]:
                    raise ValueError(f"Bağ öğesi kaynakla uyuşmuyor {sid}/{j}")
                refs[str(k)] = source_path(t["gold"])["key"]
        rows[sid] = dict(id=sid, group=group, document=s["document"], unit=unit, line=src["source_line"],
                         signature=sig, words=window, index=u.index-lo, reference=ref, context_reference=refs)
    if rows.keys() != CASES.keys():
        raise ValueError("TRAIN kaydı eksik")
    native = {}
    for file in (CACHE, DELTA):
        for item in records(file):
            w = item["raw"]
            if w in needed and (file == DELTA or not affected(w)):
                if not item["search_complete"]:
                    raise ValueError("Eksik aday araması " + w)
                keys = sorted({p["key"] for p in item["paths"]})
                if w in native and native[w] != keys:
                    raise ValueError("Çelişkili aday envanteri " + w)
                native[w] = keys
    for sid, row in rows.items():
        row["keys"] = [native[w] if w in needed else [] for w in row["words"]]
        ks = row["keys"][row["index"]]
        opts = pairs(ks)
        if (row["reference"] not in ks or
                (sid in reviewed and (set(ks) != expected[sid] or reviewed[sid]["pair"] not in opts)) or
                (row["group"] == "unmarked" and opts) or
                any(k not in row["keys"][int(i)] for i, k in row["context_reference"].items())):
            raise ValueError(f"Tam aday yolları uyuşmuyor {sid}")
    return [rows[sid] for sid in CASES]
