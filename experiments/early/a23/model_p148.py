"""Small A3 correction with a newly fitted, scorer-bound A2. P21 stays frozen."""
import json
from pathlib import Path

from a23.runtime import Scores, P21Scorer, BoundGate, Tokenizer
from stable_p21 import ROOT, digest
from r5.lexicon import lower

BASE = ROOT / 'experiments/p148_selector'
VERSION = 'P148-FINAL-BU-1'
SEPARATION = 0.5  # Fixed before calibration/evaluation; no parameter sweep.
DET = '["bu","DET",[],"DET"]'
PRON = '["bu","PRON",[],"PRON"]'


def in_scope(words, index):
    """Bare bu at the end of an observed context, after another lexical word.

    Quotes, colon, comma, a following noun and isolated dictionary examples
    are out of scope. No source label, document ID or reference enters here.
    """
    return (0 < index < len(words) and lower(words[index]) == 'bu'
            and any(c.isalpha() for c in words[index-1])
            and bool(words[index+1:])
            and all(w in ('.', '!', '?', '…') for w in words[index+1:]))


class Scorer:
    def __init__(self, base=None):
        self.base = base or P21Scorer()
        self.a1_contract_id = self.base.a1_contract_id
        self.model_id = VERSION + ':' + digest(ROOT/'a23/model_p148.py') + ':' + self.base.model_id

    def score(self, words, index, keys):
        original = self.base.score(words, index, keys)
        if not in_scope(words, index) or set(keys) != {DET, PRON}:
            return original
        d, p = keys.index(DET), keys.index(PRON)
        delta = min(0., original.total[p] - SEPARATION - original.total[d])
        total, context = list(original.total), list(original.context)
        total[d] += delta; context[d] += delta
        return Scores(tuple(total), original.local, tuple(context))


def directory(path=None):
    if path is not None:
        return Path(path)
    return Path((BASE/'LATEST_COMPLETE.txt').read_text(encoding='utf8').strip())


def load_gate(scorer, path=None):
    path = directory(path)/'admission-model.json'
    model = json.loads(path.read_text(encoding='utf8'))
    if model['version'] != 'P148-REFITTED-A2-1':
        raise ValueError('P148_GATE_SCHEMA')
    if model['scorer_id'] != scorer.model_id or model['a1_contract_id'] != scorer.a1_contract_id:
        raise ValueError('P148_SCORER_GATE_MISMATCH')
    for name, expected in model['dependencies_sha256'].items():
        if digest(ROOT/name) != expected:
            raise ValueError('P148_DEPENDENCY_CHANGED:'+name)
    from confidence_p21 import Gate
    delegate = Gate.__new__(Gate)
    delegate.model = model
    delegate.frequencies = json.loads((ROOT/'results_architecture_p21/full-frequencies.json').read_text(encoding='utf8'))
    return BoundGate(delegate, scorer_id=scorer.model_id, a1_contract_id=scorer.a1_contract_id,
                     model_id='P148:'+digest(path))


def tokenizer(path=None):
    scorer = Scorer()
    return Tokenizer(scorer, load_gate(scorer, path))
