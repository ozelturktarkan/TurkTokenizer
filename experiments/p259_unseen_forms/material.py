"""Bind this review to frozen artifacts and the actual P21 inner training split."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import unicodedata

from context_p21 import MORPH_KINDS, prepare_text, signature, source_view
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
P21 = ROOT / "results_architecture_p21"
P258 = BASE.parent / "p258_cok_inner_review"
NATURAL = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
AUTHORED = ROOT / "results_architecture_p17/curriculum-train-metadata.json"
UNITS = P21 / "inner-aligned-units.jsonl.gz"
SOURCE = P21 / "inner-aligned-source.jsonl.gz"
META = P21 / "native-trained/example-metadata.jsonl.gz"
MASK = META.parent / "training-labels.npz"
FREQ = P21 / "inner-frequencies.json"
PLAN = P21 / "document-plan.json"
ARCHIVE = P21 / "inner-proposal-evaluation.json"
ARTIFACTS = (NATURAL, AUTHORED, UNITS, SOURCE, META, MASK, FREQ, PLAN, ARCHIVE,
             P21 / "inner-fit.json", P21 / "inner-weights.npy")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def records(path):
    with gzip.open(path, "rt", encoding="utf8") as stream:
        yield from map(json.loads,stream)


def verify_inputs():
    prep = BASE / "preparation.json"
    pinned = read(prep)["inputs"]
    for name, expected in pinned.items():
        if digest(ROOT / name) != expected:
            raise ValueError("P259 girdisi değişti " + name)
    receipts = {f:read(f / "release-receipt.json") for f in (NATURAL.parent, AUTHORED.parent, P21)}
    for path in ARTIFACTS:
        folder = next(f for f in receipts if path.is_relative_to(f))
        receipt = receipts[folder]
        key = str(path.relative_to(folder)).replace("/", chr(92))
        if receipt["sealed_used"] or pinned[path.relative_to(ROOT).as_posix()] != receipt["artifact_sha256"][key]:
            raise ValueError("Arşiv makbuzu farklı " + path.name)
    anchor = P258 / "cases.json"
    if read(P258 / "receipt.json")["output_sha256"][anchor.relative_to(ROOT).as_posix()] != digest(anchor):
        raise ValueError("P258 kayıtları değişmiş")
    plan = read(PLAN)
    train = {k for k,g in plan["documents"].items() if g == 0}
    held = {k for k,g in plan["documents"].items() if g == 1}
    if (plan["sealed_read"] or plan["heldout_labels_used"] or set(plan["roles"]) != held
            or (len(train),len(held),len(plan["documents"])) != (220,51,271)
            or Counter(plan["roles"].values()) != {"fit":17,"threshold":17,"assessment":17}):
        raise ValueError("P21 iç belge ayrımı farklı")
    ref = read(ARCHIVE)["models"]["aligned"]
    if (ref["units_sha256"] != digest(UNITS) or ref["source_sha256"] != digest(SOURCE)
            or ref["counts"]["units"] != 31617 or ref["counts"]["source_words"] != 32385):
        raise ValueError("P21 iç arşivi değişmiş")
    return digest(prep)


def form(raw):
    text = unicodedata.normalize("NFC",raw)
    return text.translate(str.maketrans("Iİ’‘ʼ","ıi'''")).lower()


def path_parts(key):
    root, pos, events, final = json.loads(key)
    return root, pos, tuple(tuple(e) for e in events), final


def unsupported(key):
    _,pos,events,final = path_parts(key)
    return any(x.startswith("UNSUPPORTED") for x in (pos,final,*(v for e in events for v in e)))


class Exposure:
    def __init__(self):
        self.raw = set()
        self.units = set()
        self.authored = set()
        self.labeled = set()
        self.roots = Counter()
        self.lemmas = set()
        self.patterns = Counter()
        self.paths = Counter()
        self.written = Counter()
        self.fit_paths = Counter()

    def add(self,key,n,authored=False):
        if not key or unsupported(key):
            return
        root,pos,events,final = path_parts(key)
        self.roots[root,pos] += n
        self.lemmas.add(root)
        self.patterns[pos,events,final] += n
        self.paths[key] += n
        if authored:
            self.written[key] += n

    def lookup(self,raw,key):
        f = form(raw)
        flags = dict(raw_train=f in self.raw, unit_train=f in self.units, authored_form=f in self.authored,
                     labeled_form=f in self.labeled)
        info = dict(form=f,seen=any(flags.values()),**flags)
        if key and not unsupported(key):
            root,pos,events,final = path_parts(key)
            rc = self.roots[root,pos]
            pc = self.patterns[pos,events,final]
            kind = ("same_path" if self.paths[key] else "recombined" if rc and pc else
                    "new_pattern" if rc else "new_root" if pc else "both_new")
            info.update(root=root,root_pos=pos,final_pos=final,root_count=rc,lemma_seen=root in self.lemmas,
                        pattern_count=pc,path_count=self.paths[key],support=kind,
                        fit_path_count=self.fit_paths[key],authored_path_count=self.written[key])
        return info


def training(plan,tick):
    """Contexts include unlabelled words. Path counts are separate from CE examples."""
    exposure = Exposure()
    excluded = set(plan["excluded_cross_inner_context_signatures"] + plan["excluded_external_context_signatures"])
    previous = set(plan["previous_cross_inner_source_signatures"])
    docs,contexts = set(),set()
    kept = rejected = 0
    for sentence in records(NATURAL):
        doc = sentence["document"]
        if plan["documents"][doc] != 0:
            continue
        docs.add(doc)
        tokens = sentence["tokens"]
        raw = [t["raw"] for t in tokens]
        ctx,_,_ = source_view(tokens)
        sig = signature(ctx)
        old = sha256(json.dumps(raw,ensure_ascii=False).encode()).hexdigest()
        if sig in excluded or old in previous:
            rejected += 1
            continue
        contexts.add(sig)
        exposure.raw.update(map(form,raw))
        exposure.units.update(form(ctx.text[u.start:u.end]) for u in ctx.units if u.kind in MORPH_KINDS)
        kept += 1
        if kept % 5000 == 0:
            tick(f"P259 · {kept} eğitim cümlesinin yazılışları okundu")
    if docs != {d for d,g in plan["documents"].items() if g==0}:
        raise ValueError("Doğal eğitim belgeleri eksik")
    freq = read(FREQ)
    if freq["authored_counts"] or freq["scope"] != "P20_BOUNDARY_ELIGIBLE_KNOWN_NATURAL_INNER":
        raise ValueError("Eğitim sıklığı kapsamı farklı")
    exposure.labeled.update(map(form,freq["words"]))
    for key,n in freq["paths"].items():
        exposure.add(key,n)
    authored = read(AUTHORED)
    written_contexts = set()
    for r in authored:
        exposure.authored.update(map(form,r["words"]))
        written_contexts.add(signature(prepare_text(r["text"])))
        exposure.add(r["gold_key"],1,authored=True)
    return exposure, contexts, written_contexts, dict(natural_docs=len(docs),natural_sentences=kept,excluded_sentences=rejected,
                                    signatures=len(contexts),authored=len(authored))


def candidates(plan,exposure,contexts):
    """Only the training mask builds support. Inspect held-out candidate keys separately."""
    import numpy as np
    with np.load(MASK,allow_pickle=False) as arrays:
        mask = arrays["inner_group"]
    held = {}
    count = 0
    for m,group in zip(records(META),mask,strict=True):
        if group != m["inner_group"]:
            raise ValueError("P21 örnek maskesi farklı")
        if group == -1:
            continue
        if plan["documents"][m["document"]] != group:
            raise ValueError("P21 belge maskesi farklı")
        sig = m["context_signature"]
        if group == 0:
            if sig not in contexts:
                raise ValueError("Eksik eğitim bağlamı " + m["id"])
            exposure.fit_paths[m["gold_key"]] += 1
            count += 1
        elif group == 1:
            loc = m["id"],m["unit"]
            if sig in contexts or loc in held:
                raise ValueError("İç değerlendirme çakışması " + m["id"])
            held[loc] = m
        else:
            raise ValueError("Bilinmeyen eğitim grubu")
    if count != read(P21/"inner-fit.json")["natural_examples"] or count != 189155:
        raise ValueError("İç eğitim seçicisinin örnek sayısı farklı")
    return held,count
