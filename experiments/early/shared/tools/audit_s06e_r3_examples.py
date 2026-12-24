"""Constrained score explanations for known residual errors; never training."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
import audit_s05_ua_scores as audit
from diagnose_s06e_r3 import components
from common import save_json, lower, sha
from s06e_r3 import make_runtime
from s06e_hizalama import make_runtime as previous
from validate_s06 import verify_objective


def main():
    frozen = json.loads((ROOT/'results_s06e_r3/freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    audit.TERMS += ('R2_adjustment',)
    cases = [('Ben çocuğum.', 'çocuğum', 'subject'), ('Ben küçüğüm.', 'küçüğüm', 'subject'),
             ('Onların çocukları uyudu.', 'çocukları', 'possessor'),
             ('Eski bir haritaya bakarken bugünkü yolları hemen bulamayabiliriz.', 'bugünkü', 'adjective')]
    result = {}
    for name, rt in [('R2', previous('within_path')), ('R3', make_runtime())]:
        audit.capture_configurations(rt); s = rt.context_selector; contrasts = []
        for text, word, role in cases:
            out = rt.analyze_sentence(text); verify_objective(s,out)
            i = next(i for i,t in enumerate(out['tokens']) if lower(t['raw']) == word)
            aa = out['tokens'][i]['analysis']['analyses']; lookup = {a['analysis_id']:a for a in aa}
            def good(a):
                f = a['features']
                if role == 'adjective': return a['lemma'] == 'bugün' and a['output_pos'] == 'ADJ'
                if role == 'subject': return f.get('Person') == '1' and f.get('Number') == 'Sing' and any(m.startswith('COP_') for m in a['morpheme_ids'])
                return f.get('Person[psor]') == '3' and f.get('Number[psor]') == 'Plur' and not any(m.startswith('COP_') for m in a['morpheme_ids'])
            sol = next(sol for sol in out['global_solutions'] if i in sol['indices']); block = sol['indices']
            cap = s.audit_captured[tuple(block)]; vals = components(s,out,block)
            actual = audit.best(s,out,block,cap,vals)
            expected = audit.best(s,out,block,cap,vals,i,{a['analysis_id'] for a in aa if good(a)})
            audit.close(actual[0],sol['score'])
            at = audit.breakdown(s,out,block,actual[1],actual[2],vals)
            et = audit.breakdown(s,out,block,expected[1],expected[2],vals)
            audit.close(sum(at.values()),actual[0]); audit.close(sum(et.values()),expected[0])
            row = {'text':text, 'preferred_correct':good(lookup[actual[1][block.index(i)]]),
                'preferred':audit.candidate(lookup[actual[1][block.index(i)]]),
                'constrained_expected':audit.candidate(lookup[expected[1][block.index(i)]]),
                'gap_expected_minus_actual':expected[0]-actual[0],
                'component_delta':{k:et[k]-at[k] for k in at},
                'actual_plans':actual[2]['plans'], 'constrained_plans':expected[2]['plans'],
                'preferred_sequence':[{'raw':out['tokens'][j]['raw'],
                    'analysis':audit.candidate(next(a for a in out['tokens'][j]['analysis']['analyses'] if a['analysis_id'] == aid)) if aid else None}
                    for j,aid in zip(block,actual[1])],
                'configuration_search_exact':False,'diagnostic_not_fit':True}
            contrasts.append(row)
            print(json.dumps({'arm':name,**{k:row[k] for k in ['text','preferred_correct','gap_expected_minus_actual','component_delta']}},ensure_ascii=False),flush=True)
        result[name] = contrasts
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    save_json(ROOT/'results_s06e_r3/diagnosis/final-example-scores.json', {
        'status':'PASS','contrasts':result,'independent_score_sums_verified':True,
        'known_authored_diagnostic_constraints_only':True, 'new_training':False})


if __name__ == '__main__': main()
