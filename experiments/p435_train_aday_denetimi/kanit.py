"""Referans, fiziksel konum, aday desteği ve kayıtlı öneri ayrı eksenlerdir."""
from collections import Counter
from itertools import groupby
import hashlib
import json

from .hazirla import require, lines


class Stream:
    """P21 makbuzundaki TRAIN sırasını korur, tek cümleyi bellekte tutar."""
    def __init__(self,path):
        self.it = groupby(lines(path),key=lambda r:r["id"])
        self.head = next(self.it,None)
        self.n = 0

    def sentence(self,sid):
        if self.head is None or self.head[0]!=sid:
            return {}
        rows = list(self.head[1])
        self.head = next(self.it,None)
        self.n += len(rows)
        result = {r["token"]:r for r in rows}
        require(len(result)==len(rows),("Tekrarlı kayıt",sid))
        return result


def split_of(s,sig,plan):
    raw = [t["raw"] for t in s["tokens"]]
    old = hashlib.sha256(json.dumps(raw,ensure_ascii=False).encode()).hexdigest()
    doc = s["document"]
    role = plan["roles"].get(doc,"ranker_fit")
    require((plan["documents"][doc]==0)==(role=="ranker_fit"),"Belge")
    excluded = sig in plan["excluded_external_context_signatures"]
    cross = sig in plan["excluded_cross_inner_context_signatures"] or old in plan["previous_cross_inner_source_signatures"]
    return role, -1 if cross else int(role!="ranker_fit"), excluded


def unsupported(key):
    root,pos,events,last = json.loads(key)
    return pos=="UNSUPPORTED" or last=="UNSUPPORTED" or any(
        a.startswith("UNSUPPORTED") or b=="UNSUPPORTED" for a,b in events)


def classify(gold,keys,complete):
    if not gold:
        return "no_label"
    if unsupported(gold):
        return "unsupported"
    if keys is None:
        return "no_cache"
    if not complete:
        return "incomplete"
    if gold in keys:
        return "unique" if len(keys)==1 else "multiple"
    if not keys:
        return "empty"
    root,pos,*_ = json.loads(gold)
    stems = [json.loads(k)[:2] for k in keys]
    if [root,pos] in stems:
        return "path_gap"
    if any(x[0]==root for x in stems):
        return "pos_gap"
    return "root_gap"


PRESENT = {"unique","multiple"}
ABSENT = {"empty","root_gap","pos_gap","path_gap"}


def proposal(status,chosen,gold):
    if status in ABSENT:
        return "absent"
    if status not in PRESENT:
        return "outside"
    if not chosen:
        return "no_choice"
    return "match" if chosen==gold else "different"


def evaluate_inner(rec,r,keys,bounds):
    key = r["gold_key"]
    wanted = "SPLIT_SOURCE_TOKEN" if bounds[2] is None else (
        "EXACT_NON_MORPH" if r["alignment"]=="non_morph" else "EXACT_MORPH")
    require((rec["raw"],rec["document"],rec["gold_key"],rec["unit"],rec["runtime_status"])==
            (r["raw"],r["document"],key,bounds[2],wanted) and
            [rec["start"],rec["end"]]==list(bounds[:2]),r["address"])
    chosen = rec["decision"]["path"]["key"] if rec["decision"] else None
    if wanted=="EXACT_MORPH" and keys is not None:
        require(rec["reachable"]==bool(key and key in keys) and rec["correct"]==bool(chosen and chosen==key)
                and (not chosen or chosen in keys) and rec["search_complete"]==r["complete"],r["address"])
    return proposal(r["status"],chosen,key), chosen


def pair(r,lookup):
    a,b = [lookup[k] for k in r["addresses"]]
    require([a["raw"],b["raw"]]==[r["owner"],r["head"]] and
            a["signature"]==b["signature"]==r["signature"] and [a["slot"],b["slot"]]==r["slot"]
            and a["document"]==b["document"]==r["document"], r["addresses"])
    require(all(l in a["keys"] and h in b["keys"] for l,h in r["pairs"]),"P434 aday çifti")
    ka,kb = a["gold_key"],b["gold_key"]
    both = a["status"] in PRESENT and b["status"] in PRESENT
    state = "unavailable"
    if both:
        if [ka,kb] in r["pairs"]:
            state = "pair"
        else:
            l = any(x==ka for x,_ in r["pairs"])
            h = any(x==kb for _,x in r["pairs"])
            state = "other_pair" if l and h else "left_only" if l else "right_only" if h else "neither"
    return dict(addresses=r["addresses"],signature=r["signature"],slot=r["slot"],group=r["group"],
                context=r["context"],previous=r["previous"],alert=r["alert"],cohort=r["cohort"],
                overlap=r["nominal"]["flags"]["OWNER_ALT"] and r["counter"]["signal"]["joint"],
                left=a,right=b,compatibility=state,
                reference_pronoun=kb in r["right"]["pronouns"],
                reference_modifier=kb in r["right"]["modifiers"],
                reference_possessive=kb in r["right"]["possessive"],
                applied=False)


def summary(rows):
    return dict(n=len(rows),unique=len({(r["signature"],*r["slot"]) for r in rows}),
                pair=Counter(r["compatibility"] for r in rows),
                left=Counter(r["left"]["status"] for r in rows), right=Counter(r["right"]["status"] for r in rows),
                pronoun=sum(r["reference_pronoun"] for r in rows),modifier=sum(r["reference_modifier"] for r in rows),
                possessive=sum(r["reference_possessive"] for r in rows))
