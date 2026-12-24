"""R1-F1: retain inherited polarity and voice at nonfinite transitions.

The native graph remains the sole surface/path generator. This repair does
not add lexemes, suffixes, paths, annotation bridges, scores or thresholds.
It repairs feature propagation before native IDs and traces are constructed.
"""
import hashlib
from pathlib import Path
import bootstrap
from r5.engine import Analyzer, NEG_CONVERBS, fingerprint


class R1Analyzer(Analyzer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.r1_sha256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

    def _transition(self, n, e, r, mid):
        outputs = super()._transition(n, e, r, mid)
        eligible = r['class_tag'] == 'flE' or (
            r['class_tag'] == 'bfE' and mid == 'COP_WHILE')
        if not outputs or not eligible:
            return outputs
        inherited = dict(n.feats)
        repaired = []
        for p, phase, features, par, num, poss, cop, deriv in outputs:
            features = dict(features)
            if features.get('VerbForm') in {'Vnoun', 'Conv'}:
                for feature in ('Polarity', 'Voice'):
                    if feature in inherited:
                        features[feature] = inherited[feature]
                # -mAdAn / -mAksIzIn contribute negation at this transition.
                if mid in NEG_CONVERBS:
                    features['Polarity'] = 'Neg'
            repaired.append((p, phase, features, par, num, poss, cop, deriv))
        return repaired

    def manifest(self):
        native = super().manifest()
        return {**native, 'engine_version': 'AB00-R1-v0.1.0',
                'native_grammar_sha256': native['grammar_sha256'],
                'grammar_sha256': fingerprint([native['grammar_sha256'], self.r1_sha256]),
                'r1_implementation_sha256': self.r1_sha256,
                'repair': 'R1-F1_NONFINITE_POLARITY_VOICE_PROPAGATION',
                'full_morphological_path_confidence_repaired': False}

