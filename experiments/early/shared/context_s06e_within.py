"""S06E R2: alter within-lemma path competition, conserve group unary maxima."""
import collections
import math
from context_s06e import S06ESelector, component_gate
from runtime_s05_ua_alignment import AlignmentSelector
from analysis_schema_s06e import lemma_pos_key, path_key


class WithinPathSelector(S06ESelector):
    def __init__(self, rows):
        super().__init__(rows, 'path')
        self.s06e_arm = 'within_path'

    def _unaries(self, tokens, block):
        # Exact parent UA + aligned ngram unaries, including its legacy gate.
        scores = AlignmentSelector._unaries(self, tokens, block)
        evidence = {e['token']: e for e in self.audit}
        for i in block:
            event = evidence.get(i)
            if event is None:
                continue
            effective = event['effective_weight']
            raw, _ = self.view_evidence.token(tokens[i])
            marginals = self.reference_ua.s06e_marginals[i]
            groups = collections.defaultdict(list)
            for a in tokens[i]['analysis']['analyses']:
                groups[lemma_pos_key(a)].append(a)
            updates = {}
            audits = []
            for group, analyses in groups.items():
                if len({path_key(a) for a in analyses}) < 2:
                    continue
                values = {a['analysis_id']: raw[a['analysis_id']]['P'] for a in analyses}
                ref = min(analyses, key=lambda a: (-marginals[a['analysis_id']], a['analysis_id']))
                gamma, details = component_gate(analyses, values, {'preferred_analysis': ref}, marginals, path_key, self.tau)
                if gamma == 1.:
                    continue
                pmax = max(values.values())
                before = {a['analysis_id']: scores[i][a['analysis_id']] for a in analyses}
                proposed = {aid: value + effective * .5 * (gamma - 1.) * (values[aid] - pmax)
                            for aid, value in before.items()}
                shift = max(before.values()) - max(proposed.values())
                after = {aid: value + shift for aid, value in proposed.items()}
                assert math.isclose(max(after.values()), max(before.values()), abs_tol=1e-10)
                for aid in after:
                    adjustment = after[aid] - before[aid]
                    scores[i][aid] = after[aid]
                    event['scores'][aid] += adjustment / effective
                    updates[aid] = adjustment
                audits.append({'lemma_pos': group, 'gamma': gamma, **details,
                    'reference_analysis_id': ref['analysis_id'], 'group_max_before': max(before.values()),
                    'group_max_after': max(after.values()), 'shared_group_shift': shift})
            event['within_path_groups'] = audits
            event['within_path_weighted_adjustments'] = updates
            event['lemma_group_unary_maxima_preserved'] = True
            event['score_centering'] = 'PARENT_J_CENTER_PLUS_WITHIN_GROUP_CONSERVATION'
        return scores

    def manifest(self):
        return {**super().manifest(), 'implementation_revision': 'S06E-within-path-R2',
                'objective_change': 'Within-lemma functional path conflict discount; conserve every lemma/POS unary maximum',
                'word_channel_changed': False, 'lemma_group_unary_maxima_preserved': True,
                'global_lemma_decisions_guaranteed_identical': False}
