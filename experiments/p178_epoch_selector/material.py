"""Fixed document roles and coverage of actual training inputs."""
from collections import Counter, defaultdict
import hashlib
from pathlib import Path

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p176_poss_acc_refit import data, model
from experiments.p177_document_train import run as parent
from path_ranker_p21 import lower

BASE = Path(__file__).resolve().parent


def summarize():
    meta = parent.verify()
    catalog = data.read(parent.CATALOG)
    held = list(data.records(parent.HOLD))
    docs = {r[0] for r in held}
    # Repeated whole sentences in different documents stay in the same role.
    groups = {d:d for d in docs}
    def root(d):
        while groups[d] != d:
            groups[d] = groups[groups[d]]
            d = groups[d]
        return d
    owner = {}
    for doc,_,_,signature,*_ in held:
        a,b = sorted((root(doc),root(owner.setdefault(signature,doc))))
        groups[b] = a
    assignment = {}
    for doc in sorted(docs):
        token = hashlib.sha256(("P178/1/"+root(doc)).encode()).digest()
        assignment[doc] = "validation" if token[0] < 170 else "assessment"
    stats = {}
    for role in ("validation","assessment"):
        counts = Counter()
        for doc,_,_,_,words,i,j,_,_ in held:
            if assignment[doc] == role:
                counts[model.parse(catalog[words[i]]["keys"][j])[2][-1][0]] += 1
        if set(counts) != model.ENDINGS:
            raise ValueError("Belge ayrımında iki işlev gerekli")
        stats[role] = dict(counts=counts,documents=sum(v==role for v in assignment.values()))
    by_form = defaultdict(lambda: defaultdict(set))
    frequency = Counter()
    for doc,_,_,_,words,i,j,_,_ in data.records(parent.TRAIN):
        if doc in assignment:
            raise ValueError("TRAIN belge çakışması")
        key = catalog[words[i]]["keys"][j]
        lemma,_,events,_ = model.parse(key)
        form = (lower(words[i]),lemma)
        side = events[-1][0]
        by_form[form][side].add(doc)
        frequency[form,side] += 1
    coverage = [dict(surface=w,root=l,**{s:dict(rows=frequency[(w,l),s],documents=len(by_form[w,l][s]))
                                        for s in sorted(model.ENDINGS)}) for w,l in sorted(by_form)]
    if sum(frequency.values()) != meta["train_count"]:
        raise ValueError("TRAIN sayımı farklı")
    count = sum(all(r[s]["documents"] for s in model.ENDINGS) for r in coverage)
    atomic_json(BASE/"train-coverage.json",coverage)
    atomic_json(BASE/"document-roles.json",dict(roles=assignment,summary=stats,training_rows=sum(frequency.values()),
                forms_with_both=count,forms_total=len(coverage),material_sha256=meta["material_sha256"]))
