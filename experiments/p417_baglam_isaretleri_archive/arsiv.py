"""P417 statik dizini. P21, P416 veya gözlem bileşenini çağırmaz."""
import argparse
import ast
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.parent / "p416_ortak_morfolojik_kurallar_archive"
LOCK = ROOT / "releases/p21-stable/lock.json"
PREVIOUS = "7543c5a992d1903fc04ac18b7206272d02a675ee3a6605e40848c1f1b4dbe8e6"
STABLE = "99ebf5ca4de9cadbabf7e19ca9d0c74a8eed6f9e2091ffbeec96e958d808abda"
LEVELS = {"B": "Yüzey", "A": "Hedef adayları", "C": "Komşu çifti",
          "Y": "Sözdizimsel bağ", "S": "Anlam ve gönderge"}
FOCUS = ["K03", "K04", "K05", "K06", "K18"]
LINKS = ["tamlayan_cozuldu", "hedef_tamlanan", "tamlanan_bulundu",
         "ilgi_bagi_hedeften_basliyor"]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    return path.read_text(encoding="utf-8-sig")


def load(path):
    return json.loads(read(path))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rel(path):
    return path.relative_to(ROOT).as_posix()


def inputs():
    prior = OLD / "receipt.json"
    require(digest(prior) == PREVIOUS and digest(LOCK) == STABLE, "P416 veya P21 makbuzu")
    sources = {rel(prior): PREVIOUS, rel(LOCK): STABLE}
    for path, expected in load(prior)["output_sha256"].items():
        require(digest(ROOT / path) == expected, path)
        sources[path] = expected
    lock = load(LOCK)
    for name in ("pipeline_p21.py", "path_ranker_p21.py", "typed_candidates_p21.py",
                 "context_p19.py", "context_p20.py", "context_p21.py"):
        expected = lock["files_sha256"][name]
        require(digest(ROOT / name) == expected, name)
        sources[name] = expected
    sources["a23/runtime.py"] = digest(ROOT / "a23/runtime.py")
    s = load(OLD / "summary.json")
    require(lock["vocabulary_size"] == 345127 and
            s["a1_contract_id"] == lock["a1_contract_id"], "P21 sözleşmesi")
    require(s["card_count"] == 1315 and s["remaining_total"] == 0, "P416 kapsamı")
    held = set()
    for group, file, n in (("spelling", "yazim", 3), ("no_native_path", "aday_eksigi", 52)):
        rows = load(OLD / ("kontrol_" + file + ".json"))["rows"]
        ids = [row["position"] for row in rows]
        require(len(ids) == len(set(ids)) == n and sorted(ids) == sorted(s["controls"][group])
                and held.isdisjoint(ids), group)
        held.update(ids)
    return sources, s, load(OLD / "kurallar.json")["rules"]


def inventory(rules):
    with (HERE / "isaretler.tsv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    features = {}
    for row in rows:
        require(list(row) == ["feature", "level", "label", "evidence", "guard"] and
                all(v and v.strip() == v for v in row.values()), str(row))
        k, kind = row["feature"], row["level"]
        require(k not in features and kind in LEVELS, k)
        features[k] = dict(row, level_name=LEVELS[kind], branches=[], families=[])
    tree = ast.parse(read(HERE / "gozlem.py"))
    compile(tree, "gozlem.py", "exec")
    declared = {x.targets[0].id: ast.literal_eval(x.value) for x in tree.body
                if isinstance(x, ast.Assign) and isinstance(x.targets[0], ast.Name)}
    for code, name in zip("BAC", ("SURFACE", "CONSENSUS", "PAIR")):
        require(set(declared[name]) == {k for k, f in features.items() if f["level"] == code}, name)
    branches = []
    for rule in rules:
        family = rule["id"]
        for i, item in enumerate(rule["branches"], 1):
            bid = f"{family}.{i}"
            keys = item["requires"]
            require(keys and len(keys) == len(set(keys)), bid)
            groups = {code: [] for code in LEVELS}
            for key in keys:
                f = features[key]
                f["branches"].append(bid)
                if family not in f["families"]:
                    f["families"].append(family)
                groups[f["level"]].append(key)
            pending = groups["Y"] + groups["S"]
            branches.append(dict(id=bid, family=family, title=rule["title"], **item,
                                 groups=groups, missing_after_BAC=pending,
                                 missing_after_B=[k for k in keys if k not in groups["B"]],
                                 missing_after_BA=pending + groups["C"],
                                 needs_semantics=bool(groups["S"]),
                                 single_link=len(pending) == 1 and not groups["S"],
                                 relation_only=not item["match"], focus=family in FOCUS))
    require(all(f["branches"] for f in features.values()), "Kullanılmayan işaret")
    require(len(set(b["id"] for b in branches)) == len(branches) == 62, "Dal sayısı")
    return features, branches


def analyze(features, branches):
    def counts(seq):
        return dict(Counter(features[k]["level"] for k in seq))

    def subset(blist):
        keys = [k for b in blist for k in b["requires"]]
        return dict(branches=len(blist), signals=len(set(keys)), uses=len(keys),
                    signal_counts=counts(set_in_order(keys)), use_counts=counts(keys))

    def set_in_order(keys):
        return list(dict.fromkeys(keys))

    total = subset(branches)
    require(total["signal_counts"] == dict(B=3, A=6, C=3, Y=44, S=42)
            and total["use_counts"] == dict(B=7, A=9, C=4, Y=68, S=43), "Sınıf dağılımı")
    complete = {mode: [b["id"] for b in branches if not b["missing_after_" + mode]]
                for mode in ("B", "BA", "BAC")}
    near = {}
    for b in branches:
        if b["single_link"]:
            near.setdefault(b["groups"]["Y"][0], []).append(b["id"])
    focus = subset([b for b in branches if b["focus"]])
    adds = [b["id"] for b in branches if set(b["missing_after_BAC"]) <= set(LINKS)]
    require(adds == ["K03.1", "K03.2", "K04.2", "K05.4"], "Tamlayan ve tamlanan")
    require(not complete["BAC"] and len(near) == 7 and sum(map(len, near.values())) == 9,
            "Eksik işaretler")
    return dict(total=total, focus_families=FOCUS, focus=focus, levels=LEVELS,
                complete_by_inputs=complete, single_links=near,
                branches_with_observable=sum(bool(b["groups"]["B"] or b["groups"]["A"]
                                                  or b["groups"]["C"]) for b in branches),
                needs_semantics=sum(b["needs_semantics"] for b in branches),
                needs_only_syntax_after_BAC=sum(not b["needs_semantics"] for b in branches),
                relation_only=[b["id"] for b in branches if b["relation_only"]],
                proposed_links=LINKS, conditional_branches_with_links=adds)


def index_files(features, branches):
    def link(b):
        return f"[{b}](DALLAR.md#{b.replace('.', '-')})"

    def names(keys):
        return " · ".join(f"[{k}](ISARETLER.md#{k})" for k in keys) or "—"

    items = ["# P417 · İşaret sözlüğü", "", "[Sonuç](SONUC.md) · [Dallar](DALLAR.md) · [Arşiv](ARSIV.html)", ""]
    for code, title in LEVELS.items():
        items.extend([f"## {code} · {title}", ""])
        for k, f in features.items():
            if code == f["level"]:
                items.extend([f'<a id="{k}"></a>', f"### {f['label']} · {k}", "",
                              f["evidence"], "", "**Sınır**  " + f["guard"], "",
                              " · ".join(map(link, f["branches"])), ""])
    lines = ["# P417 · 62 kural dalı", "", "[Sonuç](SONUC.md) · [İşaretler](ISARETLER.md) · [Arşiv](ARSIV.html)", "",
             "B, A ve C sütunlarındaki işaretlerin sağlanabildiği varsayıldı. Y ve S gereken ek bilgiyi gösterir. "
             "Bir dalda tüm sütunlar birlikte aranır. Aday koşulu ayrıca P416’da denetlenir.", ""]
    for b in branches:
        fam, bid = b["family"], b["id"]
        if bid.endswith(".1"):
            lines.extend([f"## [{fam} · {b['title']}](../{OLD.name}/ARSIV.html#{fam})", ""])
        lines.extend([f'<a id="{bid.replace(".", "-")}"></a>', f"### {bid} · {b['interpretation']}", "",
                      "| B · Yüzey | A · Hedef | C · Çift | Y · Bağ | S · Anlam |",
                      "|---|---|---|---|---|", "| " + " | ".join(names(b["groups"][c]) for c in LEVELS) + " |", ""])
        if b["relation_only"]:
            lines.extend(["Yalnız bağı kaydeder. Adayları daraltmaz.", ""])
    return {"ISARETLER.md": "\n".join(items), "DALLAR.md": "\n".join(lines)}


def main(check):
    sources, s, rules = inputs()
    features, branches = inventory(rules)
    stats = analyze(features, branches)
    base = dict(phase="P417", status="STATIC_INVENTORY_COMPLETE", archive_only=True,
                agent_draft=True, development_only=True, independent_human_review=False,
                independent_evaluation=False, a1_contract_id=s["a1_contract_id"],
                source_changes=0, production_changed=False, training_applied=False,
                applied=False, experiment_started=False, sealed_test_used=False,
                model_training=False, score_replay=False, new_selector_errors_counted=0,
                new_train_reviews=0, remaining_total=s["remaining_total"])
    summary = dict(base, **stats, controls=s["controls"], control_groups_disjoint=True,
                   prior_card_count=s["card_count"], measured_coverage=None,
                   automatic_rule=False, training_ready=False, next_review=[])
    plan = dict(base, proposed_phase="P418", approved=False,
                proposed_links=stats["proposed_links"], conditional_branches=stats["conditional_branches_with_links"],
                next_review=[], next_context=[], new_words_requested=0)
    data = {"features": list(features.values()), "branches": branches, "stats": stats}
    template = read(HERE / "sablon.html")
    require(template.count("__DATA__") == 1, "Arşiv şablonu")
    embedded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    docs = index_files(features, branches)
    docs["ARSIV.html"] = template.replace("__DATA__", embedded)
    files = {"isaretler": dict(base, levels=LEVELS, features=data["features"]),
             "dallar": dict(base, branches=branches), "summary": summary, "siradaki": plan}
    for name, obj in files.items():
        docs[name + ".json"] = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

    def emit(name, content):
        p = HERE / name
        expected = content.encode("utf-8")
        if check:
            require(p.read_bytes() == expected, name)
        else:
            p.write_bytes(expected)

    for name, content in docs.items():
        emit(name, content)
    outputs = [HERE / n for n in [*docs, "isaretler.tsv", "sablon.html", "arsiv.py",
                                   "gozlem.py", "SONUC.md", "KAYNAKLAR.md"]]
    outputs.append(ROOT / "DEVAM-NOKTASI-P417.md")
    receipt = dict(base, prior_receipt=rel(OLD / "receipt.json"), source_sha256=sources,
                   output_sha256={rel(p): digest(p) for p in outputs},
                   validation=["P416 output digests", "P21 lock and six interfaces", "55 held addresses",
                               "98 signal definitions", "62 dependency sets", "131 uses", "observer syntax and declarations"])
    emit("receipt.json", json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print("P417", "denetlendi" if check else "dizinlendi", stats["total"], stats["focus"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Yazmadan statik dosyaları karşılaştır")
    main(parser.parse_args().check)
