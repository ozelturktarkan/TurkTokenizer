"""Read-only R2 path contrasts, including its additional score contribution."""
import collections, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
import audit_s05_ua_scores as audit
from common import GlobalSelector, save_json, lower
from runtime_s06e_within import make_runtime
from validate_s05_ablation import AGREEMENT


def components(selector, out, block):
    base = GlobalSelector._unaries(selector, out['tokens'], block)
    events = {e['token']: e for e in out['ab04_view_evidence']['tokens']}
    result = {}
    for i in block:
        raw, _ = selector.view_evidence.token(out['tokens'][i])
        ev = events.get(i)
        effective = ev['effective_weight'] if ev else 0.
        local = selector.ranker.token(out['tokens'], i)
        peak = max((v['J'] for v in raw.values()), default=0.)
        result[i] = {}
        for a in out['tokens'][i]['analysis']['analyses']:
            aid = a['analysis_id']; v = raw[aid]
            terms = {'native_rule': base[i][aid]+a['cost'], 'morph_cost': -a['cost'],
                     'local_ranker': local[aid], 'AB04_word': effective*.5*v['W'],
                     'AB04_path': effective*.5*v['P'], 'AB04_center': -effective*peak,
                     'R2_adjustment': ev.get('within_path_weighted_adjustments', {}).get(aid, 0.) if ev else 0.}
            audit.close(sum(terms.values()), base[i][aid]+local[aid]+(effective*ev['scores'][aid] if ev else 0.))
            result[i][aid] = terms
    return result


def main():
    rt = make_runtime(); audit.capture_configurations(rt); s = rt.context_selector
    audit.TERMS += ('R2_adjustment',)
    rows = []
    cases = AGREEMENT + [('Eski bir haritaya bakarken bugünkü yolları hemen bulamayabiliriz.', 'bugünkü', 'adjective', None, None)]
    for text, word, role, person, number in cases:
        out = rt.analyze_sentence(text)
        i = next(i for i,t in enumerate(out['tokens']) if lower(t['raw']) == word)
        aa = out['tokens'][i]['analysis']['analyses']; lookup = {a['analysis_id']:a for a in aa}
        def compatible(a):
            f = a['features']
            if role == 'adjective': return a['output_pos'] == 'ADJ' and a['lemma'] == 'bugün'
            if role == 'subject': return f.get('Person') == person and f.get('Number') == number and any(m.startswith('COP_') for m in a['morpheme_ids'])
            return f.get('Person[psor]') == person and f.get('Number[psor]') == number and not any(m.startswith('COP_') for m in a['morpheme_ids'])
        sol = next(sol for sol in out['global_solutions'] if i in sol['indices']); block = sol['indices']
        cap = s.audit_captured[tuple(block)]; values = components(s, out, block)
        actual = audit.best(s, out, block, cap, values)
        good = audit.best(s, out, block, cap, values, i, {a['analysis_id'] for a in aa if compatible(a)})
        at = audit.breakdown(s, out, block, actual[1], actual[2], values)
        gt = audit.breakdown(s, out, block, good[1], good[2], values)
        audit.close(sum(at.values()), actual[0]); audit.close(sum(gt.values()), good[0])
        row = {'text':text, 'correct':compatible(lookup[actual[1][block.index(i)]]),
               'actual':audit.candidate(lookup[actual[1][block.index(i)]]),
               'expected':audit.candidate(lookup[good[1][block.index(i)]]),
               'gap':good[0]-actual[0], 'delta':{k:gt[k]-at[k] for k in at},
               'actual_plans':actual[2]['plans'], 'expected_plans':good[2]['plans'],
               'event':next((e for e in out['ab04_view_evidence']['tokens'] if e['token'] == i), None),
               'candidates':[{'candidate':audit.candidate(a), 'unary':cap['unaries'][i][a['analysis_id']],
                   'reference_marginal':s.reference_ua.s06e_marginals[i][a['analysis_id']]} for a in aa]}
        rows.append(row)
        if not row['correct']: print(json.dumps({k:v for k,v in row.items() if k not in {'event','candidates'}}, ensure_ascii=False), flush=True)
    save_json(ROOT/'results_s06e_r3/diagnosis/r2-contrasts.json', rows)


if __name__ == '__main__': main()
