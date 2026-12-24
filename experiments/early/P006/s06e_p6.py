"""P6 guarded hybrid codec: every published MORPH span needs a fresh gate decision.

The gate estimates a reference proxy, not full morpheme-path correctness. P5
analysis proposals remain available for diagnosis; accepted_analysis is emitted
only alongside morphology IDs. Missing evidence fails closed to lossless BPE.
"""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
from bootstrap import ROOT
from confidence_p6 import FEATURE_VERSION, TARGET, feature_map, probability
from s06e_p5 import Codec as P5Codec, VERSION as P5_VERSION
from s06e_r4bpe import protected_spans
from admission_p6_1 import assess as assess_admission, VERSION as ADMISSION_VERSION

VERSION = 'S06E-P6-GuardedEmission-v0.2.0'
LOCAL = ROOT / 'results_gate_p6'


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


class RiskGate:
    def __init__(self, directory=LOCAL, *, verification_candidate=False):
        self.model = None
        self.model_sha256 = None
        self.unavailable_reason = 'GATE_UNAVAILABLE'
        directory = Path(directory)
        try:
            name = 'candidate-selection.json' if verification_candidate else 'selection.json'
            selection = json.loads((directory / name).read_text(encoding='utf-8'))
            if verification_candidate:
                if not selection['candidate_eligible']:
                    raise ValueError('CANDIDATE_DID_NOT_PASS')
            elif selection['status'] != 'VERIFIED_GUARDED_CODEC' or not selection['runtime_verified']:
                raise ValueError('UNVERIFIED_GATE')
            path = directory / 'model.json'
            if digest(path) != selection['model_sha256']:
                raise ValueError('GATE_MODEL_HASH')
            model = json.loads(path.read_text(encoding='utf-8'))
            self.validate_model(model)
            for group in ('base_source_sha256', 'feature_source_sha256'):
                for name, expected in model[group].items():
                    if digest(ROOT / name) != expected:
                        raise ValueError('GATE_SOURCE_CHANGED:' + name)
            if not verification_candidate:
                for name, expected in selection['runtime_source_sha256'].items():
                    if digest(ROOT / name) != expected:
                        raise ValueError('GATE_RUNTIME_CHANGED:' + name)
            self.model = model
            self.model_sha256 = selection['model_sha256']
            self.unavailable_reason = None
        except FileNotFoundError:
            self.unavailable_reason = 'GATE_UNAVAILABLE'
        except (OSError, ValueError, TypeError, KeyError, OverflowError):
            self.unavailable_reason = 'GATE_INVALID_OR_INCOMPATIBLE'

    @staticmethod
    def validate_model(model):
        if (model['format'] != 'P6_EMISSION_GATE_1' or model['feature_version'] != FEATURE_VERSION
                or model['target'] != TARGET or model['base_version'] != P5_VERSION):
            raise ValueError('GATE_FORMAT')
        schema = model['schema']
        keys = schema['keys']
        if (not keys or len(set(keys)) != len(keys) or not all(isinstance(k, str) for k in keys)
                or len(schema['mean']) != len(keys) or len(schema['sd']) != len(keys)
                or len(model['weights']) != len(keys) + 1):
            raise ValueError('GATE_DIMENSIONS')
        calibration = model['calibration']
        numbers = [*schema['mean'], *schema['sd'], *model['weights'],
                   calibration['intercept'], calibration['slope'], model['threshold']]
        if any(type(v) not in (int, float) or not math.isfinite(v) for v in numbers):
            raise ValueError('GATE_NONFINITE_MODEL')
        if (any(v <= 0 for v in schema['sd']) or calibration['slope'] < 0
                or not 0 <= model['threshold'] <= 1):
            raise ValueError('GATE_PARAMETERS')

    def decide(self, output, index):
        decision = {'accepted': False, 'reason': self.unavailable_reason,
                    'proxy_probability': None, 'threshold': None,
                    'target': TARGET, 'model_sha256': self.model_sha256,
                    'full_path_correctness_established': False}
        if self.model is None:
            return decision
        model = self.model
        decision['threshold'] = model['threshold']
        experiment = output.get('experiment', {})
        if (output.get('tokenizer_version') != P5_VERSION
                or any(k not in experiment or experiment[k] != v
                       for k, v in model['expected_experiment'].items())):
            decision['reason'] = 'GATE_BASE_MISMATCH'
            return decision
        try:
            score = probability(model, feature_map(output, index))
            if not math.isfinite(score) or not 0 <= score <= 1:
                raise ValueError('INVALID_GATE_PROBABILITY')
        except (KeyError, TypeError, ValueError, OverflowError, StopIteration, IndexError):
            decision['reason'] = 'GATE_SIGNALS_UNAVAILABLE'
            return decision
        accepted = score >= model['threshold']
        decision.update(accepted=accepted, proxy_probability=score,
                        reason='GATE_ACCEPTED' if accepted else 'GATE_BELOW_THRESHOLD')
        return decision


class Codec(P5Codec):
    def __init__(self, policy='selective', *, gate_directory=LOCAL):
        self._check_policy(policy)
        super().__init__(policy='selective')
        self.gate = RiskGate(gate_directory)

    @staticmethod
    def _check_policy(policy):
        if policy not in (None, 'selective'):
            raise ValueError('P6_REQUIRES_GUARDED_SELECTIVE_POLICY')

    def manifest(self):
        out = super().manifest()
        out.update(id=VERSION, morphology_base=P5_VERSION,
                   morphology_confidence_calibrated=False,
                   semantic_accuracy_target_percent=None, fallback_target_percent_max=None,
                   emission_gate_available=self.gate.model is not None,
                   emission_gate_model_sha256=self.gate.model_sha256,
                   emission_gate_unavailable_reason=self.gate.unavailable_reason,
                   confidence_target=TARGET, full_morpheme_path_accuracy_measured=False,
                   admission_policy=ADMISSION_VERSION,
                   morphology_scope='UNANIMOUS_SUPPORTED_FINITE_VERB_PATHS_ONLY',
                   fallback_is_morphological_analysis=False,
                   historical_vocabulary_ids_unchanged=True)
        return out

    def _bpe(self, token, reason, decision=None):
        proposed = token.get('context_decision', {}).get('preferred_analysis')
        return {'route': 'BPE', 'reason': reason,
                'input_ids': self.encode_bytes(token['raw'].encode('utf-8')),
                'analysis_id': None, 'accepted_analysis': None,
                'proposed_analysis_id': proposed.get('analysis_id') if proposed else None,
                'calibrated_probability': None, 'emission_gate': decision}

    def route_token(self, token, forced=None, policy=None):
        """A standalone token has no sentence evidence and cannot authorize MORPH."""
        self._check_policy(policy)
        return self._bpe(token, forced or 'GATE_SENTENCE_CONTEXT_REQUIRED')

    def _route_in_sentence(self, output, index, forced=None):
        token = output['tokens'][index]
        # Keep all existing technical and selection prerequisites for this first stage.
        proposal = P5Codec.route_token(self, token, forced, 'selective')
        if proposal['route'] != 'MORPH':
            return self._bpe(token, proposal['reason'])
        decision = self.gate.decide(output, index)
        if not decision['accepted']:
            return self._bpe(token, decision['reason'], decision)
        admission = assess_admission(output, index)
        decision = {**decision, 'probability_gate_accepted': True, 'structural_admission': admission,
                    'accepted': admission['accepted'], 'reason': admission['reason']}
        if not admission['accepted']:
            return self._bpe(token, admission['reason'], decision)
        return {**proposal, 'reason': 'GATE_ACCEPTED', 'emission_gate': decision,
                'accepted_analysis': copy.deepcopy(token['context_decision']['preferred_analysis']),
                'proposed_analysis_id': proposal['analysis_id']}

    def encode_from_analysis(self, output, policy=None):
        self._check_policy(policy)
        if output.get('tokenizer_version') != P5_VERSION:
            raise ValueError('P6_REQUIRES_P5_PROPOSALS')
        text = output['raw']
        protected = protected_spans(text)
        ids, spans, cursor = [], [], 0

        def append(start, end, item, index=None):
            offset = len(ids)
            ids.extend(item['input_ids'])
            spans.append({'start': start, 'end': end, 'token_index': index,
                          'id_start': offset, 'id_end': len(ids), **item})

        for i, token in enumerate(output['tokens']):
            start, end = token['start'], token['end']
            if not cursor <= start <= end <= len(text) or text[start:end] != token['raw']:
                raise ValueError('INVALID_RAW_SPANS')
            if start > cursor:
                append(cursor, start, self._bpe({'raw': text[cursor:start]}, 'LAYOUT'))
            forced = next((why for lo, hi, why in protected if lo < end and hi > start), None)
            append(start, end, self._route_in_sentence(output, i, forced), i)
            cursor = end
        if cursor < len(text):
            append(cursor, len(text), self._bpe({'raw': text[cursor:]}, 'LAYOUT'))
        if self.decode(ids) != text:
            raise AssertionError('P6_LOSSLESS_ROUNDTRIP')
        return {'raw': text, 'input_ids': ids, 'spans': spans, 'tokenizer_version': VERSION,
                'policy': 'selective', 'lossless': True, 'morphology_decisions_changed': False,
                'emission_gate_model_sha256': self.gate.model_sha256,
                'admission_policy': ADMISSION_VERSION,
                'full_morpheme_path_accuracy_measured': False}

    def analyze_sentence(self, text, include_native=False):
        result = super().analyze_sentence(text, include_native)
        result['tokenizer_version'] = VERSION
        result['native_segments_are_proposals_only'] = True
        result['emission_gate_model_sha256'] = self.gate.model_sha256
        result['admission_policy'] = ADMISSION_VERSION
        # The inherited protected-region fast path emits BPE without native analysis.
        for span in result['spans']:
            span.setdefault('accepted_analysis', None)
            span.setdefault('emission_gate', None)
        return result


def load_selected():
    return Codec()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='P6 güven kapılı, kayıpsız Türkçe hibrit kodlayıcı')
    parser.add_argument('text', nargs='?')
    parser.add_argument('--file', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--include-native', action='store_true')
    args = parser.parse_args()
    if (args.text is None) == (args.file is None):
        parser.error('Metin veya --file verin.')
    text = args.text if args.text is not None else args.file.read_bytes().decode('utf-8')
    result = Codec().analyze_sentence(text, args.include_native)
    payload = json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + '\n'
    if args.output:
        args.output.write_text(payload, encoding='utf-8')
    else:
        print(payload, end='')
