"""Read-only root counterfactual on IMST TRAIN and the archived P193 disagreements."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256

from boundary_p21 import boundaries
from candidates_p21 import encodable
from context_p21 import prepare_text, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import P21, P25, read, records
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import aligned, blocks, normalized
from experiments.p189_context_gate.pilot import P185_RUN
from experiments.p193_structural import model
from experiments.p194_root_audit.witness import BASE, METHODS, Witness, effect, normal, vote
from stable_p21 import ROOT

IMST = ROOT/"data/a1a2a3-sources-v1/IMST/tr_imst-ud-train.conllu"
P192 = ROOT/"experiments/p192_person_context/runs/20261205T060841653948Z"
P193 = ROOT/"experiments/p193_structural/runs/20261205T065734834813Z"


def observed(raw):
    return bool(raw and raw.isalpha() and raw.islower())


def compare(witness, raw, baseline, competitors, gold):
    readings=witness.evidence(raw)
    arms={}
    for method in METHODS:
        after,reason=vote(baseline,competitors,readings[method])
        arms[method]=dict(after=after,reason=reason,effect=effect(baseline,after,gold),
                          evidence=sorted(readings[method]))
    return arms


def document_roles(documents):
    ranked=sorted(set(documents),key=lambda doc:sha256(("P194/"+doc).encode()).digest())
    return {doc:("A","B")[i%2] for i,doc in enumerate(ranked)}


def imst_plan():
    reviewed={r["document"] for name in ("focus.json","review-results.json") for r in read(P192/name)
              if r["document"].startswith("IMST:")}
    docs=set()
    frequency=Counter()
    for d,meta,_ in blocks(IMST):
        if not d:
            raise ValueError("IMST belge kimliği eksik")
        docs.add("IMST:"+d)
        frequency[normalized(meta["text"])]+=1
    blocked={s for s,n in frequency.items() if n>1}
    # Only text, never labels, is used when detecting overlap with previous material.
    for row in records(TRAIN):
        key=normalized(" ".join(t["raw"] for t in row["tokens"]))
        if key in frequency:
            blocked.add(key)
    for split in ("calib","dev"):
        previous=None
        for row in records(P21/(split+"-aligned-source.jsonl.gz")):
            if row["id"]!=previous:
                previous=row["id"]
                key=normalized(row["text"])
                if key in frequency:
                    blocked.add(key)
    held_signatures=set(read(P25/"document-plan.json")["context_by_id"].values())
    return document_roles(docs-reviewed),reviewed,blocked,held_signatures


def primary(parent,witness,tick):
    roles,reviewed,blocked,held_signatures=imst_plan()
    skips=Counter()
    examples=[]
    seen=set()

    @lru_cache(maxsize=8192)
    def roots_for(raw):
        native=parent.analyzer.candidates(raw)
        if not native["search_complete"]:
            return (), "incomplete"
        if not model.scope(raw,native["paths"]):
            return (), "name_or_no_paths"
        roots={model.parse(p["key"])[0] for p in native["paths"] if encodable(p,parent.codec)}
        return tuple(sorted(roots)), None

    for n,(doc,meta,tokens) in enumerate(blocks(IMST),1):
        if n%500==0:
            tick(f"IMST TRAIN {n} cümle")
        group="IMST:"+doc
        if group in reviewed:
            skips["known_focus_sentences"]+=1
            continue
        text,sid=meta["text"],meta["sent_id"]
        ctx=prepare_text(text)
        if normalized(text) in blocked or signature(ctx) in held_signatures:
            skips["overlap_or_duplicate_sentences"]+=1
            continue
        offsets=aligned(text,tokens)
        if not offsets:
            skips["unaligned_sentences"]+=1
            continue
        limits=boundaries(ctx)
        units={(ctx.units[j].start,ctx.units[j].end):(j,ctx.units[j]) for j in limits}
        for token in tokens:
            raw=token[1]
            if not observed(raw) or token[0] not in offsets:
                continue
            unit=units.get(offsets[token[0]])
            if not unit or not limits[unit[0]]["allowed"]:
                skips["unaligned_or_boundary_tokens"]+=1
                continue
            if token[3]=="PROPN":
                skips["annotated_name_tokens"]+=1
                continue
            roots,why=roots_for(raw)
            if len(roots)<2:
                skips[why or "fewer_than_two_roots"]+=1
                continue
            j,u=unit
            native=parent.analyzer.candidates(raw)
            d=parent.ranker.choose(ctx.words(u),u.index,native["paths"],parent.codec)
            if not d or not encodable(d["path"],parent.codec):
                skips["missing_encodable_baseline"]+=1
                continue
            before=model.parse(d["path"]["key"])[0]
            key=(group,sid,j)
            if key in seen or ctx.words(u)[u.index]!=raw:
                raise ValueError("IMST konumu uyuşmuyor "+sid)
            seen.add(key)
            lemma=normal(token[2])
            # UD lemmas can denote a derived stem. Score only a literal match to a native root.
            gold=lemma if lemma in roots else None
            verdict=parent.gate.decide(raw,d,True,True)
            arms=compare(witness,raw,before,roots,gold)
            examples.append(dict(document=group,half=roles[group],id=sid,unit=j,word=raw,text=text,
                                 candidates=roots,before=before,reference=gold,source_lemma=token[2],
                                 upos=token[3],p185_reason=verdict["reason"],p185_path=d["path"]["key"],
                                 listed_surface=bool(arms["listed"]["evidence"]),arms=arms))
    return examples,dict(document_roles=roles,excluded_focus_documents=sorted(reviewed),
                         blocked_texts=len(blocked),skips=skips)


def archive(witness):
    examples=[]
    cohort=Counter()
    for r in read(P193/"changes.json"):
        if r["arm"]!="A3_A2" or r["before"]==r["after"]:
            continue
        before=model.parse(r["before"])[0]
        rival=model.parse(r["after"])[0]
        if not observed(r["word"]) or any(model.proper(r[k]) for k in ("before","after","reference")):
            raise ValueError("P193 özel ad dışlama kapsamı uyuşmuyor")
        cohort["same" if before==rival else "rival"]+=1
        roots=sorted({before,rival})
        gold=model.parse(r["reference"])[0] if r["reference"] else None
        arms=compare(witness,r["word"],before,roots,gold)
        if before==rival and any(a["reason"]!="same_root" for a in arms.values()):
            raise ValueError("Aynı köke müdahale")
        examples.append(dict(document=r["document"],id=r["id"],unit=r["unit"],text=r["text"],word=r["word"],
                             before=before,rival=rival,reference=gold,candidates=roots,arms=arms))
    if cohort!={"same":49,"rival":31}:
        raise ValueError("P193 kayıt paydası uyuşmuyor")
    return examples


def summary(rows,method):
    counts=Counter()
    reasons=Counter()
    good_docs,good_roots=set(),set()
    for r in rows:
        arm=r["arms"][method]
        counts["positions"]+=1
        reasons[arm["reason"]]+=1
        counts[arm["effect"]]+=1
        if r["reference"] is not None:
            counts["scored"]+=1
            counts["baseline_correct"]+=int(r["before"]==r["reference"])
            counts["after_correct"]+=int(arm["after"]==r["reference"])
        if arm["effect"]=="fixed":
            good_docs.add(r["document"])
            good_roots.add(r["reference"])
    counts["net"]=counts["after_correct"]-counts["baseline_correct"]
    if counts["net"]!=counts["fixed"]-counts["lost"]:
        raise ValueError("Kök kazanım hesabı uyuşmuyor")
    return dict(counts=counts,reasons=reasons,gain_docs=len(good_docs),gain_roots=len(good_roots))


def summarize(rows):
    return {m:summary(rows,m) for m in METHODS}


def execute(out,tick):
    tick("Kalbur dış tanığı ve P185 kimlikleri")
    witness=Witness.load()
    parent=model.p185.tokenizer()
    prior=read(P185_RUN/"result.json")
    if (parent.a1_contract_id,parent.scorer.model_id,parent.gate.model_id)!=(prior["a1"],prior["a3"],prior["gate"]):
        raise ValueError("P185 kimliği uyuşmuyor")
    tick("IMST TRAIN belge ayrımı ve sözcük konumları")
    rows,plan=primary(parent,witness,tick)
    atomic_json(out/"train-decisions.json",rows)
    atomic_json(out/"documents.json",plan)
    tick("Sabit yöntemle P193 arşivindeki rakip ve eş kökler")
    old=archive(witness)
    atomic_json(out/"p193-decisions.json",old)
    splits={h:summarize([r for r in rows if r["half"]==h]) for h in ("A","B")}
    all_rows=summarize(rows)
    unseen=summarize([r for r in rows if not r["listed_surface"]])
    # An improvement must recur across documents; no DEV decisions tune the rule.
    supported=(all(splits[h]["dictionary"]["counts"]["net"]>0 for h in splits)
               and unseen["dictionary"]["counts"]["net"]>0 and all_rows["dictionary"]["gain_roots"]>=2)
    return dict(primary=all_rows,halves=splits,unlisted=unseen,soft_rejects=summarize(
                [r for r in rows if r["p185_reason"]=="P180_BPE"]),
                archived=summarize([r for r in old if len(r["candidates"])==2]),
                same_root=summarize([r for r in old if len(r["candidates"])==1]),
                supported=supported,same_controls=49,scorer=parent.scorer.model_id,gate=parent.gate.model_id,
                a1=parent.a1_contract_id,external_revision="8fcbeff2a6a8aa61bf4b8aa5d18a441b1e1a6db4")
