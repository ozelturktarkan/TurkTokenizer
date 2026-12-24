"""Six A2-only roles coefficients on a frozen P21 gate logit."""
import json
import math
from types import MappingProxyType
from stable_p21 import ROOT, digest, verify_lock
from a23.runtime import BoundGate, Tokenizer as BaseTokenizer
from a23.evidence_p34 import VERSION, FEATURES, RoleEvidence, RecordingScorer
from confidence_p21 import Gate as BaseGate, model_logit

DIRECTORY = ROOT / 'results_architecture_p34'


def correction(values, model):
    if len(values) != len(FEATURES) or not all(math.isfinite(v) and 0 <= v <= 2.0 + 1e-9 for v in values):
        raise ValueError('P34_INVALID_ROLES_FEATURES')
    return sum(w * v / scale for w, v, scale in zip(model['weights'], values, model['scales'], strict=True))


def probability(logit, values, model):
    z = logit + correction(values, model)
    return 1.0 / (1.0 + math.exp(-max(-60.0, min(60.0, z))))


class Gate:
    def __init__(self, scorer, evidence):
        self.path = DIRECTORY / 'admission-model.json'
        self.model = json.loads(self.path.read_text(encoding='utf8'))
        lock = verify_lock()
        if self.model['version'] != VERSION or self.model['features'] != list(FEATURES):
            raise ValueError('P34_GATE_SCHEMA')
        for name, sha in self.model['dependencies_sha256'].items():
            if digest(ROOT / name) != sha:
                raise ValueError('P34_DEPENDENCY_CHANGED:' + name)
        if self.model['a1_contract_id'] != lock['a1_contract_id'] or self.model['scorer_id'] != scorer.model_id or self.model['evidence_id'] != evidence.model_id:
            raise ValueError('P34_COMPONENT_PAIR_MISMATCH')
        if len(self.model['weights']) != len(FEATURES) or len(self.model['scales']) != len(FEATURES) or not all(math.isfinite(v) for v in self.model['weights']) or not all(math.isfinite(v) and v > 0 for v in self.model['scales']):
            raise ValueError('P34_INVALID_COEFFICIENTS')
        self.base = BaseGate(); self.frequencies = self.base.frequencies

    def with_evidence(self, values):
        parent = self

        class Decision:
            def decide(self, raw, decision, search_complete, can_encode):
                old = parent.base.decide(raw, decision, search_complete, can_encode)
                if old['risk_score'] is None:
                    return old
                z = model_logit(raw, decision, parent.frequencies, parent.base.model)
                p = probability(z, values, parent.model); threshold = parent.model['threshold']
                accept = threshold is not None and p >= threshold
                return {'accepted': accept, 'reason': 'P34_ROLES_ACCEPT' if accept else 'P34_ROLES_REJECT',
                    'risk_score': p, 'calibrated_probability': None, 'threshold': threshold,
                    'base_risk_score': old['risk_score'], 'roles_evidence': dict(zip(FEATURES, values)),
                    'score_target': 'SEMI_AUTOMATIC_CANONICAL_FUNCTIONAL_PATH_AGREEMENT'}

        return Decision()


class PreparedGate(BoundGate):
    def __init__(self, delegate):
        super().__init__(delegate, scorer_id=delegate.model['scorer_id'], a1_contract_id=delegate.model['a1_contract_id'],
            model_id='P34:' + digest(delegate.path))
        self.context = MappingProxyType({})

    def prepare(self, plan, proposals, evidence):
        # Retain object identity through emission. Do not append evidence to A3 decisions.
        self.context = MappingProxyType({id(p['decision']): (p['decision'], plan.text[plan.units[j].start:plan.units[j].end], tuple(evidence[j]))
            for j, p in proposals.items() if p['decision'] is not None})

    def decide(self, raw, decision, search_complete, can_encode):
        if decision is None:
            values = (0.0,) * len(FEATURES)
        else:
            entry = self.context.get(id(decision))
            if entry is None or entry[0] is not decision or entry[1] != raw:
                raise ValueError('P34_A2_CONTEXT_NOT_PREPARED')
            values = entry[2]
        scoped = BoundGate(self.delegate.with_evidence(values), scorer_id=self.scorer_id,
            a1_contract_id=self.a1_contract_id, model_id=self.model_id)
        return scoped.decide(raw, decision, search_complete, can_encode)


class Tokenizer(BaseTokenizer):
    def __init__(self):
        scorer = RecordingScorer(); evidence = RoleEvidence(scorer)
        super().__init__(scorer, PreparedGate(Gate(scorer, evidence)))
        self.evidence = evidence; self.last_evidence = {}

    def analyze_sentence(self, text):
        from context_p21 import prepare_text
        from pipeline_p21 import propose, emit
        self.scorer.reset(); plan = prepare_text(text)
        proposals = propose(plan, self.ranker, self.analyzer, self.codec)
        evidence = self.evidence.prepare(plan, proposals, self.analyzer, self.codec, self.scorer.batches)
        self.last_evidence = evidence; self.gate.prepare(plan, proposals, evidence)
        ids, spans = emit(plan, proposals, self.gate, self.codec)
        return {'raw': text, 'input_ids': ids, 'spans': spans, 'tokenizer_version': 'P34-A2-ROLES-EXPERIMENT-1',
            'production_selected': False, 'release_channel': 'experiment', 'lossless': True,
            'layers': {'a1': self.a1_contract_id, 'a3': self.scorer.model_id, 'a2': self.gate.model_id, 'a2_evidence': self.evidence.model_id}}


def tokenizer():
    return Tokenizer()
