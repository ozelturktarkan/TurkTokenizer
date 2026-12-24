"""One conditional score per functional path, using observable sentence context.

No legacy model scores, selected neighbor analyses, gold order, UD heads or
post-selection lexical rewrites enter these features. The runtime can score
both source candidates and registry-backed candidates through the same path
contract. This baseline is a sparse context model, not a neural model.
"""
import json
import math
import zlib
from collections import Counter
from functools import lru_cache
from pathlib import Path

import bootstrap
from r5.lexicon import lower
from morphology_p20 import VERSION as PATH_VERSION

VERSION = 'P20-CONTROLLED-HASH-LAYOUT-1'
BASE_DIMENSIONS = 524288
DIMENSIONS = 2 * BASE_DIMENSIONS


@lru_cache(maxsize=150000)
def descriptors(key):
    root, root_pos, events, final = json.loads(key)
    mids = [x[0] for x in events]
    signature = final + '/' + '/'.join(m for m in mids if m.startswith(('CASE_', 'POSS_', 'AGR_', 'PART_', 'CONV_')))
    result = ['P=' + final, 'RP=' + root_pos, 'RP_P=' + root_pos + ':' + final,
              'R=' + root, 'R_P=' + root + ':' + final, 'SIG=' + signature,
              'PATH=' + ';'.join(m + ':' + p for m, p in events)]
    for i, event in enumerate(events):
        result.append('M=' + ':'.join(event))
        if i: result.append('MM=' + events[i-1][0] + ':' + event[0])
    return root, final, signature, tuple(result), tuple(mids)


@lru_cache(maxsize=400000)
def hash_feature(text):
    value = zlib.crc32(text.encode('utf-8'))
    return value


def feature_groups(words, i, path):
    """Feature indices only. Casing is a feature, never input normalization."""
    raw = words[i]; word = lower(raw)
    root, final, signature, ds, mids = descriptors(path['key'])
    fs = set(ds)
    fs.update(('W=' + word + '|' + d) for d in ds)
    fs.add('CAP=' + str(raw[:1].isupper()) + '|' + final)
    for size in (2, 3, 4):
        if len(word) >= size:
            fs.add('END' + str(size) + '=' + word[-size:] + '|' + signature)
    local = fs
    fs = set()
    targets = ['P=' + final, 'SIG=' + signature, 'R=' + root]
    targets += ['M=' + mid for mid in mids]
    for off in (-3, -2, -1, 1, 2, 3):
        j = i + off
        neighbor = lower(words[j]) if 0 <= j < len(words) else '<BOS>' if j < 0 else '<EOS>'
        for target in targets:
            fs.add('N' + str(off) + '=' + neighbor + '|' + target)
        if 0 <= j < len(words):
            fs.add('NC' + str(off) + '=' + str(words[j][:1].isupper()) + '|' + signature)
    # A wider observed context helps non-adjacent predicates without asserting
    # a syntactic link from proximity. Hard punctuation bounds this bag.
    for direction in (-1, 1):
        for dist in range(4, 13):
            j = i + dist * direction
            if not 0 <= j < len(words): break
            if any(words[k] in {'.', ';', '!', '?'} for k in range(min(i, j)+1, max(i, j))): break
            neighbor = lower(words[j])
            fs.add('BAG' + str(direction) + '=' + neighbor + '|P=' + final)
            for mid in mids:
                if mid.startswith(('CASE_', 'POSS_', 'AGR_')):
                    fs.add('BAG' + str(direction) + '=' + neighbor + '|M=' + mid)
    return sorted({hash_feature(f) for f in local}), sorted({hash_feature(f) for f in fs})


LAYOUT_DIMENSIONS = {'original': BASE_DIMENSIONS, 'merged': DIMENSIONS, 'split': DIMENSIONS}


def features(words, i, path, layout='split'):
    if layout not in LAYOUT_DIMENSIONS:
        raise ValueError('P20_UNKNOWN_FEATURE_LAYOUT:' + str(layout))
    local, context = feature_groups(words, i, path)
    if layout == 'split':
        return sorted({x % BASE_DIMENSIONS for x in local}) + sorted({BASE_DIMENSIONS + x % BASE_DIMENSIONS for x in context})
    dimensions = LAYOUT_DIMENSIONS[layout]
    return sorted({x % dimensions for x in local + context})


class Ranker:
    def __init__(self, model_dir=None):
        import sys
        sys.path[:0] = [str(bootstrap.ROOT / '.deps-s06'), str(bootstrap.ROOT / '.deps-s05six')]
        import numpy as np
        self.np = np
        self.directory = Path(model_dir or bootstrap.ROOT / 'results_architecture_p20/model')
        from training_controls.architecture_p20.corpus import digest
        self.meta = json.loads((self.directory / 'manifest.json').read_text(encoding='utf-8'))
        if self.meta['feature_version'] != VERSION or self.meta['path_version'] != PATH_VERSION:
            raise ValueError('P20_RANKER_SCHEMA')
        if digest(self.directory / 'weights.npy') != self.meta['weights_sha256']:
            raise ValueError('P20_RANKER_WEIGHTS_CHANGED')
        for name, sha in self.meta['source_sha256'].items():
            if digest(bootstrap.ROOT / name) != sha: raise ValueError('P20_RANKER_SOURCE_CHANGED:' + name)
        self.layout = self.meta['feature_layout']
        if self.layout not in LAYOUT_DIMENSIONS:
            raise ValueError('P20_UNKNOWN_FEATURE_LAYOUT')
        self.weights = np.load(self.directory / 'weights.npy', allow_pickle=False)
        if self.weights.shape != (LAYOUT_DIMENSIONS[self.layout],) or not np.isfinite(self.weights).all():
            raise ValueError('P20_INVALID_WEIGHTS')

    def score(self, words, i, paths):
        if self.layout != 'split':
            raise ValueError('P20_EVIDENCE_REQUIRES_SPLIT_LAYOUT')
        self._evidence_scores = {}
        result = []
        for p in paths:
            indices = features(words, i, p, self.layout)
            total = float(self.weights[indices].sum())
            local = float(self.weights[[j for j in indices if j < BASE_DIMENSIONS]].sum())
            context = float(self.weights[[j for j in indices if j >= BASE_DIMENSIONS]].sum())
            self._evidence_scores[p['key']] = (total, local, context)
            result.append(total)
        return result

    def choose(self, words, i, paths, codec=None):
        # Duplicate realizations never get extra probability mass.
        from candidates_p20 import encodable
        unique = {}
        for p in paths:
            old=unique.get(p['key'])
            def preference(x):
                return (bool(codec and encodable(x,codec)), json.dumps(x.get('parts',[]),sort_keys=True,ensure_ascii=False))
            if old is None or preference(p)>preference(old):unique[p['key']]=p
        ordered = [unique[k] for k in sorted(unique)]
        if not ordered: return None
        scores = self.score(words, i, ordered)
        order = sorted(range(len(scores)), key=lambda j: (-scores[j], ordered[j]['key']))
        peak = scores[order[0]]
        ex = [math.exp(s - peak) for s in scores]; total = sum(ex)
        decision = {'path': ordered[order[0]], 'score': peak,
                'margin': peak - scores[order[1]] if len(order) > 1 else None,
                'model_probability': ex[order[0]] / total,
                'calibrated_probability': None, 'candidate_paths': len(order)}
        from name_safety_p11s import annotate
        from context_evidence_p20 import evidence
        decision['context_evidence'] = evidence(decision['path']['key'], self._evidence_scores)
        return annotate(words[i],decision,paths,codec)
