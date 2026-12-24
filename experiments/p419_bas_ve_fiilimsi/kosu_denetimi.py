"""P419'un tamamlanmış tek koşusunun dosya ve sayım denetimi. Çıkarıcı çağırmaz."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = HERE.parent / "p418_tamlayan_tamlanan"
RUN = HERE / "runs/20261217T191611886176Z"
PIN = "a4f5fecee5395cece863095ebf04d4de4e71ca34295a28223e2ae2a44dbd74d6"
MODES = ("P418", "R", "F", "RF")
# Okuma notları yalnız karşılaştırma içindir. Bağ seçiminde kullanılmaz.
OUTSIDE = {
    "2.1.1541/12": ("plausible", "Herhangi bir şeyin değişimi. Eski P2sg etiketiyle bağlamın ayrışması mümkün."),
    "2.1.4997/19": ("plausible", "Liste ile altında yer bildiren ilişki."),
    "2.1.6122/3": ("misleading", "Daraltmak için amaç öbeği, diski biçimlendirmeye bağlanıyor."),
    "2.1.2004/11": ("misleading", "Dizin yalın ad. Diz kökünden ilgi okuması yanıltıcı."),
    "2.1.3413/6": ("plausible", "Disk ve iyelikli kaplama. Başın kök türü belirsiz."),
    "2.1.3446/6": ("plausible", "2.1.3413/6 ile aynı metin ve konum."),
    "2.1.4349/13": ("plausible", "Mürekkep ile konum bildiren üzerine arasında ilgi bağı."),
    "3.148.7/10": ("misleading", "Benim zamiri birinci kişi bulunmamı ile uyumlu. Suç duyurusu ayrı bir tamlama."),
    "3.321.36/15": ("plausible", "Yeni Rakı ürün adı olarak ele alınmalı. Yapım yolu açık."),
    "3.352.6/25": ("unresolved", "İşlerin rayına girmesi kalıbında gireceğini de olası baş.")
}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def lines(path):
    with path.open(encoding="utf-8-sig") as f:
        for line in f:
            yield json.loads(line)


def digest(path):
    with path.open("rb") as stream:
        return sha256(stream.read()).hexdigest()


def save(name, obj):
    (HERE / name).write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf8"))


def active(edge, mode):
    return edge["modes"][mode]["state"] == "hypothesis"


def verify():
    require(digest(RUN / "receipt.json") == PIN, "P419 makbuzu")
    receipt = read(RUN / "receipt.json")
    prep = read(HERE / "preparation.json")
    status = read(RUN / "status.json")
    require(receipt["preparation"] == digest(HERE / "preparation.json") ==
            read(RUN / "run.json")["preparation"] == status["preparation"], "Hazırlık")
    require(status["state"] == "COMPLETE" and receipt["modes"] == list(MODES)
            and receipt["source_run"] == prep["source_run"], "Koşu")
    for root, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, receipt["outputs"])]:
        for key, sha in table.items():
            require(digest(root / key) == sha, key)
    require(receipt["checks"] == len(read(RUN / "result.json")["checks"]) == 25, "Sınamalar")
    return prep


def audit():
    prep = verify()
    prev = PREVIOUS / "runs" / prep["source_run"]
    base = {(e["owner"], e["head"]): e for s in lines(prev / "baglar.jsonl") for e in s["edges"]}
    sentences = list(lines(RUN / "baglar.jsonl"))
    links = {(e["owner"], e["head"]): e for s in sentences for e in s["edges"]}
    require(len(sentences) == 97 and len(base) == len(links) == sum(len(s["edges"]) for s in sentences) == 196
            and links.keys() == base.keys(), "Çift evreni")
    for pair, e in links.items():
        require(not e["applied"] and not e["evidence"] and base[pair]["state"] == e["modes"]["P418"]["state"]
                and all(m["state"] in {"blocked", "hypothesis"} for m in e["modes"].values()), str(pair))
    refs = read(PREVIOUS / "karsilastirma.json")
    rows = {r["position"]: r for r in read(RUN / "hedefler.json")}
    require(len(rows) == 101 and refs.keys() == rows.keys(), "101 hedef")
    results = read(RUN / "result.json")["modes"]
    track = prep["tracking"]
    unique = {}
    for p, row in rows.items():
        unique.setdefault((row["text"], row["token"]), p)
        require(refs[p]["genitives"] == row["prior"], p)
    require(len(unique) == 98, "Tekrarsız konum")
    by_mode, active_sets = {}, {}
    for mode in MODES:
        selected = {pair for pair, e in links.items() if active(e, mode)}
        require(len(selected) == results[mode]["all_pairs_active"], mode)
        active_sets[mode] = {p for g, p in selected if p in rows}
        for p, row in rows.items():
            owners = sorted(g for g, head in selected if head == p)
            answer = row["modes"][mode]
            require(len(owners) <= 1 and answer["owners"] == owners and
                    answer["exact"] == (bool(owners) and owners == sorted(refs[p]["genitives"])), p)
            if owners:
                head_keys = links[(owners[0], p)]["if_link"]["head"]["joint_compatible"]
                require(head_keys == [refs[p]["preferred_key"]] and answer["key_retained"], p)
        for group, ids in [("targets", rows), ("deduplicated", unique.values())]:
            table = results[mode][group]
            records = [rows[p]["modes"][mode] for p in ids]
            counts = Counter(q["state"] for q in records)
            require(counts["hypothesis"] == table["conditional"] == table["single_joint"] ==
                    table["key_retained"] == table["exact"] == sum(q["exact"] for q in records)
                    and table["blocked"] == counts["blocked"] and table["none"] == counts["none"]
                    and table["supported"] == table["mismatch"] == 0, mode + group)
        require(set(track["prior"]) <= active_sets[mode] and not active_sets[mode].intersection(
            track["obligatory_marker"]) and not selected.intersection(map(tuple, track["extra"]))
            and tuple(track["outside"]) in selected, mode + " kontroller")
        by_mode[mode] = dict(targets=results[mode]["targets"], all_active=len(selected),
                             outside_count=sum(p not in rows for _, p in selected))
    old, r, f, rf = (active_sets[m] for m in MODES)
    require(r - old == set(track["rival"]) and f - old == set(track["mixed"])
            and rf - r - f == {"3.352.6/4"} and len(rf) == 22, "Katkı")
    forms = {s["sid"]: s["words"] for s in read(PREVIOUS / "metinler.json")}
    sources = {}
    for name in prep["sources"]:
        if name.endswith("/kaynak.jsonl") and name.startswith(("experiments/p391_", "experiments/p398_")):
            for row in lines(ROOT / name):
                sources[row["position"]] = row["source"]["gold"]
    inside, outside = [], []
    for (g, p), e in links.items():
        if not active(e, "RF"):
            continue
        item = dict(owner=g, head=p, phrase=e["phrase"], active_modes=[k for k in MODES if active(e, k)],
                    remaining_weak=e["weak"], rivals=e["rivals"],
                    joint_keys={role: q["joint_compatible"] for role, q in e["if_link"].items()})
        if p in rows:
            inside.append(item)
        else:
            verdict, note = OUTSIDE[p]
            item.update(agent_draft=verdict, note=note, sentence=" ".join(forms[p.split("/")[0]]),
                        source_morphology_for_context=[sources[g], sources[p]])
            outside.append(item)
    require({e["head"] for e in outside} == OUTSIDE.keys(), "Hedef dışı notlar")
    new = [e for e in outside if "P418" not in e["active_modes"]]
    require({(e["owner"], e["head"]) for e in new} ==
            set(map(tuple, results["RF"]["new_outside_targets"])), "Yeni ilişkiler")
    left = Counter((rows[p]["modes"]["RF"]["state"] for p in rows if rows[p]["prior"]))
    require(left == Counter(hypothesis=22, blocked=29, none=4), "Açık tamlayanlar")
    document = dict(phase="P419", run=RUN.name, split="Ana TRAIN", agent_draft=True,
                    independent_evaluation=False, applied=False, production_changed=False,
                    modes=by_mode, previous_open_targets=dict(left), target_hypotheses=inside,
                    outside_hypotheses=outside, new_outside_agent_notes=dict(Counter(
                        e["agent_draft"] for e in new)), next_phase_proposed="P420")
    save("kosu_incelemesi.json", document)
    save("kosu_inceleme_makbuzu.json", dict(phase="P419", run=RUN.name, rerun=False,
         receipt_sha256=PIN, preparation_sha256=digest(HERE / "preparation.json"),
         outputs={name: digest(HERE / name) for name in
                  ("KOSU-INCELEMESI.md", "kosu_incelemesi.json", "kosu_denetimi.py")}))
    print("P419 kayıt kontrolü", len(inside), len(outside), document["new_outside_agent_notes"])


if __name__ == "__main__":
    audit()
