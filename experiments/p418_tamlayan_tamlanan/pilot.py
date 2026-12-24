"""Önce etiketlerden bağımsız üretim, dosyaya yazıldıktan sonra karşılaştırma."""
from collections import Counter, defaultdict
import json

from context_p21 import source_view
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p417_baglam_isaretleri_archive.gozlem import _common, _parse
from .bag import connect, stream_from_plan, LEFT, RIGHT
from .hazirla import HERE, BASE, read, require

REASONS = {
    "control": "Ayrılmış kontrol konumu",
    "unaligned": "Kaynak ile P21 aralığı eşleşmedi",
    "incomplete": "Aday araması tamamlanmadı",
    "no_keys": "Kanonik aday yok",
    "coordination": "Bağlaç veya eşgüdüm olasılığı",
    "inner_role": "Aradaki birim başka bir tamlama ucu olabilir",
    "clause": "Fiilimsi veya yan cümle olasılığı",
    "opaque_gap": "Aradaki birime uygun niteleyici okuması yok",
    "compound_or_degree": "Arada ad veya derece sözü bulunabilir",
    "modifier_alternative": "Niteleyicinin başka bir okuması var",
    "possible_chain": "Uçlardan biri başka bir tamlamaya katılabilir",
    "left_alternative": "Tamlayanın rakip okuması var",
    "right_alternative": "Tamlananın rakip okuması var",
    "not_unanimous": "Her iki uçtaki yolların tümü birbiriyle uyumlu değil",
    "multiple_heads": "Birden çok olası tamlanan",
    "multiple_owners": "Birden çok olası tamlayan",
    "chain": "Zincirleme tamlama",
    "overlap": "Kesişen veya iç içe geçen bağlar",
    "no_local_pair": "Aynı kesitte kişi uyumlu çift yok",
}


def project(edge, words, rules):
    """Dört Y bildirimi tek bağdan gelir. Varsayımlar yalnız koşullu karşılaştırmadır."""
    if edge["state"] == "blocked":
        return {}
    results = {}
    for role, flags, extra in (("owner", LEFT, "ad_cogul_kanitli"),
                               ("head", RIGHT, "dis_hal_yok")):
        w = words[edge[role]]
        require(w.complete and w.keys and w.position not in rules.controls, w.position)
        parsed = tuple(_parse(k) for k in w.keys)
        signals = list(flags)
        if extra in _common(parsed):
            signals.append(extra)
        result = rules.review(w.position, w.keys, signals)
        pair_keys = {p[0 if role == "owner" else 1] for p in edge["support_pairs"]}
        # P416 tek sözcüğe bakar. Ayrıca aynı iki uçla bağdaşan anahtarları bildir.
        joint = [k for k in result["compatible"] if k in pair_keys]
        results[role] = dict(signals=signals, status=result["status"],
                             reasons=result["reasons"], branches=[b["code"] for b in result["branches"]],
                             p416_compatible=result["compatible"], joint_compatible=joint)
    return results


def predict(path, tick):
    texts = read(HERE / "metinler.json")
    cache = {r["raw"]: r for r in read(HERE / "onbellek.json")}
    rules = Rules()
    controls = read(BASE[417] / "summary.json")["controls"]
    require(set(rules.controls) == set(controls["spelling"] + controls["no_native_path"])
            and len(rules.controls) == 55, "Kontrol konumları değişti")
    with path.open("w", encoding="utf8", newline="\n") as f:
        for n, row in enumerate(texts, 1):
            sid = row["sid"]
            plan, bounds, mapping = source_view([{"raw": w} for w in row["words"]])
            stream = list(stream_from_plan(plan, mapping, sid, cache))
            words = {x.position: x for x in stream if x and x.position}
            edges, gaps = connect(stream, rules.controls)
            for e in edges:
                projection = project(e, words, rules)
                if projection:
                    field = "review" if e["state"] == "supported" else "if_link"
                    e[field] = projection
            data = dict(sid=sid, edges=edges, gaps=gaps,
                        aligned=sorted(words), unit_count=len(bounds))
            f.write(json.dumps(data, ensure_ascii=False) + "\n")
            if n % 20 == 0 or n == len(texts):
                tick(f"Bağlar · {n}/{len(texts)} cümle")


def compare(path):
    # Bu aşamadan önce referans ilişkileri ve tercih edilen anahtar açılmaz.
    refs = read(HERE / "karsilastirma.json")
    texts = {r["sid"]: r["words"] for r in read(HERE / "metinler.json")}
    with path.open(encoding="utf8") as f:
        sentences = {r["sid"]: r for r in map(json.loads, f)}
    require(set(sentences) == set(texts) and len(sentences) == 97, "Bağ kaydı eksik")
    rows = []
    for pos, ref in refs.items():
        sid, idx = pos.split("/")
        words, row = texts[sid], sentences[sid]
        require(words[int(idx)] == ref["raw"], pos)
        links = [e for e in row["edges"] if e["head"] == pos]
        chosen = [e for e in links if e["state"] in ("supported", "hypothesis")]
        require(len(chosen) <= 1, "Birden çok tamlayan etkin")
        e = chosen[0] if chosen else None
        state = e["state"] if e else "blocked" if links else "none"
        prior = ref["genitives"]
        found = sorted({a["owner"] for a in links})
        selected = [e["owner"]] if e else []
        reasons = {z for a in links for z in a["scope"] + a["weak"]}
        if not links:
            if pos not in row["aligned"]:
                reasons.add("unaligned")
            elif pos in row["gaps"]:
                reasons.add(row["gaps"][pos])
            else:
                reasons.add("no_local_pair")
        review = (e.get("review") or e.get("if_link")) if e else None
        joint = review["head"]["joint_compatible"] if review else []
        rows.append(dict(position=pos, raw=ref["raw"], text=" ".join(words), token=int(idx),
                         prior=prior, candidates=found, selected=selected, state=state,
                         reasons=sorted(reasons), exact=bool(selected) and selected == sorted(prior),
                         prior_in_pairs=bool(prior) and set(prior) <= set(found),
                         joint_count=len(joint), prior_key_retained=ref["preferred_key"] in joint,
                         projection=review, applied=False))
    require(len(rows) == 101, "Hedef sayısı")
    return rows, sentences


def metrics(rows):
    positives = sum(bool(r["prior"]) for r in rows)
    groups = {}
    for state in ("supported", "hypothesis", "blocked", "none"):
        part = [r for r in rows if r["state"] == state]
        active = state in {"supported", "hypothesis"}
        branches = Counter(code for r in part if r["projection"]
                           for end in r["projection"].values() for code in end["branches"])
        groups[state] = dict(total=len(part), positive=sum(bool(r["prior"]) for r in part),
                             negative=sum(not r["prior"] for r in part),
                             exact=sum(r["exact"] for r in part) if active else None,
                             mismatch=sum(not r["exact"] for r in part) if active else None,
                             prior_key_retained=sum(r["prior_key_retained"] for r in part) if active else None,
                             single_joint=sum(r["joint_count"] == 1 for r in part) if active else None,
                             branch_uses=dict(branches))
    return dict(total=len(rows), prior_positive=positives, prior_without_explicit=len(rows)-positives,
                prior_in_pairs=sum(r["prior_in_pairs"] for r in rows), states=groups,
                reasons=dict(Counter(reason for r in rows for reason in r["reasons"]).most_common()))


def summarize(rows, sentences, checks):
    unique = {}
    for r in rows:
        key = (r["text"], r["token"])
        prior = unique.setdefault(key, r)
        require((prior["state"], prior["raw"]) == (r["state"], r["raw"]), "Metin tekrarı")
    require(len(unique) == 98, "Farklı metin ve konum")
    groups = defaultdict(list)
    for row in rows:
        groups[row["raw"]].append(row)
    return dict(phase="P418", split="Ana TRAIN", agent_draft=True, independent_evaluation=False,
                training_applied=False, production_changed=False, applied=False, sealed_test_used=False,
                source_changes=0, new_selector_errors_counted=0, checks=checks,
                sentences=len(sentences), all_sentence_pairs=sum(len(s["edges"]) for s in sentences.values()),
                targets=metrics(rows), deduplicated=metrics(list(unique.values())),
                by_surface={key: metrics(items) for key, items in sorted(groups.items())})


def report(summary):
    totals = summary["targets"]
    lines = ["# P418 · Açık tamlayan–tamlanan bağları", "",
             "Ana TRAIN · Geliştirme karşılaştırması · Önceki ajan taslakları", "",
             f"{summary['sentences']} cümlede {totals['total']} hedef. Önceki açık tamlayanların "
             f"{totals['prior_in_pairs']}/{totals['prior_positive']} konumunda beklenen bütün uçlar "
             "olası çiftler arasında yer aldı. Bu sayıya engellenmiş çiftler de dahildir.", "",
             "| Durum | Hedef | Önceden bağ var | Önceden bağ yok | Tam eşleşme | Uyuşmazlık |",
             "|---|---:|---:|---:|---:|---:|"]
    names = {"supported": "Destekli", "hypothesis": "Yalnız varsayım",
             "blocked": "Çekimser", "none": "Yerel çift yok"}
    for k, s in totals["states"].items():
        exact, diff = (s["exact"], s["mismatch"]) if s["exact"] is not None else ("—", "—")
        lines.append(f"| {names[k]} | {s['total']} | {s['positive']} | {s['negative']} | {exact} | {diff} |")
    lines.extend(["", "Tam eşleşme için bütün açık tamlayan adreslerinin tutması gerekir. "
                  "Varsayım satırı koşullu bir karşılaştırmadır. Çekimser satırlarda seçim yapılmadı.", "",
                  "## İki uçta P416 koşulları", "",
                  "| Dal | Destekli | Bağ varsayılırsa |", "|---|---:|---:|"])
    states = totals["states"]
    for code in ("K03.1", "K03.2", "K04.2", "K05.4"):
        a, b = (states[k]["branch_uses"].get(code, 0) for k in ("supported", "hypothesis"))
        lines.append(f"| {code} | {a} | {b} |")
    lines += ["", "Dal sayıları bağlam koşulları karşılanan çağrıları gösterir. Bir bağ iki uçta sayılabilir. "
              "Aday uyuşmazlıkları ve anahtar listeleri hedef dosyasında ayrıca tutulur.", "",
              "## Metin tekrarları çıkarılınca", ""]
    unique = summary["deduplicated"]
    for k in ("supported", "hypothesis"):
        v = unique["states"][k]
        lines.append(f"- {names[k]} grubunda {v['total']} / {unique['total']} konum ve {v['exact']} tam eşleşme.")
    lines.extend(["", "## Açık kalan koşullar", "",
                  "Aynı hedefin birden fazla gerekçesi olabilir.", ""])
    lines.extend(f"- {REASONS[k]} · {n}" for k, n in totals["reasons"].items())
    lines += ["", "Kaynak etiketi, model ve kararlı sürüm değişmedi. Bu çalışma bir A3 başarım ölçümü sunmaz. "
              "Üç yazım ve 52 eski aday eksikliği ayrı kaldı. Kapalı TEST kullanılmadı.", "",
              "[Hedef ayrıntıları](hedefler.json) · [Tüm çiftler](baglar.jsonl) · [Özet](result.json) · [Makbuz](receipt.json)", ""]
    return "\n".join(lines)
