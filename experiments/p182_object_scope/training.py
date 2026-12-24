"""Use UD arcs to supervise the relation. Inference observes only text and frozen A1 paths."""
from collections import Counter,defaultdict
import hashlib
import json

from context_p21 import prepare_text, signature
from experiments.p177_document_train.valency import READERS
from experiments.p180_bulk_admission.run import P21, np, minimize, expit, records, save
from experiments.p182_object_scope.model import BASE, ACC, POSS, lower, pair, surface
from scipy.sparse import csr_matrix
from stable_p21 import digest


def blocks(path):
    meta,rows,doc = {},[],None
    with path.open(encoding="utf8") as stream:
        for line in stream:
            line = line.rstrip("\r\n")
            if line.startswith("# ") and " = " in line:
                k,v = line[2:].split(" = ",1)
                meta[k] = v
                if k=="newdoc id":
                    doc = v
            elif line and not line.startswith("#"):
                rows.append(line.split("\t"))
            elif not line and rows:
                yield doc,meta,rows
                meta,rows = {},[]
    if rows:
        yield doc,meta,rows


def aligned(text,rows):
    ends = cursor = 0
    offsets = {}
    for t in rows:
        idx,raw = t[:2]
        if "." in idx or (idx.isdigit() and int(idx)<=ends):
            continue
        while cursor<len(text) and text[cursor].isspace():
            cursor += 1
        if not text.startswith(raw,cursor):
            return {}
        if "-" in idx:
            ends = int(idx.split("-")[1])
        else:
            offsets[idx] = (cursor,cursor+len(raw))
        cursor += len(raw)
    return offsets if not text[cursor:].strip() else {}


def relation(t,head,children):
    tags = set(t[5].split("|"))
    obj = t[7].split(":")[0]=="obj" and head is not None and head[3]=="VERB"
    owners = [c for c in children if c[3] in {"NOUN","PROPN","PRON"} and
              (c[7] in {"nmod:poss","compound","compound:nn"} or
               c[7].split(":")[0]=="nmod" and "Case=Gen" in c[5].split("|"))]
    if obj and "Case=Acc" in tags and not any("[psor]" in f for f in tags) and not owners:
        return ACC,"simple_object",[]
    if owners and {"Case=Nom","Person[psor]=3","Number[psor]=Sing"}<=tags:
        return POSS,("compound_object" if obj else "possessive_phrase"),[c[0] for c in owners]
    return None


def normalized(text):
    return hashlib.sha256("".join(lower(text).split()).replace("’","'").encode()).hexdigest()


def collect(obs,plan,out,tick):
    external = set(plan["context_by_id"].values())
    # Read only text for the overlap mask before fitting; no DEV labels or scores.
    texts = {normalized(r["text"]) for split in ("calib","dev")
             for r in records(P21/f"{split}-aligned-units.jsonl.gz")}
    blocked,seen,conflicts = set(),{},set()
    skips = Counter()
    for path in READERS:
        tick(path.parent.name+" TRAIN bağları ve fiziksel yollar")
        for doc,meta,rows in blocks(path):
            sid,text = meta["sent_id"],meta["text"]
            # BOUN lacks document IDs. Treat the entire source as one overlap group.
            group = path.parent.name+":"+(doc or "all")
            ctx = prepare_text(text)
            sent = normalized(text)
            if sent in texts or signature(ctx) in external:
                blocked.add(group)
                continue
            offsets = aligned(text,rows)
            if not offsets:
                skips["unaligned_sentences"] += 1
                continue
            units = {(u.start,u.end):u for u in ctx.units if u.index is not None}
            tokens = {t[0]:t for t in rows if t[0].isdigit()}
            children = defaultdict(list)
            for t in tokens.values():
                children[t[6]].append(t)
            for idx,span in offsets.items():
                t = tokens[idx]
                u = units.get(span)
                if not u or t[3]!="NOUN" or not surface(t[1]):
                    continue
                head = tokens.get(t[6])
                evidence = relation(t,head,children[idx])
                if not evidence:
                    continue
                side,kind,owners = evidence
                tags = set(t[5].split("|"))
                if len(tags & {"Number=Sing","Number=Plur"})!=1:
                    continue
                events = [["NUMBER_PL","-"]] if "Number=Plur" in tags else []
                gold = json.dumps([lower(t[2]),"NOUN",events+[[side,"-"]],"NOUN"],ensure_ascii=False,separators=(",",":"))
                ids = obs.ids(t[1],pair(gold))
                if not ids:
                    skips["missing_or_unencodable_full_pair"] += 1
                    continue
                # The occurrence index is stable across whitespace variants.
                uid = (sent,len("".join(text[:span[0]].split())))
                seen.setdefault(uid,[]).append(dict(group=group,sid=sid,text=text,index=u.index,words=ctx.words(u),
                     gold=gold,side=side,kind=kind,raw=t[1],token=idx,head=t[6],relation=t[7],
                     governor=head[1] if head else None,owner_tokens=owners,ids=ids))
    clean = []
    for uid,rows in seen.items():
        rows = [r for r in rows if r["group"] not in blocked]
        if len({r["gold"] for r in rows})>1:
            conflicts.add(uid)
        elif rows:
            clean.append(rows[0])
    groups = Counter(r["kind"] for r in clean)
    if not all(groups[k] for k in ("simple_object","compound_object","possessive_phrase")):
        raise ValueError("Üç TRAIN yapısının her birinde tanık gerekli. Sayımlar "+str(groups))
    with (out/"train-evidence.jsonl").open("w",encoding="utf8") as file:
        for r in clean:
            file.write(json.dumps({k:v for k,v in r.items() if k!="words"},ensure_ascii=False)+"\n")
    return clean,dict(constructions=groups,by_source=Counter(r["group"].split(":")[0] for r in clean),
                      groups=len({r["group"] for r in clean}),
                      excluded_source_groups=sorted(blocked),conflicting_targets=len(conflicts),skips=skips)


def train(obs,parent,plan,out,tick):
    rows,stats = collect(obs,plan,out,tick)
    tick("A3 nesne ve tamlama bağlamı eğitimi")
    features = [obs.features(r["words"],r["index"],r["gold"]) for r in rows]
    counts = Counter(f for fs in features for f in fs)
    vocab = sorted(f for f,n in counts.items() if n>=2)
    ids = {f:i for i,f in enumerate(vocab)}
    indices,indptr = [],[0]
    for fs in features:
        indices.extend(ids[f] for f in fs if f in ids)
        indptr.append(len(indices))
    x = csr_matrix((np.ones(len(indices)),indices,indptr),shape=(len(rows),len(ids)))
    y = np.array([r["side"]==ACC for r in rows],dtype=float)
    def loss(w):
        z = x@w
        return np.sum(np.logaddexp(0.,z)-y*z)+.5*(w@w),x.T@(expit(z)-y)+w
    fit = minimize(loss,np.zeros(len(ids)),jac=True,method="L-BFGS-B",options={"maxiter":500})
    if not fit.success or not np.isfinite(fit.x).all():
        raise ValueError("A3 eğitim sonucu "+str(fit.message))
    save(out/"scorer.json",dict(weights=dict(zip(vocab,fit.x.tolist())),parent=parent.model_id,
         a1=parent.a1_contract_id,code=digest(BASE/"model.py"),training=digest(BASE/"training.py"),
         train_sources={p.name:digest(p) for p in READERS},evidence=digest(out/"train-evidence.jsonl"),counts=stats))
    return stats
