"""Proof of unchanged score evidence; no labels, IDs or acceptance targets."""
import hashlib
import json
import math
from experiments.p166_pair_local.rules import apply, possibly_active

VERSION = 'P167-FULL-SCORE-PROVENANCE-1'
FIELD = 'p167_proof'


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,
                                     separators=(',',':'),allow_nan=False).encode('utf8')).hexdigest()


def clean(decision):
    return {k:v for k,v in decision.items() if k != FIELD} if decision is not None else None


class Proofs:
    def __init__(self, scorer_id, base_id, a1_id):
        self.identity = (VERSION,scorer_id,base_id,a1_id)
        self.entries = {}

    def _seal(self, raw, old, new, changed, evidence):
        if FIELD in (old or {}) or FIELD in (new or {}):
            raise ValueError('P167_ALREADY_STAMPED')
        if not changed and old != new:
            raise ValueError('P167_UNCHANGED_SCORES_CHANGED_DECISION')
        current = fingerprint((raw,new))
        token = fingerprint((self.identity,raw,old,new,changed,evidence))
        entry = (current,changed)
        if token in self.entries and self.entries[token] != entry:
            raise ValueError('P167_PROOF_COLLISION')
        self.entries[token] = entry
        return dict(new, **{FIELD:token})

    def vectors(self, raw, keys, before, after, old, new):
        keys = tuple(keys)
        if len(keys) != len(set(keys)) or not keys:
            raise ValueError('P167_INVALID_CANDIDATE_KEYS')
        vectors = []
        for values in (before,after):
            value = tuple(tuple(values[k]) for k in ('total','local','context'))
            if any(len(v)!=len(keys) or any(not math.isfinite(x) for x in v) for v in value):
                raise ValueError('P167_INVALID_SCORE_VECTOR')
            vectors.append(value)
        expected, _ = apply(keys,*vectors[0])
        if expected != vectors[1]:
            raise ValueError('P167_A3_RULE_CHANGED')
        for d,v in zip((old,new),vectors):
            if d is None or d['candidate_paths']!=len(keys) or d['path']['key'] not in keys:
                raise ValueError('P167_DECISION_CANDIDATES_CHANGED')
            winner = min(range(len(keys)),key=lambda i:(-v[0][i],keys[i]))
            if d['path']['key']!=keys[winner] or d['score']!=v[0][winner]:
                raise ValueError('P167_DECISION_SCORE_CHANGED')
        changed = vectors[0] != vectors[1]
        return self._seal(raw,old,new,changed,('full_vectors',keys,vectors))

    def inactive_cache(self, raw, old, new, old_safety, new_safety):
        # Only the hash-pinned P166 rule's necessary-condition prefilter can
        # certify cached identity. A caller's score_changed flag is ignored.
        if old != new or old_safety != new_safety or possibly_active(old):
            raise ValueError('P167_CACHED_IDENTITY_NOT_PROVEN')
        if new is None:
            return None
        return self._seal(raw,old,new,False,('frozen_rule_inactive',old_safety))

    def resolve(self, raw, decision):
        token = decision.get(FIELD) if decision else None
        if token not in self.entries:
            raise ValueError('P167_MISSING_RUNTIME_PROOF')
        original = clean(decision)
        current,changed = self.entries[token]
        if current != fingerprint((raw,original)):
            raise ValueError('P167_DECISION_CHANGED_AFTER_PROOF')
        return changed,original


class Router:
    def __init__(self, proofs, baseline, changed):
        self.proofs,self.baseline,self.changed = proofs,baseline,changed

    def decide(self, raw, decision, search_complete, can_encode):
        changed,original = self.proofs.resolve(raw,decision)
        delegate = self.changed if changed else self.baseline
        result = delegate.decide(raw,original,search_complete,can_encode)
        return dict(result,p167_branch='P166_CHANGED' if changed else 'P21_UNCHANGED')
