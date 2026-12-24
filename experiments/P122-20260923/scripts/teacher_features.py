"""TRAIN-only P119 pseudo-labels for P120 auxiliary causal-LM supervision.

These are frozen-model predictions, not human morphology gold. Never pass the
teacher outputs as causal-model inputs. Missing words have auxiliary mask zero.
All character offsets use Python Unicode code points, with an exclusive end.
The native engine is opened lazily and only when collect() is called.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

BASE = Path(__file__).resolve().parents[1]
EXPERIMENTS = BASE.parent
P119 = EXPERIMENTS / "P119-20260923"
P81_DATA = EXPERIMENTS / "P81-20260916/data"
P83_DATA = EXPERIMENTS / "P83-20260916/data"
P84_BPE = EXPERIMENTS / "P84-20260916/data/bpe.bin"
LOOKUP = EXPERIMENTS / "P111-20260923/data/lookup-index.bin"
ABI = "P120-TRAIN-TEACHER-FEATURES-1"
CONTRACT = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
POS = tuple("ADJ ADP ADV AUX CCONJ CONJ DET INTJ NOUN NUM PART PRON PROPN PUNCT SCONJ SYM VERB X".split())
EXACT_FUNCTIONS = frozenset("""
NUMBER_PL CASE_ABL CASE_ACC CASE_DAT CASE_EQU CASE_GEN CASE_INS CASE_LOC
POSS_1_PLUR POSS_1_SING POSS_2_PLUR POSS_2_SING POSS_3_PLUR POSS_3_SING
AGR_1_PLUR AGR_1_SING AGR_2_PLUR AGR_2_SING AGR_3_PLUR AGR_3_SING
TAM_AOR TAM_COND TAM_EVID TAM_FUT TAM_IMP TAM_NEC TAM_OPT TAM_PAST TAM_PROG1 TAM_PROG2
COP_COND COP_EVID COP_GENERAL COP_PAST COP_PRESENT COP_WHILE
VOICE_CAUS VOICE_PASS VOICE_RECIP VOICE_REFL
ABILITY ABILITY_NEG_BASE POLARITY_NEG INF_MAK REL_KI_ADJ REL_KI_PRON
PART_AN PART_AOR PART_ASI PART_DIK PART_FUT PART_MIS
CONV_ALI CONV_ARAK CONV_ASIYA CONV_CASINA CONV_DIKCA CONV_INCA CONV_IP
CONV_KEN CONV_MADAN CONV_MAKSIZIN CONV_REPEAT_A
""".split())
FAMILY_FEATURES = (
    "FN:FAMILY_VERBAL_NOUN", "FN:FAMILY_BORROWED", "FN:FAMILY_DERIVATION"
)
ALL_FEATURES = frozenset(
    [f"{field}:{pos}" for field in ("ROOT_POS", "FINAL_POS") for pos in POS]
    + [f"FN:{mid}" for mid in EXACT_FUNCTIONS]
    + list(FAMILY_FEATURES)
    + [f"AFFIX_COUNT:{n}" for n in ("0", "1", "2", "3", "4+")]
)
assert len(ALL_FEATURES) <= 128


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def _dump_exclusive(path, data):
    with Path(path).open("x", encoding="utf8", newline="\n") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def _function_feature(mid):
    if mid in EXACT_FUNCTIONS:
        return "FN:" + mid
    if mid.startswith("VN_"):
        return "FN:FAMILY_VERBAL_NOUN"
    if mid.startswith("BORROWED_"):
        return "FN:FAMILY_BORROWED"
    return "FN:FAMILY_DERIVATION"


def collect_from_analysis(text, analysis, *, valid_pairs=None):
    """Extract accepted spans only; rejected proposals cannot become labels.

    valid_pairs is the frozen P83 (record_id, morpheme_id) registry, optional
    only to permit isolated synthetic checks. Production TeacherFeatures
    always supplies the complete registry. No lemma or root ID is emitted.
    """
    if analysis.get("raw") != text or analysis.get("lossless") is not True:
        raise ValueError("Teacher raw text or lossless contract mismatch")
    if analysis.get("a1_contract_id") != CONTRACT:
        raise ValueError("Teacher A1 contract mismatch")
    result = []
    cursor = 0
    for span in analysis["spans"]:
        start, end = span["start"], span["end"]
        if (type(start) is not int or type(end) is not int
                or start != cursor or not start <= end <= len(text)
                or text[start:end] != span["raw"]):
            raise ValueError("Teacher Unicode span mismatch")
        cursor = end
        if span["route"] != "MORPH":
            if span["route"] != "BPE" or span.get("accepted_path") is not None:
                raise ValueError("Invalid fallback contract")
            continue
        if not (span.get("admission") or {}).get("accepted"):
            raise ValueError("MORPH without accepted gate")
        if not (span.get("boundary") or {}).get("allowed"):
            raise ValueError("MORPH without allowed boundary")
        path = span["accepted_path"]
        if not isinstance(path, dict) or start == end:
            raise ValueError("Missing accepted physical path")
        parts = path["parts"]
        if (sum(p["kind"] == "ROOT" for p in parts) != 1
                or any(p["kind"] not in {"ROOT", "AFFIX", "LAYOUT"} for p in parts)
                or "".join(p["surface"] for p in parts) != text[start:end]):
            raise ValueError("Physical path does not reconstruct accepted span")
        root_pos, final_pos = path["root_pos"], path["final_pos"]
        if root_pos not in POS or final_pos not in POS:
            raise ValueError(f"Unknown frozen POS: {root_pos!r}, {final_pos!r}")
        affixes = [p for p in parts if p["kind"] == "AFFIX"]
        features = {f"ROOT_POS:{root_pos}", f"FINAL_POS:{final_pos}"}
        for part in affixes:
            pair = (part["record_id"], part["morpheme_id"])
            if valid_pairs is not None and pair not in valid_pairs:
                raise ValueError(f"Unknown frozen affix pair: {pair!r}")
            features.add(_function_feature(pair[1]))
        features.add("AFFIX_COUNT:" + (str(len(affixes)) if len(affixes) < 4 else "4+"))
        if not features <= ALL_FEATURES:
            raise AssertionError("Feature schema is not closed")
        result.append(dict(start=start, end=end, features=sorted(features), surface=text[start:end]))
    if cursor != len(text):
        raise ValueError("Teacher spans do not cover all source characters")
    return result


class TeacherFeatures:
    """One reusable native worker. native may be an existing .call() client."""

    def __init__(self, native=None, *, executable=None, cache_limit=4 * 1024 * 1024):
        self.native = native
        self.executable = Path(executable or P119 / "bin/candidate.exe")
        self.cache_limit = int(cache_limit)
        self.process = None
        self.valid_pairs = {tuple(p) for p in _json(P83_DATA / "semantic-registry.json")["pairs"]}
        self.documents = 0
        self.accepted_words = 0
        self.seconds = 0.0

    def _start(self):
        if self.native is None and self.process is None:
            env = os.environ.copy()
            env["TURKTOKENIZER_LOOKUP_INDEX"] = str(LOOKUP)
            # Native inference itself creates no temporary files.
            self.process = subprocess.Popen(
                [str(self.executable), str(P81_DATA), str(P83_DATA / "kinds.bin"),
                 str(P84_BPE), str(self.cache_limit)],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                env=env, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )

    def _analyze(self, text):
        if self.native is not None:
            return self.native.call("analyze", text=text)["p82"]
        self._start()
        request = json.dumps(dict(op="analyze", text=text), ensure_ascii=False)
        self.process.stdin.write((request + "\n").encode("utf8"))
        self.process.stdin.flush()
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError(f"Native teacher exited: {self.process.poll()}")
        response = json.loads(line)
        if response.get("ok") is not True:
            raise RuntimeError(f"Native teacher failed: {response}")
        return response["result"]["p82"]

    def collect(self, text):
        if not isinstance(text, str):
            raise TypeError("Teacher input must be raw text")
        started = time.perf_counter()
        words = collect_from_analysis(text, self._analyze(text), valid_pairs=self.valid_pairs)
        self.seconds += time.perf_counter() - started
        self.documents += 1
        self.accepted_words += len(words)
        return words

    def close(self):
        if self.process is not None:
            process, self.process = self.process, None
            process.stdin.close()
            try:
                code = process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)
                raise RuntimeError("Native teacher did not close")
            error = process.stderr.read().decode("utf8", errors="replace")
            process.stdout.close()
            process.stderr.close()
            if code != 0:
                raise RuntimeError(f"Native teacher exit {code}: {error}")
        # Injected clients remain owned by the caller.

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()


def fit_schema(train_words):
    """Freeze only features observed in the supplied TRAIN accepted words."""
    counts = Counter()
    for word in train_words:
        features = set(word["features"])
        if not features <= ALL_FEATURES:
            raise ValueError("Unknown feature outside the frozen design")
        counts.update(features)
    features = sorted(counts)
    if not 1 <= len(features) <= 128:
        raise ValueError("Empty or oversized TRAIN feature vocabulary")
    return dict(
        abi=ABI, dimension=len(features), features=features,
        counts={f: counts[f] for f in features},
        vocabulary_source="TRAIN_ACCEPTED_MODEL_PREDICTIONS_ONLY",
        label_origin="FROZEN_P119_PSEUDO_LABEL_NOT_HUMAN_GOLD",
        feature_design_max=len(ALL_FEATURES),
        surface_control="SHA256_P120_SURFACE1_length_bucket_and_last_1_2_3_4_codepoints",
        mask="ONLY_ACCEPTED_MORPH_WORDS_BOTH_ARMS; all omitted spans mask zero",
        offsets="Unicode codepoints; exclusive end",
        teacher_usage="TRAIN auxiliary targets only; never causal inputs or evaluation labels",
    )


def feature_indices(word, schema):
    index = {feature: i for i, feature in enumerate(schema["features"])}
    if schema["dimension"] != len(index):
        raise ValueError("Malformed TRAIN schema")
    try:
        return sorted({index[f] for f in word["features"]})
    except KeyError as error:
        raise ValueError("Feature absent from the frozen TRAIN vocabulary") from error


def surface_features(surface, dimension):
    """Surface-only control: five hashed labels, collisions deduplicated.

    This function receives no morphology, lexeme, root ID, or semantic feature
    count. It uses exact suffix characters and a capped surface length bucket.
    """
    if not isinstance(surface, str) or not surface or not 1 <= dimension <= 128:
        raise ValueError("Invalid surface control input")
    atoms = [f"length:{min(len(surface), 16)}"]
    atoms.extend(f"last{n}:{surface[-n:]}" for n in (1, 2, 3, 4))
    return sorted({
        int.from_bytes(hashlib.sha256(("P120-SURFACE1:" + atom).encode("utf8")).digest()[:8], "little")
        % dimension for atom in atoms
    })


def _self_test():
    text = "🙂 evlerimizden?"
    path = dict(root_pos="NOUN", final_pos="NOUN", parts=[
        dict(kind="ROOT", surface="ev", lemma="ev", lexeme_id="unused"),
        dict(kind="AFFIX", surface="ler", record_id="clE0001", morpheme_id="NUMBER_PL"),
        dict(kind="AFFIX", surface="imiz", record_id="ylE0020", morpheme_id="POSS_1_PLUR"),
        dict(kind="AFFIX", surface="den", record_id="hlE0026", morpheme_id="CASE_ABL"),
    ])
    spans = [
        dict(start=0, end=2, raw="🙂 ", route="BPE", accepted_path=None, proposal={"path": path}),
        dict(start=2, end=14, raw="evlerimizden", route="MORPH", accepted_path=path,
             admission={"accepted": True}, boundary={"allowed": True}),
        dict(start=14, end=15, raw="?", route="BPE", accepted_path=None),
    ]
    analysis = dict(raw=text, lossless=True, a1_contract_id=CONTRACT, spans=spans)
    words = collect_from_analysis(text, analysis)
    assert len(words) == 1 and words[0]["start"] == 2 and words[0]["end"] == 14
    assert words[0]["features"] == sorted([
        "ROOT_POS:NOUN", "FINAL_POS:NOUN", "FN:NUMBER_PL",
        "FN:POSS_1_PLUR", "FN:CASE_ABL", "AFFIX_COUNT:3",
    ])
    schema = fit_schema(words)
    assert feature_indices(words[0], schema) == list(range(6))
    assert surface_features("evlerimizden", 100) == surface_features("evlerimizden", 100)
    assert surface_features("abc1234", 100) == surface_features("xyz1234", 100)
    assert all(0 <= i < 100 for i in surface_features("🙂İ", 100))
    # Rejected candidate proposals must not be auxiliary targets.
    rejected = json.loads(json.dumps(analysis))
    rejected["spans"][1].update(route="BPE", accepted_path=None,
                                 admission={"accepted": False}, proposal={"path": path})
    assert collect_from_analysis(text, rejected) == []
    # A different root ID and lemma cannot change features.
    changed = json.loads(json.dumps(analysis))
    changed["spans"][1]["accepted_path"]["parts"][0].update(lemma="different", lexeme_id="other")
    assert collect_from_analysis(text, changed) == words
    # Zero-surface real affix events remain counted.
    zero = json.loads(json.dumps(analysis))
    zero["spans"][1]["accepted_path"]["parts"].append(
        dict(kind="AFFIX", surface="", record_id="ksE0000", morpheme_id="AGR_3_SING"))
    zword = collect_from_analysis(text, zero)[0]
    assert "AFFIX_COUNT:4+" in zword["features"] and "FN:AGR_3_SING" in zword["features"]
    bad = json.loads(json.dumps(analysis))
    bad["spans"][1]["end"] -= 1
    try:
        collect_from_analysis(text, bad)
    except ValueError:
        pass
    else:
        raise AssertionError("Broken Unicode span was accepted")
    print(json.dumps(dict(status="PASS", synthetic_contract_checks=7,
                          native_inference_performed=False, feature_design_max=len(ALL_FEATURES))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--schema", type=Path)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        _self_test()
        return
    if any(value is None for value in (args.input, args.output, args.schema, args.summary)):
        parser.error("--input, --output, --schema, and --summary are required")
    for path in (args.output, args.schema, args.summary):
        if path.exists():
            raise FileExistsError(path)
    rows = _json(args.input)
    if isinstance(rows, dict):
        rows = rows["train"]
    if not isinstance(rows, list):
        raise ValueError("Input must be a TRAIN list or a dict with train list")
    seen = set()
    counts = Counter()
    all_words = []
    started = time.perf_counter()
    with TeacherFeatures() as teacher, args.output.open("x", encoding="utf8", newline="\n") as out:
        for index, row in enumerate(rows):
            if not isinstance(row, dict) or row.get("split", "train").lower() != "train":
                raise ValueError("Only TRAIN records are permitted")
            identifier = str(row.get("id", index))
            if identifier in seen:
                raise ValueError("Duplicate TRAIN identifier")
            seen.add(identifier)
            text = row["text"]
            words = teacher.collect(text)
            for word in words:
                counts.update(word["features"])
            all_words.extend(words)
            json.dump(dict(id=identifier, text_sha256=hashlib.sha256(text.encode("utf8")).hexdigest(),
                           chars=len(text), words=words), out, ensure_ascii=False)
            out.write("\n")
            if (index + 1) % 100 == 0:
                out.flush()
                print(f"TEACHER_TRAIN {index + 1}/{len(rows)} words={teacher.accepted_words}", flush=True)
        teacher_stats = dict(documents=teacher.documents, accepted_words=teacher.accepted_words,
                             native_collect_seconds=teacher.seconds)
    schema = fit_schema(all_words)
    _dump_exclusive(args.schema, schema)
    _dump_exclusive(args.summary, dict(
        status="PASS", abi=ABI, **teacher_stats, seconds=time.perf_counter() - started,
        input_sha256=sha(args.input), output_sha256=sha(args.output), schema_sha256=sha(args.schema),
        code_sha256=sha(__file__), binary_sha256=sha(P119 / "bin/candidate.exe"),
        parent_receipt_sha256=sha(P119 / "release-receipt.json"),
        registry_sha256=sha(P83_DATA / "semantic-registry.json"),
        feature_counts=dict(sorted(counts.items())), feature_dimension=schema["dimension"],
        evaluation_analyzed=False, human_gold=False, causal_input_changed=False,
    ))


if __name__ == "__main__":
    main()
