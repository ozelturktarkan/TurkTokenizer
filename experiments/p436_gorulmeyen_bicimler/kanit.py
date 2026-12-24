"""Sabit aday yollarından okunan göstergeler. Bağlamdan veya veriden model kurulmaz."""
import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations

import bootstrap
from r5.lexicon import lower
from .hazirla import require

OK = {"unique","multiple"}
GAP = {"empty","root_gap","pos_gap","path_gap"}
VALID = OK | GAP


def parts(key):
    root,pos,events,last = json.loads(key)
    return lower(root),pos,(pos,tuple(map(tuple,events)),last)


def sha(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False).encode()).hexdigest()


class Index:
    def __init__(self):
        self.lemma,self.typed,self.paths,self.forms,self.shapes = (set() for _ in range(5))

    def add(self,key,form):
        self.forms.add(lower(form))
        if key in self.paths:
            return
        root,pos,shape = parts(key)
        self.lemma.add(root)
        self.typed.add((root,pos))
        self.shapes.add(shape)
        self.paths.add(key)

    def sizes(self):
        return {k:len(v) for k,v in vars(self).items()}

    def flags(self,key,form):
        root,pos,shape = parts(key)
        return dict(form=lower(form) in self.forms,lemma=root in self.lemma,typed=(root,pos) in self.typed,
                    path=key in self.paths,shape=shape in self.shapes)


def context_words(words,idx):
    # P21 feature_groups: yerel üç komşu ve noktalama sınırına dek 4–12 uzaklık.
    yield words[idx]
    for direction in (-1,1):
        for dist in range(1,13):
            j = idx+direction*dist
            if j<0 or j>=len(words):
                break
            if dist>=4 and any(words[k] in {".",";","!","?"} for k in range(min(idx,j)+1,max(idx,j))):
                break
            yield words[j]


def surface(raw,exact,folded,context,authored):
    w = lower(raw)
    if raw in exact:
        return "exact"
    if w in folded:
        return "folded"
    if w in context:
        return "unit"
    if w in authored:
        return "authored"
    return "new"


def novelty(ref):
    if not ref["lemma"]:
        return "new_root"
    if not ref["typed"]:
        return "new_pos"
    if ref["path"]:
        return "known_path"
    return "known_pattern" if ref["shape"] else "new_pattern"


def registry(key,lemmas,typed):
    root,pos,_ = parts(key)
    return "typed" if (root,pos) in typed else "other_pos" if root in lemmas else "missing"


def overlaps(records):
    stats = {}
    grouped = defaultdict(list)
    for r in records:
        if r["group"]!=-1:
            grouped[r["role"]].append(r)
    for name,group in sorted(grouped.items()):
        stats[name] = dict(sentences=len(group),documents=len({r["document"] for r in group}),
                           words=sum(r["words"] for r in group))
    shared = {}
    marked = set()
    for a,b in combinations(sorted(grouped),2):
        hits = {}
        for k in ("document","signature","old","folded"):
            common = {r[k] for r in grouped[a]} & {r[k] for r in grouped[b]}
            hits[k]=sorted(common)
            if k=="folded" and "ranker_fit" in (a,b):
                marked.update(common)
        shared[a+"+"+b] = hits
    return stats,shared,marked


def record(r,extra,ref,positive,pool,lexicon):
    key,raw = r["gold_key"],r["raw"]
    base = {k:r[k] for k in ("address","document","signature","slot","raw","role","status","selector",
                                "gold_key","proposal_key","candidates")}
    base.update(extra)
    eligible = r["status"] in VALID
    base["comparable"]=eligible
    if not eligible:
        require(r["selector"]=="outside","Dışarıda")
        return base
    require(key and r["selector"] in ("absent","different","no_choice","match"),"Hedef")
    root,pos,shape = parts(key)
    known = ref.flags(key,raw)
    typed = registry(key,*lexicon)
    chosen = r["proposal_key"]
    pred_root,pred_pos,_ = parts(chosen) if chosen else (None,None,None)
    base.update(reference=known,positive=positive.flags(key,raw),pool=pool.flags(key,raw),
                novelty=novelty(known),lexicon=typed,root=root,pos=pos,
                inflected=bool(shape[1]),proposal_root=pred_root==root,
                proposal_typed=(pred_root,pred_pos)==(root,pos))
    return base


def stats(rows):
    valid = [r for r in rows if r["comparable"]]
    status = Counter(r["status"] for r in rows)
    choices = Counter(r["selector"] for r in rows)
    present = len([r for r in valid if r["status"] in OK])
    require(present==sum(choices[k] for k in ("match","different","no_choice")) and
            len(valid)==present+choices["absent"],"Tekil sonuç")
    return dict(n=len(rows),valid=len(valid),forms=len({r["fold"] for r in valid}),
        roots=len({r["root"] for r in valid}),documents=len({r["document"] for r in valid}),
        unique=len({(r["signature"],r["slot"]) for r in valid}),present=present,
        matched_roots=sum(r["proposal_root"] for r in valid),
        matched_typed=sum(r["proposal_typed"] for r in valid),status=status,choice=choices,
        lexicon=Counter(r["lexicon"] for r in valid),types=Counter(r["pos"] for r in valid),
        novelty=Counter(r["novelty"] for r in valid))
