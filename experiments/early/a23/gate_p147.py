"""Experimental contextual veto: unchanged P21 A3 and inherited risk score.

Only rejects an existing proposal. Never substitutes a canonical/physical path,
adds candidates, learns a threshold, or promotes a previously rejected path.
"""
import copy
import json

from stable_p21 import ROOT, digest
from a23.runtime import BoundGate, Tokenizer as BaseTokenizer
from candidates_p21 import encodable
from context_p21 import prepare_text

RESOLVER = ROOT / 'experiments/p145_ufakzeka/p143_resolver.py'


def raw_scope(text):
    """Deliberately narrow single-clause scope; punctuation is not discarded."""
    plan = prepare_text(text)
    words = []
    terminal = False
    for j, unit in enumerate(plan.units):
        raw = text[unit.start:unit.end]
        if unit.kind == 'LAYOUT' and all(c in ' \t' for c in raw):
            continue
        if unit.kind == 'WORD' and not terminal:
            words.append((j, unit))
        elif unit.kind == 'PUNCTUATION' and raw == '.' and words and not terminal:
            terminal = True
        else:
            return plan, []
    if not 2 <= len(words) <= 5:
        return plan, []
    final = words[-1][1]
    if text[final.start:final.end].casefold() not in ('verdim', 'verdin', 'bozuldu', 'kayboldu'):
        return plan, []
    return plan, words


def select_context(text, words):
    """Input has raw offsets and frozen candidates, no question/reference/answer."""
    _, scoped = raw_scope(text)
    unsupported = {'status': 'unsupported', 'readings': [], 'targets': {}}
    if not scoped or len(scoped) != len(words):
        return unsupported
    for (_, unit), word in zip(scoped, words):
        if (unit.start, unit.end, text[unit.start:unit.end]) != (word['start'], word['end'], word['raw']):
            return unsupported
    from experiments.p145_ufakzeka.p143_resolver import resolve
    result = resolve(words)
    proofs = result['paths']
    targets = {p['target_index'] for p in proofs}
    if len(targets) != 1 or any(p['predicate_index'] != len(words)-1 for p in proofs):
        return unsupported
    index = next(iter(targets))
    allowed = sorted({p['target_key'] for p in proofs})
    existing = {p['key'] for p in words[index]['paths']}
    if not set(allowed) <= existing:
        raise ValueError('P147_NONEXISTENT_CANDIDATE')
    return {'status': result['status'], 'readings': result['readings'],
            'targets': {str(words[index]['start']): {
                'raw': words[index]['raw'], 'end': words[index]['end'],
                'allowed_keys': allowed, 'ambiguous': result['status'] == 'ambiguous',
                'canonical_unique': len(allowed) == 1}}}


def inventory(text, provider, codec):
    _, scoped = raw_scope(text)
    words = []
    for _, unit in scoped:
        raw = text[unit.start:unit.end]
        native = provider.candidates(raw)
        paths = {}
        for path in native['paths']:
            if encodable(path, codec):
                paths[path['key']] = {'key': path['key'], 'root': path['root'],
                    'root_pos': path['root_pos'], 'pos': path['final_pos'],
                    'events': [e[0] for e in path['events']]}
        words.append({'raw': raw, 'start': unit.start, 'end': unit.end,
                      'complete': native['search_complete'], 'paths': list(paths.values())})
    return words


def veto_reason(key, evidence):
    if not evidence:
        return None
    if key not in evidence['allowed_keys']:
        return 'P147_CONTEXT_CONTRADICTION'
    if evidence['ambiguous']:
        return 'P147_CONTEXT_AMBIGUOUS'
    return None


class ContextGate:
    def __init__(self, base):
        self.base = base

    def decide(self, raw, decision, search_complete, can_encode):
        result = self.base.decide(raw, decision, search_complete, can_encode)
        if 'p147_context' not in decision:
            return {'accepted': False, 'reason': 'P147_MISSING_CONTEXT_CHECK',
                    'risk_score': None, 'calibrated_probability': None}
        reason = veto_reason(decision['path']['key'], decision['p147_context'])
        if result['accepted'] and reason:
            return {**result, 'accepted': False, 'reason': reason,
                    'base_reason': result['reason'], 'calibrated_probability': None}
        return result


class Tokenizer(BaseTokenizer):
    def __init__(self):
        super().__init__()
        self.base_gate = self.gate
        self.gate = BoundGate(ContextGate(self.base_gate), scorer_id=self.scorer.model_id,
            a1_contract_id=self.a1_contract_id,
            model_id='P147:' + digest(ROOT/'a23/gate_p147.py') + ':' + digest(RESOLVER)
                     + ':' + self.base_gate.model_id)

    def analyze_pair(self, text):
        from pipeline_p21 import propose, emit
        plan = prepare_text(text)
        proposals = propose(plan, self.ranker, self.analyzer, self.codec)
        old_ids, old_spans = emit(plan, proposals, self.base_gate, self.codec)
        selection = select_context(text, inventory(text, self.analyzer, self.codec))
        guarded = copy.deepcopy(proposals)
        for j, proposal in guarded.items():
            if proposal['decision']:
                proposal['decision']['p147_context'] = selection['targets'].get(str(plan.units[j].start))
        ids, spans = emit(plan, guarded, self.gate, self.codec)
        return ({'raw': text, 'input_ids': old_ids, 'spans': old_spans},
                {'raw': text, 'input_ids': ids, 'spans': spans,
                 'context_selection': selection, 'tokenizer_version': 'P147-CONTEXT-VETO-1',
                 'production_selected': False, 'release_channel': 'experiment', 'lossless': True,
                 'layers': {'a1': self.a1_contract_id, 'a3': self.scorer.model_id, 'a2': self.gate.model_id}})

    def analyze_sentence(self, text):
        return self.analyze_pair(text)[1]


def tokenizer():
    return Tokenizer()
