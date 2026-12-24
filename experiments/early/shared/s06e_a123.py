"""Versioned A1/A3 scoring experiment over the frozen R5 candidate inventory."""
import copy
import json
import math
from pathlib import Path
from bootstrap import ROOT
from common import sha
from s06e_r5 import Tokenizer as R5Tokenizer
from context_s06e_r3 import R3Selector
from context_s05 import FrozenVoiceViews
from s05_ua_features import UARanker, Segmenter
from view_evidence import Evidence
from r5.ngram import NgramModel
from r5.engine import fingerprint
from decisions_s06e import layer

VERSION = 'S06E-A123-v1'
CHANNELS = ('UA', 'AB04_W', 'AB04_P', 'ngram_pos', 'ngram_morph')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


class WeightedRanker(UARanker):
    def __init__(self, model, scale):
        self.model = model; self.weights = model['weights']; self.scale = scale
        self.segmenter = Segmenter('e'); self._tokens = None; self._cache = {}

    def token(self, tokens, i):
        return {aid: self.scale * v for aid, v in super().token(tokens, i).items()}


class WeightedNgram(NgramModel):
    def __init__(self, path, pos, morph):
        super().__init__(path); self.pos_scale = pos; self.morph_scale = morph

    def transition(self, a, b, c):
        return (self.pos_scale * .6 * self.logp('pos', a[0], b[0], c[0]) +
                self.morph_scale * .4 * self.logp('morph', a[1], b[1], c[1]))

    def manifest(self):
        return {**super().manifest(), 'pos_scale': self.pos_scale, 'morph_scale': self.morph_scale}


class WeightedEvidence(Evidence):
    def __init__(self, model, rows, word_scale, path_scale):
        super().__init__(model, rows); self.views = FrozenVoiceViews(rows)
        self.word_scale = word_scale; self.path_scale = path_scale

    def token(self, token):
        values, support = super().token(token)
        for v in values.values():
            v['W'] *= self.word_scale; v['P'] *= self.path_scale
            v['J'] = .5 * (v['W'] + v['P'])
        return values, support


def feature_key(a):
    """A fixed inference schema, never tailored to an evaluation token's gold."""
    f = a['features']; pos = a['output_pos']
    selected = {k: f[k] for k in ('VerbForm', 'Polarity', 'Voice', 'Person[psor]', 'Number[psor]') if k in f}
    if pos in {'NOUN', 'PROPN', 'PRON'}:
        selected.update(Case=f.get('Case', 'Nom'), Number=f.get('Number', 'Sing'))
    if pos in {'NOUN', 'PROPN', 'ADJ', 'ADV', 'VERB', 'AUX'}:
        selected['Person'] = f.get('Person', '3')
    if pos in {'VERB', 'AUX'} and f.get('VerbForm') == 'Fin':
        selected['Number'] = f.get('Number', 'Sing')
    selected['explicit_copula'] = any(m.startswith('COP_') for m in a['morpheme_ids'])
    from analysis_schema_s06e import lemma_pos_key
    return json.dumps([*lemma_pos_key(a), sorted(selected.items())], ensure_ascii=False)


def annotate_features(out, selector):
    for i, t in enumerate(out['tokens']):
        aa = t['analysis']['analyses']; d = t['context_decision']; layers = t['decision_layers']
        if not aa:
            layers['declared_features'] = None
            continue
        allow = (t['analysis']['search_complete'] and d['status'] != 'INCOMPLETE_CANDIDATE_SEARCH'
                 and not d.get('fragment_ambiguity', False))
        layers['declared_features'] = layer(aa, selector.s06e_marginals[i], d['preferred_analysis'],
                                           feature_key, selector.min_margin, allow)
    return out


def apply_a2(out, config):
    """Abstention only; never change the scored preferred candidate or its ID."""
    for t in out['tokens']:
        d = t.get('context_decision', {}); ls = t.get('decision_layers', {})
        lex = ls.get('lemma_pos'); feat = ls.get('declared_features'); morph = ls.get('morphology')
        accepted = False
        if lex and feat and morph:
            eligible = (t['analysis']['search_complete'] and not d.get('fragment_ambiguity', False)
                        and d.get('status') != 'INCOMPLETE_CANDIDATE_SEARCH')
            lm, fm = lex['margin'], feat['margin']
            accepted = (eligible and morph['model_separated']
                        and (lm is None or lm >= config['lemma_threshold'])
                        and (fm is None or fm >= config['feature_threshold']))
            ls['A2'] = {'accepted': accepted, 'config': config, 'full_path_gold_calibration': False,
                        'scope': 'LEMMA_POS_AND_FIXED_DECLARED_FEATURE_SCHEMA',
                        'retains_legacy_full_path_margin_gate': True}
            for item in (lex, feat, morph):
                item['legacy_model_separated'] = item['model_separated']
                item['model_separated'] = accepted
                item['status'] = 'MODEL_PREFERRED' if accepted else 'UNRESOLVED'
                item['selected_key'] = item['preferred_key'] if accepted else None
            d['legacy_selected_analysis'] = d.get('selected_analysis')
            d['selected_analysis'] = d.get('preferred_analysis') if accepted else None
            d['legacy_status'] = d['status']; d['status'] = 'A2_ACCEPTED' if accepted else 'A2_ABSTAINED'
            d['legacy_selected_pos'] = d.get('selected_pos')
            d['selected_pos'] = d['preferred_analysis']['output_pos'] if accepted else None
            t['selection_status'] = d['status']
    out['A2'] = {'config': config, 'preferred_ranking_changed': False, 'full_path_confidence_calibrated': False}
    return out


class Selector(R3Selector):
    def __init__(self, rows, arm, weights):
        super().__init__(rows, 'matched')
        folder = ROOT / 'models/a123' / arm
        model = read(folder / 'ranker.json'); views = read(folder / 'views.json')
        ngram = WeightedNgram(folder / 'ngram.json', weights[3], weights[4])
        self.a123_arm = arm; self.a123_weights = tuple(weights)
        self.a123_models = {n: sha(folder / n) for n in ('ranker.json', 'views.json', 'ngram.json')}
        def install(s):
            s.ngram = ngram
            s.view_evidence = WeightedEvidence(views, rows, weights[1], weights[2])
            # The legacy Q0 reference has no UA ranker and must remain so.
            if isinstance(getattr(s, 'ranker', None), UARanker):
                s.ranker = WeightedRanker(model, weights[0])
                s.context_fingerprint = fingerprint(model)
            for attr in ('reference_selector', 'reference_ua'):
                child = getattr(s, attr, None)
                if child is not None: install(child)
        install(self)
        assert not hasattr(self.reference_selector, 'ranker')
        assert isinstance(self.reference_ua.ranker, WeightedRanker)

    def manifest(self):
        out = super().manifest()
        out.update(selection_followup=VERSION, implementation_revision=VERSION, objective_change='A1 model refit and optional A3 component reweighting',
                   new_training=True, additional_model_fit=True, new_training_in_S05=False,
                   decoder_weights_changed=any(v != 1. for v in self.a123_weights),
                   word_channel_changed=True, final_objective_changed=True,
                   reference_prior_models_updated=True, legacy_AB04_reference_changed=True, same_final_objective_as=None,
                   context_model_version=self.ranker.model['version'], context_weight=self.a123_weights[0],
                   model_hashes=self.a123_models, scoring_component_weights=dict(zip(CHANNELS, self.a123_weights)),
                   candidate_coverage_changed=False, default_runtime_promoted=False,
                   full_path_confidence_calibrated=False)
        return out

    def apply(self, sentence):
        out = super().apply(sentence)
        out['ab04_repair']['extra_fit'] = True
        return annotate_features(out, self)


class Tokenizer(R5Tokenizer):
    def __init__(self, arm='large', weights=None, a2=None, multilevel=False):
        if arm not in ('small', 'large'): raise ValueError('A1_ARM')
        weights = tuple([1.] * 5 if weights is None else weights)
        if len(weights) != 5 or any(not math.isfinite(v) or not .05 <= v <= 3. for v in weights):
            raise ValueError('A3_COMPONENT_WEIGHTS')
        super().__init__(context_enabled=False, multilevel=multilevel)
        self.context_selector = Selector(self.analyzer.rows, arm, weights)
        self.a1_arm = arm; self.weights = weights; self.a2 = a2

    def _finish(self, out):
        out['tokenizer_version'] = VERSION
        out['experiment'] = {'id': VERSION, 'A1_arm': self.a1_arm, 'component_weights': dict(zip(CHANNELS, self.weights)),
                             'same_R5_candidates': True, 'new_training': True, 'default_promoted': False}
        out.setdefault('analysis_schema', {})['scoring_model_hashes'] = self.context_selector.a123_models
        out['analysis_schema']['historical_bundle_scope'] = 'INHERITED_GRAMMAR_AND_SCHEMA_ONLY'
        if self.a2 is not None: apply_a2(out, self.a2)
        return out

    def analyze_sentence(self, text):
        return self._finish(super().analyze_sentence(text))

    def analyze_word(self, word, n_best=None):
        out = super().analyze_word(word, n_best)
        out['tokenizer_version'] = VERSION
        out['analysis_schema']['scoring_model_hashes'] = self.context_selector.a123_models
        out['analysis_schema']['historical_bundle_scope'] = 'INHERITED_GRAMMAR_AND_SCHEMA_ONLY'
        return out

    def analyze_prepared(self, raw):
        """Internal replay of freshly generated R5 raw schema; gold is never supplied."""
        if raw.get('tokenizer_version') != 'S06E-R5-Lexical-v0.1.0': raise ValueError('EXPECTED_R5_RAW')
        return self._finish(self.context_selector.apply(copy.deepcopy(raw)))


def verified_selection():
    """Use the DEV/CALIB choice frozen before TEST, without selecting on TEST."""
    seal = read(ROOT / 'results_a123/pre-test-seal.json')
    if any(sha(ROOT / name) != expected for name, expected in seal['files'].items()):
        raise ValueError('A123_SEALED_SOURCE_OR_MODEL_CHANGED')
    return seal


def load_selected(with_a2=True):
    seal = verified_selection(); config = seal['selected_config']
    return Tokenizer(config['arm'], config['weights'], seal['A2_config'] if with_a2 else None)
