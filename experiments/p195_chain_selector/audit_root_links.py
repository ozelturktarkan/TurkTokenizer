"""Read-only candidate/UD concordance over the archived P195 root comparison."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path

from codec_p21 import Tokenizer as Codec
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p177_document_train.valency import READERS
from experiments.p180_bulk_admission.run import P21, records
from experiments.p181_path_support.run import context
from experiments.p182_object_scope.training import blocks, normalized
from experiments.p195_chain_selector.model import physical_paths
from r5.lexicon import lower
from training_controls.architecture_p21.data import load_provider
from turktokenizer_izole import IsolatedTokenizer
from types import SimpleNamespace

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "inceleme-557.json"
PAUSES = {"önce", "sonra", "hemen", "henüz", "yeniden", "tekrar", "daha", "iyice"}
CASES = {"Dat":"CASE_DAT","Acc":"CASE_ACC","Abl":"CASE_ABL","Loc":"CASE_LOC","Gen":"CASE_GEN"}


def window(r):
    ctx = context(r["text"])
    u = ctx.units[r["unit"]]
    words, i = ctx.words(u), u.index
    assert words[i] == r["word"]
    return words, i


def left_argument(words,i):
    j = i-1
    if j >= 0 and lower(words[j]) in PAUSES:
        j -= 1
    return words[j] if j >= 0 and words[j].isalpha() else None


def train_links(forms):
    # Remove TRAIN sentences identical to a DEV or CALIB sentence; duplicate
    # sentences never count twice. BOUN without doc IDs counts as one group.
    blocked = {normalized(r["text"]) for split in ("calib","dev")
               for r in records(P21/(split+"-aligned-units.jsonl.gz"))}
    seen = set()
    links = defaultdict(dict)
    for path in READERS:
        for doc, meta, rows in blocks(path):
            text = meta["text"]
            sig = normalized(text)
            if sig in blocked or sig in seen:
                continue
            seen.add(sig)
            tokens = {t[0]:t for t in rows if t[0].isdigit()}
            for t in tokens.values():
                raw = lower(t[1])
                if raw not in forms or t[7].split(":")[0] not in {"obj","iobj","obl","nmod"}:
                    continue
                head = tokens.get(t[6])
                if head is None or int(t[0]) >= int(head[0]):
                    continue
                case = next((c for c in CASES if "Case="+c in t[5].split("|")),None)
                if not case:
                    continue
                slot = (raw, CASES[case], lower(head[2]), head[3])
                group = path.parent.name+":"+(doc or "all")
                links[slot].setdefault(group, dict(sentence=meta["sent_id"], relation=t[7],
                                                   dependent=t[1], head=head[1]))
    return links


def canonical(v):
    return json.dumps(v,ensure_ascii=False,separators=(",",":"))


def run():
    source = json.loads(SOURCE.read_text(encoding="utf8"))
    rows = [r for r in source["rows"] if r["flags"]["other_root"] and r["category"] in {"root","correct"}]
    forms, wanted = set(), set()
    for r in rows:
        ws,i = window(r)
        wanted.update(ws[max(0,i-2):i+2])
        if a := left_argument(ws,i):
            forms.add(lower(a))
    links = train_links(forms)
    codec = Codec()
    iso = IsolatedTokenizer(SimpleNamespace(codec=codec))
    by_id = {v:k for k,v in iso.special_ids.items()}
    cache = load_provider(wanted).cache

    @lru_cache(maxsize=None)
    def candidates(raw):
        native = cache.get(raw)
        if not native or not native["search_complete"]:
            return {}
        return physical_paths(raw,native["paths"],codec)

    def iso_labels(ids):
        return [by_id[v] for v in iso.project(ids) if v in by_id]

    report = []
    for r in rows:
        ws,i = window(r)
        physical = candidates(ws[i])
        a,b = map(canonical,(r["selected"],r["reference"]))
        if a not in physical:
            raise ValueError("Seçili fiziksel yol arşivde bulunamadı")
        opts = {k:json.loads(k) for k in physical}
        roots = {tuple(p[:2]) for p in opts.values()}
        arg = left_argument(ws,i)
        neighbor_keys = [json.loads(k) for k in candidates(arg)] if arg else []
        cases = {p[2][-1][0] for p in neighbor_keys if p[2]}
        nominations = {}
        def propose(name, keys, witness):
            group = {tuple(opts[k][:2]) for k in keys}
            if group and len(roots)>1:
                nominations[name] = dict(roots=sorted(group), matching_paths=list(sorted(keys)), witness=witness)

        trained = {}
        for root,pos in sorted(roots):
            for case in sorted(cases.intersection(CASES.values())):
                docs = links.get((lower(arg),case,root,pos))
                if docs:
                    trained.setdefault((root,pos),[]).append(dict(case=case, documents=docs))
        if trained:
            propose("TRAIN_direct", [k for k,p in opts.items() if tuple(p[:2]) in trained],
                    [dict(root=g, argument=arg, attestations=v) for g,v in trained.items()])
        # A possible dative or an explicitly dated locative before an -An
        # participle. The inflected relative and the noun rival can both be plural.
        dated = (arg is not None and lower(arg) in {"yılında","yıllarında","senesinde","senelerinde"}
                 and any(t.isdigit() for t in ws[max(0,i-9):i]))
        if "CASE_DAT" in cases or (dated and "CASE_LOC" in cases):
            propose("DAT_or_dated_LOC_PART_AN",
                    [k for k,p in opts.items() if any(e=="PART_AN" for e,_ in p[2])],
                    dict(argument=arg, dated=dated))
        if i>0 and lower(ws[i-1])=="bir" and i+1<len(ws):
            right = [json.loads(k) for k in candidates(ws[i+1])]
            if any(any(e.startswith("POSS_") for e,_ in p[2]) for p in right):
                propose("bir_GEN_POSS", [k for k,p in opts.items() if p[2] and p[2][-1][0]=="CASE_GEN"],
                        dict(right=ws[i+1]))
        if i>0 and lower(ws[i-1]) in {"çok","daha","en","pek"}:
            propose("degree_ADJ_copula",[k for k,p in opts.items() if p[1]=="ADJ"
                    and any(e.startswith("COP_") for e,_ in p[2])],
                    dict(modifier=ws[i-1]))

        # Reference is used only here, after all hypotheses have been collected.
        for n in nominations.values():
            if len(n["roots"])==1:
                g = list(n["roots"][0])
                n["outcome"] = ("reference" if g==r["reference"][:2] else
                                "selected" if g==r["selected"][:2] else "other")
            else:
                n["outcome"] = "ambiguous"
        same = [k for k,ids in physical.items() if k!=a and ids!=physical[a]
                and iso.project(ids)==iso.project(physical[a])]
        report.append(dict(split=r["split"],id=r["id"],unit=r["unit"],word=ws[i],text=r["text"],
                           cohort=r["category"],selected=r["selected"],reference=r["reference"],
                           selected_iso=iso_labels(physical[a]),reference_iso=iso_labels(physical[b]) if b in physical else None,
                           reference_encodable=b in physical,merged_alternatives=same,
                           reference_was_distinct_and_merged=b in same,
                           nominations=nominations))
    counts = {}
    for split in ("DEV","CALIB"):
        counts[split] = {}
        for group in ("root","correct"):
            sample = [r for r in report if r["split"]==split and r["cohort"]==group]
            votes = defaultdict(Counter)
            for r in sample:
                for k,n in r["nominations"].items():
                    votes[k][n["outcome"]]+=1
            counts[split][group]=dict(n=len(sample),selected_iso=sum(bool(r["selected_iso"]) for r in sample),
                  reference_iso=sum(bool(r["reference_iso"]) for r in sample),
                  uncodable_reference=sum(not r["reference_encodable"] for r in sample),
                  merged_any=sum(bool(r["merged_alternatives"]) for r in sample),
                  merged_reference=sum(r["reference_was_distinct_and_merged"] for r in sample),links=votes)
    assert (counts["DEV"]["root"]["n"],counts["DEV"]["correct"]["n"])==(63,261)
    atomic_json(BASE/"inceleme-63.json",dict(base="P185",source=SOURCE.name,isolated_ids=iso.special_ids,
                method="Arşivdeki kodlanabilir kökler arasında tek kök desteği aranır. Bir kökte birden fazla tam yol kalabilir. TRAIN kaydında bir rakibin geçmemesi olumsuz dilbilgisi kanıtı değildir. DEV ve CALIB geliştirmede kullanılmıştır.",
                counts=counts,rows=report))
    print(json.dumps(counts,ensure_ascii=False))


if __name__=="__main__":
    run()
