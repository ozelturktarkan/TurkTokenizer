"""Separate A3 local-conflict pilot. Stable P21 and canonical candidates stay frozen."""
import json
from pathlib import Path
from a23.runtime import P21Scorer, Scores, BoundGate, Tokenizer
from stable_p21 import ROOT, digest
from experiments.p166_pair_local.rules import VERSION, apply

BASE = ROOT / 'experiments/p166_pair_local'


class Scorer:
    def __init__(self, base=None):
        self.base = base or P21Scorer()
        self.a1_contract_id = self.base.a1_contract_id
        self.model_id = 'P166:' + digest(ROOT / 'a23/model_p166.py') + ':' + digest(BASE / 'rules.py') + ':' + self.base.model_id

    def transform(self, keys, original):
        vectors, changed = apply(keys, original.total, original.local, original.context)
        return Scores(*vectors) if changed else original

    def score(self, words, index, keys):
        return self.transform(keys, self.base.score(words, index, keys))


def load_gate(scorer, directory):
    path = Path(directory) / 'admission-model.json'
    model = json.loads(path.read_text(encoding='utf8'))
    if model['version'] != 'P166-PAIRED-A2-1' or model['rule_version'] != VERSION:
        raise ValueError('P166_GATE_SCHEMA')
    if model['scorer_id'] != scorer.model_id or model['a1_contract_id'] != scorer.a1_contract_id:
        raise ValueError('P166_A2_A3_MISMATCH')
    for name, expected in model['dependencies_sha256'].items():
        if digest(ROOT / name) != expected:
            raise ValueError('P166_DEPENDENCY_CHANGED:' + name)
    from confidence_p21 import Gate
    delegate = Gate.__new__(Gate)
    delegate.model = model
    delegate.frequencies = json.loads((ROOT / 'results_architecture_p21/full-frequencies.json').read_text(encoding='utf8'))
    return BoundGate(delegate, scorer_id=scorer.model_id, a1_contract_id=scorer.a1_contract_id,
                     model_id='P166:' + digest(path))


def tokenizer(directory):
    scorer = Scorer()
    return Tokenizer(scorer, load_gate(scorer, directory))
