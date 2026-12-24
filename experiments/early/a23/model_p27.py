"""Versioned sentence-aware scorer on the unchanged P21 runtime lattice."""
import json
from a23.runtime import Scores, P21Scorer, BoundGate, Tokenizer as BaseTokenizer
from a23.chain_p27 import VERSION, state, Compatibility, marginal_messages
from stable_p21 import ROOT, digest, verify_lock
from context_p21 import MORPH_KINDS, prepare_text
from boundary_p21 import boundaries
from candidates_p21 import encodable
from name_safety_p11s import annotate

DIRECTORY = ROOT / 'results_architecture_p27'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def verify_dependencies(mapping):
    for name, sha in mapping.items():
        if digest(ROOT / name) != sha:
            raise ValueError('P27_DEPENDENCY_CHANGED:' + name)


def canonical_paths(paths, codec):
    unique = {}
    for p in paths:
        preference = (encodable(p, codec), json.dumps(p['parts'], ensure_ascii=False, sort_keys=True))
        if p['key'] not in unique or preference > unique[p['key']][0]:
            unique[p['key']] = (preference, p)
    return {key: value[1] for key, value in sorted(unique.items())}


def path_safe(raw, path, native, codec, boundary_allowed):
    return bool(boundary_allowed and native['search_complete'] and encodable(path, codec)
                and not annotate(raw, {'path': path}, native['paths'], codec)['known_name_ambiguity']['veto'])


class Scorer:
    def __init__(self, arm):
        if arm not in ('pos', 'roles'):
            raise ValueError('P27_UNKNOWN_ARM')
        lock = verify_lock(); self.arm = arm
        self.meta = read(DIRECTORY / arm / 'model.json')
        if self.meta['version'] != VERSION or self.meta['arm'] != arm:
            raise ValueError('P27_MODEL_SCHEMA')
        verify_dependencies(self.meta['dependencies_sha256'])
        self.a1_contract_id = lock['a1_contract_id']
        if self.meta['a1_contract_id'] != self.a1_contract_id:
            raise ValueError('P27_A1_MISMATCH')
        self.base = P21Scorer(lock)
        if self.base.model_id != self.meta['base_scorer_id']:
            raise ValueError('P27_UNARY_MISMATCH')
        self.compatibility = Compatibility(self.meta)
        self.model_id = 'P27:' + arm + ':' + digest(DIRECTORY / arm / 'model.json') + ':' + digest(ROOT / 'a23/model_p27.py') + ':' + digest(ROOT / 'a23/chain_p27.py')
        self.groups = {}; self.cache = {}; self.provider = None; self.codec = None

    def prepare_context(self, plan, provider, codec):
        # Retain the actual group objects: equal words need not have equal raw boundaries.
        self.provider = provider; self.codec = codec; self.groups = {}; self.cache = {}
        boundary = boundaries(plan)
        for group in plan.groups:
            self.groups[id(group)] = (group, {})
        for j, unit in enumerate(plan.units):
            if unit.group is not None:
                self.groups[id(plan.words(unit))][1][unit.index] = (
                    unit.kind in MORPH_KINDS, boundary.get(j, {}).get('allowed', False))

    def _group(self, words):
        entry = self.groups.get(id(words))
        if entry is None or entry[0] is not words:
            raise ValueError('P27_RAW_CONTEXT_NOT_PREPARED')
        original = []; keys_by_index = []; unaries = []; states = []
        for i, raw in enumerate(words):
            morph, allowed = entry[1][i]
            if not morph:
                keys = (); base = None; tags = (None,)
            else:
                native = self.provider.candidates(raw)
                paths = canonical_paths(native['paths'], self.codec); keys = tuple(paths)
                base = self.base.score(words, i, keys) if keys else None
                tags = tuple(state(k, self.arm) if path_safe(raw, paths[k], native, self.codec, allowed) else None for k in keys) or (None,)
            keys_by_index.append(keys); original.append(base)
            unaries.append(base.total if base else (0.0,)); states.append(tags)
        messages = marginal_messages(unaries, states, self.compatibility)
        for i, (keys, base, delta) in enumerate(zip(keys_by_index, original, messages)):
            if base is not None:
                result = Scores(tuple(x + d for x, d in zip(base.total, delta)), base.local,
                                tuple(x + d for x, d in zip(base.context, delta)))
                self.cache[(id(words), i)] = (keys, result)
            else:
                self.cache[(id(words), i)] = (keys, Scores((), (), ()))

    def score(self, words, index, keys):
        if (id(words), index) not in self.cache:
            self._group(words)
        expected, result = self.cache[id(words), index]
        if keys != expected:
            raise ValueError('P27_CANDIDATE_SET_OR_ORDER_CHANGED')
        return result


def load_gate(scorer):
    from confidence_p21 import Gate
    path = DIRECTORY / scorer.arm / 'admission-model.json'; model = read(path)
    if model['version'] != 'P27-REFITTED-A2-1':
        raise ValueError('P27_GATE_SCHEMA')
    verify_dependencies(model['dependencies_sha256'])
    if model['scorer_id'] != scorer.model_id or model['a1_contract_id'] != scorer.a1_contract_id:
        raise ValueError('P27_SCORER_GATE_MISMATCH')
    delegate = Gate.__new__(Gate); delegate.model = model
    delegate.frequencies = read(ROOT / 'results_architecture_p21/full-frequencies.json')
    return BoundGate(delegate, scorer_id=scorer.model_id, a1_contract_id=scorer.a1_contract_id,
                     model_id='P27:' + scorer.arm + ':' + digest(path))


class Tokenizer(BaseTokenizer):
    def analyze_sentence(self, text):
        from pipeline_p21 import propose, emit
        plan = prepare_text(text)
        self.scorer.prepare_context(plan, self.analyzer, self.codec)
        proposals = propose(plan, self.ranker, self.analyzer, self.codec)
        ids, spans = emit(plan, proposals, self.gate, self.codec)
        return {'raw': text, 'input_ids': ids, 'spans': spans, 'tokenizer_version': 'P27-CHAIN-EXPERIMENT-1',
                'production_selected': False, 'release_channel': 'experiment', 'lossless': True,
                'layers': {'a1': self.a1_contract_id, 'a3': self.scorer.model_id, 'a2': self.gate.model_id}}


def tokenizer(arm):
    scorer = Scorer(arm)
    return Tokenizer(scorer, load_gate(scorer))
