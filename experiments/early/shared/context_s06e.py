"""Independent word/path conflict discounts with a matched UA reference."""
import copy
import math
from runtime_s05_ua_alignment import AlignmentSelector
from common import GlobalSelector
from repair import conflict_gate
from analysis_schema_s06e import lemma_pos_key, path_key
from decoder_s06e import decode_sentence
from decisions_s06e import annotate

ARMS = ('control', 'word', 'path', 'both')


def component_gate(analyses, values, reference_decision, marginals, group_key, tau=1.):
    if not math.isfinite(tau) or tau <= 0:
        raise ValueError('INVALID_COMPONENT_TAU')
    if not values or max(values.values()) == min(values.values()):
        return 1., {'reason': 'uniform', 'gap': 0.}
    preferred = reference_decision.get('preferred_analysis')
    if preferred is None:
        return 1., {'reason': 'no_reference_analysis', 'gap': 0.}
    maximum = max(values.values())
    leaders = {group_key(a) for a in analyses if values[a['analysis_id']] >= maximum - 1e-12}
    reference = group_key(preferred)
    if reference in leaders:
        return 1., {'reason': 'agreement', 'gap': 0.}
    group_scores = {}
    for a in analyses:
        k = group_key(a)
        group_scores[k] = max(group_scores.get(k, -math.inf), marginals[a['analysis_id']])
    gap = max(0., group_scores[reference] - max(group_scores[k] for k in leaders))
    return tau / (tau + gap), {'reason': 'model_conflict', 'gap': gap}


class S06ESelector(AlignmentSelector):
    def __init__(self, rows, arm='control', zero_reference=False):
        super().__init__(rows, 'ngram')
        if arm not in ARMS:
            raise ValueError(arm)
        self.s06e_arm = arm
        self.zero_reference = zero_reference
        self.reference_ua = None
        self.s06e_marginals = {}
        if zero_reference:
            self.weight = 0.
            self.tau = None
            self.reference_selector = None
        elif arm != 'control':
            self.reference_ua = S06ESelector(rows, 'control', zero_reference=True)

    def _unaries(self, tokens, block):
        if self.s06e_arm == 'control':
            return super()._unaries(tokens, block)
        scores = GlobalSelector._unaries(self, tokens, block)
        for i in block:
            local = self.ranker.token(tokens, i)
            for aid, value in local.items():
                scores[i][aid] += value
            extra, support = self.view_evidence.token(tokens[i])
            if not extra:
                continue
            aa = tokens[i]['analysis']['analyses']
            joint = {aid: v['J'] for aid, v in extra.items()}
            # Uniform combined J can still conceal opposing W and P channels;
            # retain both contributions when their separate discounts differ.
            legacy, legacy_detail = conflict_gate(self.reference['tokens'][i]['context_decision'], aa, joint, self.tau)
            ref = self.ua_reference_output['tokens'][i]['context_decision']
            marginals = self.reference_ua.s06e_marginals[i]
            channels = {}
            for channel, active, key in [('W', self.s06e_arm in ('word', 'both'), lemma_pos_key),
                                          ('P', self.s06e_arm in ('path', 'both'), path_key)]:
                values = {aid: v[channel] for aid, v in extra.items()}
                gamma, detail = component_gate(aa, values, ref, marginals, key, self.tau) if active else (1., {'reason': 'control', 'gap': 0.})
                channels[channel] = {'gamma': gamma, **detail}
            weighted = {aid: .5 * (channels['W']['gamma'] * v['W'] + channels['P']['gamma'] * v['P'])
                        for aid, v in extra.items()}
            peak = max(weighted.values())
            centered = {aid: v - peak for aid, v in weighted.items()}
            effective = self.weight * legacy
            for aid, value in centered.items():
                scores[i][aid] += effective * value
            self.audit.append({'token': i, 'raw': tokens[i]['raw'], 'arm': 'S06E_W_P',
                               'scores': centered, 'support': support, 'gate': legacy,
                               'effective_weight': effective, 'legacy_gate': legacy_detail,
                               'channels': channels, 'raw_channels': extra,
                               'center': peak, 'reference_is_gold': False})
        return scores

    def manifest(self):
        return {**super().manifest(), 'selection_followup': 'S06E-UA-Hizalama-v0.1.0',
                's06e_arm': self.s06e_arm, 'objective_change': 'Independent soft W/P conflict discount' if self.s06e_arm != 'control' else 'NONE',
                'new_training': False, 'additional_model_fit': False,
                'decision_layers': 'LEMMA_POS_AND_FUNCTIONAL_MORPHOLOGY',
                'gate_reference': 'UA_WITH_ZERO_AB04' if self.reference_ua else None,
                'calibrated_confidence': False, 'candidate_coverage_changed': False,
                'final_objective_changed': self.s06e_arm != 'control'}

    def apply(self, sentence):
        self.audit = []
        self.proposal_audit = []
        self.reference = self.reference_selector.apply(copy.deepcopy(sentence)) if self.reference_selector else None
        self.ua_reference_output = self.reference_ua.apply(copy.deepcopy(sentence)) if self.reference_ua else None
        try:
            out = decode_sentence(self, sentence)
            out['ab04_view_evidence'] = {'arm': 'S06E-' + self.s06e_arm, 'weight': self.weight, 'tokens': self.audit}
            out['ab04_repair'] = {'version': 'S06E-1', 'pruning_completion_residual': True, 'tau': self.tau,
                                  'reference_pass': 'Q0' if self.reference_selector else None,
                                  'hard_reference_bindings': False, 'final_shared_redecode': True,
                                  'weight': self.weight, 'extra_fit': False}
            out['ab04_joint_proposals'] = {'version': '0.5.0', 'stage': self.stage, 'audit': self.proposal_audit,
                'final_objective_changed': self.s06e_arm != 'control', 'unaries_counted_once': True,
                'ngram_in_proposal_priority': False, 'copied_reference_bindings': False}
            return annotate(out, self)
        finally:
            self.reference = None
            self.ua_reference_output = None
