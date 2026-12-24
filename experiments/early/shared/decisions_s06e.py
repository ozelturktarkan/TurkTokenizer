"""Separate lexical and morphological model decisions without probability claims."""
import math
from analysis_schema_s06e import lemma_pos_key, path_key


def layer(analyses, scores, preferred, key, threshold, allow):
    grouped = {}
    for a in analyses:
        k = key(a)
        row = grouped.setdefault(k, {'analysis_ids': [], 'score': -math.inf})
        row['analysis_ids'].append(a['analysis_id'])
        row['score'] = max(row['score'], scores[a['analysis_id']])
    chosen = key(preferred)
    peak = grouped[chosen]['score']
    alt = max((v['score'] for k, v in grouped.items() if k != chosen), default=-math.inf)
    margin = peak - alt if math.isfinite(alt) else None
    close = [k for k, v in grouped.items() if peak - v['score'] < threshold]
    eligible = allow and (margin is None or margin >= threshold)
    common = dict(analyses[0]['features'])
    retained_ids = {aid for k in close for aid in grouped[k]['analysis_ids']}
    candidates = [a for a in analyses if a['analysis_id'] in retained_ids]
    if candidates:
        common = {k: v for k, v in candidates[0]['features'].items()
                  if all(a['features'].get(k) == v for a in candidates)}
    return {'status': 'MODEL_PREFERRED' if eligible else 'UNRESOLVED',
            'preferred_key': chosen, 'selected_key': chosen if eligible else None,
            'margin': margin, 'margin_scope': 'RETAINED_CONFIGURATION_MAX_MARGINAL',
            'single_inventory_group': len(grouped) == 1,
            'model_separated': eligible, 'calibrated_probability': None,
            'linguistic_certainty': 'NOT_ESTABLISHED', 'shared_nearby_features': common,
            'alternatives': [{'key': k, 'gap': peak - v['score'], **v}
                             for k, v in sorted(grouped.items(), key=lambda kv: (-kv[1]['score'], str(kv[0])))]}


def annotate(out, selector):
    for i, token in enumerate(out['tokens']):
        d = token['context_decision']
        analyses = token['analysis']['analyses']
        scores = selector.s06e_marginals[i]
        if not analyses:
            token['decision_layers'] = {'status': 'NO_ANALYSIS', 'lemma_pos': None, 'morphology': None,
                                        'calibrated_probability': None}
            continue
        preferred = d['preferred_analysis']
        complete = token['analysis']['search_complete']
        allow = complete and d['status'] != 'INCOMPLETE_CANDIDATE_SEARCH' and not d.get('fragment_ambiguity', False)
        token['decision_layers'] = {
            'version': 'S06E-decisions-1',
            'lemma_pos': layer(analyses, scores, preferred, lemma_pos_key, selector.min_margin, allow),
            'morphology': layer(analyses, scores, preferred, path_key, selector.min_margin, allow),
            'candidate_max_marginals': scores,
            'candidate_search_complete': complete,
            'sequence_search_exact_within_retained_configurations': True,
            'configuration_search_exact': False,
            'legacy_selected_analysis_scope': 'LEMMA_POS_REPRESENTATIVE_ONLY',
            'legacy_full_path_unique_is_accuracy_certificate': False}
    return out
