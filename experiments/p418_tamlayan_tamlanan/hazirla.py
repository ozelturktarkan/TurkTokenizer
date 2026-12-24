"""P418. Yalnız arşiv ve önbellek alanlarını paketler. Çözücüyü çağırmaz."""
import argparse
import ast
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCK = ROOT / "releases/p21-stable/lock.json"
PARENT = ROOT / "results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"
DELTA = ROOT / "results_architecture_p21/candidate-delta.jsonl.gz"
MANIFEST = DELTA.with_name("candidate-delta-manifest.json")
PINS = {
    391: "b95732226edb06cb1320a5a719830f540583e130f5580c8ff1cec41f87909cba",
    398: "2f34cfa029fc6a7bd9a48a2df85b9a7ef0bd8bd887848ad3159d968ed0ca7d0c",
    416: "7543c5a992d1903fc04ac18b7206272d02a675ee3a6605e40848c1f1b4dbe8e6",
    417: "c81efb1300c0130267348459d7eaab9c99840f59deb5cf614122d6fa4add02fa",
}
BASE = {i: next(HERE.parent.glob(f"p{i}_*")) for i in PINS}
STATIC = ["__init__.py", "hazirla.py", "bag.py", "pilot.py", "kontrol.py", "run.py",
          "BASLAT.cmd", "YONTEM.md", "README.md"]
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"


def require(condition, what):
    if not condition:
        raise ValueError(what)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def rel(p):
    return p.relative_to(ROOT).as_posix()


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def records(p):
    with p.open(encoding="utf-8-sig") as f:
        for line in f:
            yield json.loads(line)


def inputs():
    manifest = {}
    def pin(p, expected):
        require(digest(p) == expected, rel(p))
        manifest[rel(p)] = expected
    pin(LOCK, "99ebf5ca4de9cadbabf7e19ca9d0c74a8eed6f9e2091ffbeec96e958d808abda")
    pin(PARENT, "dd2c402c49f7d7e3460f82b1c2cbf0cb4ccdae1b980b7fbd193f75c55a427710")
    pin(DELTA, "197c79e8d84159d2c39c34a790e0d0ae5dd6ff2b9b1314b6c940e2c24a09c9d1")
    lock = read(LOCK)
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "A1")
    for name in ("stable_p21.py", "bootstrap.py", "context_p19.py", "context_p20.py", "context_p21.py"):
        pin(ROOT / name, lock["files_sha256"][name])
    delta = read(MANIFEST)
    require(delta["sha256"] == manifest[rel(DELTA)] and
            delta["native_manifest"] == lock["native_manifest"], "P21 önbelleği")
    manifest[rel(MANIFEST)] = digest(MANIFEST)
    for i, files in [(391, ["kaynak.jsonl", "adaylar.jsonl", "sentez.json"]),
                     (398, ["kaynak.jsonl", "adaylar.jsonl", "sentez.json"]),
                     (416, ["kurallar.json", "ortak.py", "kontrol_aday_eksigi.json", "kontrol_yazim.json"]),
                     (417, ["summary.json", "gozlem.py", "siradaki.json"])]:
        receipt = BASE[i] / "receipt.json"
        pin(receipt, PINS[i])
        old = read(receipt)
        for name in files:
            p = BASE[i] / name
            pin(p, old["output_sha256"][rel(p)])
    return manifest


def material():
    texts, references, expected = {}, {}, {}
    for n in (391, 398):
        for r in records(BASE[n] / "kaynak.jsonl"):
            sid, i, raw = r["sid"], r["token"], r["raw"]
            pos = f"{sid}/{i}"
            require(pos == r["position"], pos)
            words = texts.setdefault(sid, {})
            v = raw, r["start"], r["text"]
            require(words.setdefault(i, v) == v, pos)
        for r in records(BASE[n] / "adaylar.jsonl"):
            keys = sorted(set(r["metadata"]["keys"]))
            require(expected.setdefault(r["position"], keys) == keys, r["position"])
        for r in read(BASE[n] / "sentez.json")["rows"]:
            pos = r["position"]
            ref = {k: r[k] for k in ("raw", "genitives", "preferred_key")}
            require(references.setdefault(pos, ref) == ref, pos)
    clean = []
    for sid, words in sorted(texts.items()):
        raw = [words[i][0] for i in range(len(words))]
        sentence = " ".join(raw)
        cursor = 0
        for i, word in enumerate(raw):
            require(words[i] == (word, cursor, sentence), f"{sid}/{i}")
            cursor += len(word) + 1
        clean.append(dict(sid=sid, words=raw))
    controls = read(BASE[417] / "summary.json")["controls"]
    held = set(controls["spelling"] + controls["no_native_path"])
    ids = {f"{s}/{k}" for s, d in texts.items() for k in d}
    require(len(held) == 55 and ids.isdisjoint(held), "Kontrol çakışması")
    require(len(clean) == 97 and len(ids) == 1903 and len(references) == 101, "Konum sayıları")
    require(set(expected) == set(references), "Aday adresleri")
    for pos, ref in references.items():
        s, i = pos.split("/")
        require(texts[s][int(i)][0] == ref["raw"] and all(
            g in ids and g.split("/")[0] == s and int(g.split("/")[1]) < int(i)
            for g in ref["genitives"]), pos)
    require(sum(bool(x["genitives"]) for x in references.values()) == 55, "Referans kapsamı")
    return clean, references, expected


def candidate_slice(clean, references, expected):
    wanted = {w for r in clean for w in r["words"]}
    data = {}
    for origin, p in [("P11", PARENT), ("P21", DELTA)]:
        with gzip.open(p, "rt", encoding="utf8") as f:
            for line, v in enumerate(f, 1):
                # Kayıtlar tamdır. P21 farkında bulunan yüzey, eski satırın yerini alır.
                row = json.loads(v)
                raw = row["raw"]
                if raw not in wanted:
                    continue
                keys = sorted({q["key"] for q in row["paths"]})
                require(type(row["search_complete"]) is bool and all(
                    isinstance(k, str) and len(json.loads(k)) == 4 for k in keys), raw)
                require(raw not in data or data[raw]["origin"] != origin, raw)
                data[raw] = dict(raw=raw, origin=origin, line=line, candidate_keys=keys,
                                 search_complete=row["search_complete"])
    for pos, keys in expected.items():
        require(data[references[pos]["raw"]]["candidate_keys"] == keys, pos)
    return [data[w] for w in sorted(data)]


def build(stage):
    sources = inputs()
    clean, references, expected = material()
    cache = candidate_slice(clean, references, expected)
    print("Ana TRAIN", len(clean), "cümle", len(references), "hedef", len(cache), "önbellek satırı")
    def dump(name, obj):
        content = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
        (HERE / name).write_bytes(content.encode())
    dump("metinler.json", clean)
    dump("onbellek.json", cache)
    dump("karsilastirma.json", references)
    if stage:
        return
    fixed = [HERE / f for f in STATIC + ["metinler.json", "onbellek.json", "karsilastirma.json"]]
    fixed.append(ROOT / "DEVAM-NOKTASI-P418.md")
    for p in fixed:
        if p.suffix == ".py":
            compile(ast.parse(p.read_text(encoding="utf8")), rel(p), "exec")
    dump("preparation.json", dict(phase="P418", a1_contract_id=A1, sources=sources,
         package={rel(p): digest(p) for p in fixed}, split="Ana TRAIN", sentences=len(clean),
         targets=len(references), cache_surfaces=len(cache), model_training=False,
         sealed_test_used=False, production_changed=False, agent_draft=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-only", action="store_true")
    build(parser.parse_args().data_only)
