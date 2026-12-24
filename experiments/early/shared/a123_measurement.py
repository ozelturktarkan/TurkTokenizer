"""Explicit orthographic/source projections and separate A2 precision denominators."""
import collections
import math
from common import compatible
from ranker_s06 import training_compatible


def strict_match(a, unit):
    gold = unit['gold']
    return bool(a and gold and training_compatible(a, gold) and
                (unit['projection'] != 'EXPLICIT_SOURCE_NOMINAL_COPULA' or
                 any(m.startswith('COP_') for m in a['morpheme_ids'])))


def measure(ref, out):
    spans = {(t['start'], t['end']): t for t in out['tokens']}; result = []
    for unit in ref['units']:
        if unit['punctuation']: continue
        t = spans.get((unit['start'], unit['end'])); gold = unit['gold']
        d = t.get('context_decision', {}) if t else {}; p = d.get('preferred_analysis'); sel = d.get('selected_analysis')
        aa = t['analysis']['analyses'] if t else []; layers = t.get('decision_layers', {}) if t else {}
        lex = layers.get('lemma_pos'); feat = layers.get('declared_features'); morph = layers.get('morphology')
        eligible = bool(t and aa and t['analysis']['search_complete'] and not d.get('fragment_ambiguity', False)
                        and d.get('status') != 'INCOMPLETE_CANDIDATE_SEARCH' and morph and morph['model_separated'])
        goodlex = bool(gold and compatible(p, gold, False)); goodfeat = strict_match(p, unit)
        result.append({'id': ref['id'], 'document_id': ref['document_id'], 'surface': unit['form'],
            'start': unit['start'], 'end': unit['end'], 'projection': unit['projection'],
            'aligned': t is not None, 'gold_projectable': gold is not None,
            'candidate_lemma_pos': bool(gold and any(compatible(a, gold, False) for a in aa)),
            'candidate_declared_features': any(strict_match(a, unit) for a in aa),
            'preferred_lemma_pos': goodlex, 'preferred_declared_features': goodfeat,
            'legacy_selected': sel is not None, 'legacy_selected_lemma_correct': bool(gold and compatible(sel, gold, False)),
            'legacy_selected_feature_correct': strict_match(sel, unit),
            'A2_eligible': eligible, 'lemma_margin': lex['margin'] if lex else None,
            'feature_margin': feat['margin'] if feat else None,
            'lemma_single_group': lex['single_inventory_group'] if lex else False,
            'feature_single_group': feat['single_inventory_group'] if feat else False,
            'preferred': {k:p[k] for k in ('analysis_id','lemma','output_pos','morpheme_ids','features')} if p else None,
            'gold': gold})
    return result


def summarize(rows):
    keys = ('aligned', 'gold_projectable', 'candidate_lemma_pos', 'candidate_declared_features',
            'preferred_lemma_pos', 'preferred_declared_features', 'legacy_selected',
            'legacy_selected_lemma_correct', 'legacy_selected_feature_correct', 'A2_eligible')
    c = {k:sum(bool(r[k]) for r in rows) for k in keys}; c['words'] = len(rows)
    c['legacy_selected_lemma_wrong'] = c['legacy_selected'] - c['legacy_selected_lemma_correct']
    c['legacy_selected_feature_wrong'] = c['legacy_selected'] - c['legacy_selected_feature_correct']
    c['preferred_lemma_pos_pct_all_words'] = 100 * c['preferred_lemma_pos'] / c['words'] if rows else None
    c['preferred_declared_features_pct_all_words'] = 100 * c['preferred_declared_features'] / c['words'] if rows else None
    c['unresolved_projection_words'] = sum(r['projection'] == 'UNRESOLVED_MULTIWORD_TOKEN' for r in rows)
    c['unaligned_words'] = c['words'] - c['aligned']
    return c


def a2_accept(row, config):
    return bool(row['A2_eligible'] and
                (row['lemma_margin'] is None or row['lemma_margin'] >= config['lemma_threshold']) and
                (row['feature_margin'] is None or row['feature_margin'] >= config['feature_threshold']))


def a2_summary(rows, config):
    accepted = [r for r in rows if a2_accept(r, config)]
    n = len(accepted); c = sum(r['preferred_lemma_pos'] for r in accepted)
    f = sum(r['preferred_declared_features'] for r in accepted); aligned = sum(r['aligned'] for r in rows)
    def wilson(k):
        if not n: return None
        z=1.959963984540054; p=k/n; d=1+z*z/n
        return [100*(p+z*z/(2*n)+sign*z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d for sign in (-1,1)]
    return {'thresholds': config, 'words': len(rows), 'aligned': aligned, 'accepted': n,
            'lemma_correct': c, 'feature_correct': f, 'lemma_wrong': n-c, 'feature_wrong': n-f,
            'accepted_aligned_coverage_pct': 100*n/aligned if aligned else None,
            'accepted_all_word_coverage_pct': 100*n/len(rows) if rows else None,
            'lemma_precision_pct': 100*c/n if n else None, 'feature_precision_pct': 100*f/n if n else None,
            'lemma_precision_wilson95': wilson(c), 'feature_precision_wilson95': wilson(f),
            'full_morpheme_path_accuracy_measured': False}
