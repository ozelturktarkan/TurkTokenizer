"""Sparse path selector with soft observable candidate context, P13."""
import json
import math
from pathlib import Path
import bootstrap
from morphology_p13 import VERSION as PATH_VERSION
from context_features_p13 import features, sentence_context, DIMENSIONS

VERSION='P13-CANDIDATE-CONTEXT-RANKER-1'


class Ranker:
    def __init__(self, model_dir=None, candidate_lookup=None):
        import sys
        sys.path[:0] = [str(bootstrap.ROOT / '.deps-s06'), str(bootstrap.ROOT / '.deps-s05six')]
        import numpy as np
        self.np = np
        self.directory = Path(model_dir or bootstrap.ROOT / 'results_architecture_p13/model')
        from training_controls.architecture_p13.corpus import digest
        self.meta = json.loads((self.directory / 'manifest.json').read_text(encoding='utf-8'))
        if self.meta['feature_version'] != VERSION or self.meta['path_version'] != PATH_VERSION:
            raise ValueError('P13_RANKER_SCHEMA')
        if digest(self.directory / 'weights.npy') != self.meta['weights_sha256']:
            raise ValueError('P13_RANKER_WEIGHTS_CHANGED')
        for name, sha in self.meta['source_sha256'].items():
            if digest(bootstrap.ROOT / name) != sha: raise ValueError('P13_RANKER_SOURCE_CHANGED:' + name)
        self.weights = np.load(self.directory / 'weights.npy', allow_pickle=False)
        if self.weights.shape != (DIMENSIONS,) or not np.isfinite(self.weights).all():
            raise ValueError('P13_INVALID_WEIGHTS')
        self.candidate_lookup=candidate_lookup
        self._context_words=None;self._context=None

    def set_candidate_lookup(self,lookup):
        self.candidate_lookup=lookup;self._context_words=None;self._context=None

    def score(self, words, i, paths):
        if self.candidate_lookup is None:raise ValueError('P13_CANDIDATE_LOOKUP_REQUIRED')
        if tuple(words)!=self._context_words:
            self._context=sentence_context(words,self.candidate_lookup);self._context_words=tuple(words)
        return [float(self.weights[features(words, i, p,self._context)].sum()) for p in paths]

    def choose(self, words, i, paths, codec=None):
        # Duplicate realizations never get extra probability mass.
        from candidates_p13 import encodable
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
        return annotate(words[i],decision,paths,codec)
