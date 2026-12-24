"""Constrained score audit of every recovered but still unselected MAIN reading."""
import collections
import copy
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, sha
from measurement_v2 import rows
from s06e_r5 import make_runtime
from diagnose_s06e_r3 import components
from validate_s06 import verify_objective
import audit_s05_ua_scores as audit
import evaluation_common as ev


def main():
    dest = ROOT / 'results_s06e_r5'
    if (dest / 'score-diagnosis.json').exists(): raise RuntimeError('Refusing to overwrite diagnosis')
    before = {r['id']: r for r in rows(ROOT / 'results_s06e_r3/matched/context-token-scores.jsonl')}
    after = rows(dest / 'lexical/context-token-scores.jsonl')
    selected = [r for r in after if (not before[r['id']]['metrics']['candidate_lemma_pos']
        and r['metrics']['candidate_lemma_pos'] and not r['metrics']['preferred_correct'])
        or (before[r['id']]['metrics']['preferred_correct'] and not r['metrics']['preferred_correct'])]
    docs = {d['id']: d for d in rows(ROOT / 'upstream/base/evaluation/context-corpus.jsonl')}
    rt = make_runtime(); audit.capture_configurations(rt)
    audit.TERMS += ('R2_adjustment',)
    result = []; cache = {}
    for row in selected:
        doc = docs[row['document_id']]
        if doc['id'] not in cache:
            out = rt.analyze_sentence(doc['text']); verify_objective(rt.context_selector, out)
            cache[doc['id']] = (out, copy.deepcopy(rt.context_selector.audit_captured))
        out, captured = cache[doc['id']]
        g = next(g for s in doc['sentences'] for g in s['tokens'] if g['id'] == row['id'])
        i = next(i for i, t in enumerate(out['tokens']) if (t['start'], t['end']) == (g['document_start'], g['document_end']))
        aa = out['tokens'][i]['analysis']['analyses']
        good_ids = {a['analysis_id'] for a in aa if ev.match(a, g)}
        assert good_ids
        sol = next(s for s in out['global_solutions'] if i in s['indices'])
        block = sol['indices']; cap = captured[tuple(block)]
        vals = components(rt.context_selector, out, block)
        actual = audit.best(rt.context_selector, out, block, cap, vals)
        good = audit.best(rt.context_selector, out, block, cap, vals, i, good_ids)
        audit.close(actual[0], sol['score'])
        at = audit.breakdown(rt.context_selector, out, block, actual[1], actual[2], vals)
        gt = audit.breakdown(rt.context_selector, out, block, good[1], good[2], vals)
        audit.close(sum(at.values()), actual[0]); audit.close(sum(gt.values()), good[0])
        delta = {k: gt[k] - at[k] for k in at}
        result.append({'id': row['id'], 'text': row['sentence'], 'surface': row['surface'], 'gold': row['gold'],
            'kind': 'REGRESSION' if before[row['id']]['metrics']['preferred_correct'] else 'RECOVERED_NOT_SELECTED',
            'preferred': row['preferred'], 'gap_correct_minus_preferred': good[0] - actual[0],
            'component_delta': delta, 'largest_negative_component': min(delta, key=delta.get),
            'actual_plans': actual[2]['plans'], 'constrained_plans': good[2]['plans'],
            'candidate_search_complete': out['tokens'][i]['analysis']['search_complete'],
            'configuration_search_exact': False})
        print(json.dumps({k: result[-1][k] for k in ['id', 'kind', 'gap_correct_minus_preferred', 'largest_negative_component']}, ensure_ascii=False), flush=True)
    payload = {'status': 'PASS', 'scope': 'ALL_RECOVERED_BUT_UNSELECTED_MAIN_AND_ALL_MAIN_REGRESSIONS',
        'cases': len(result), 'by_kind': dict(collections.Counter(r['kind'] for r in result)),
        'largest_negative_component_counts': dict(collections.Counter(r['largest_negative_component'] for r in result)),
        'rows': result, 'independent_score_sums_verified': True,
        'scope_limit': 'Constrained alternatives within retained planner configurations; not exhaustive global causal proof.',
        'new_training': False, 'gold_used_for_diagnosis_only': True,
        'script_sha256': sha(Path(__file__))}
    save_json(dest / 'score-diagnosis.json', payload)


if __name__ == '__main__': main()
