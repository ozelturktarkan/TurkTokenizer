"""R3 compatibility, conservation, independent objective and regression checks."""
import copy, json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import Runtime, save_json, sha
from s06e_r3 import make_runtime, ARMS
from s06e_hizalama import make_runtime as r2_runtime
from agreement_s06e_r3 import referent, subject_compatible, possessor_compatible, uncertain_scope
from validate_s05_ablation import AGREEMENT, agreement_diagnostic
from validate_s05six import diagnostic
from validate_s06 import verify_objective
from audit_s05_ua_scores import capture_configurations
from analysis_schema_s06e import lemma_pos_key
from build_s06e_r3_planner import source
import evaluate_global as eg

DEST = ROOT/'results_s06e_r3'


def unit_contracts():
    def a(lemma, pos, mids=(), **f):
        return {'lemma':lemma, 'output_pos':pos, 'root_pos':pos, 'morpheme_ids':list(mids), 'features':f}
    ben = a('ben', 'PRON', Case='Nom', Person='1', Number='Sing')
    biz = a('biz', 'PRON', Case='Nom', Number='Sing')
    onlar = a('o', 'PRON', Case='Nom', Number='Plur')
    noun = a('çocuk', 'NOUN', Number='Sing', Case='Nom')
    cop1 = a('çocuk', 'NOUN', ('COP_PRESENT', 'AGR_1_SING'), VerbForm='Fin', Person='1', Number='Sing')
    cop1pl = a('çocuk', 'NOUN', ('COP_PRESENT', 'AGR_1_PLUR'), VerbForm='Fin', Person='1', Number='Plur')
    fin3 = a('gel', 'VERB', VerbForm='Fin', Person='3', Number='Sing')
    assert not subject_compatible(ben, noun, True)
    assert subject_compatible(ben, cop1, True)
    assert not subject_compatible(ben, cop1pl, True)
    assert referent(biz) == ('1', 'Plur') and subject_compatible(biz, cop1pl, True)
    assert subject_compatible(onlar, fin3, False)  # third-plural + singular predicate stays possible
    assert not subject_compatible(a('yarın', 'PRON', ('REL_KI_PRON',)), cop1pl, False)
    assert subject_compatible(a('biz', 'PRON', ('REL_KI_PRON',), Person='1'), fin3, False)
    assert subject_compatible(ben, fin3, False, uncertain=True)
    assert subject_compatible(noun, cop1pl, True)  # inclusive/appositional nominal subject unresolved
    mine = a('kitap', 'NOUN', **{'Person[psor]':'1', 'Number[psor]':'Sing'})
    theirs = a('kitap', 'NOUN', **{'Person[psor]':'3', 'Number[psor]':'Sing'})
    assert possessor_compatible(ben, mine) and not possessor_compatible(ben, theirs)
    assert possessor_compatible(onlar, theirs)  # not overconstrained by possessor number
    assert possessor_compatible(ben, theirs, uncertain=True)
    assert (ROOT/'planner_s06e_r3.py').read_text(encoding='utf-8') == source()
    return 15


def main():
    frozen = json.loads((DEST/'freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    unit = unit_contracts()
    old = r2_runtime('within_path', multilevel=True); capture_configurations(old)
    texts = [r[0] for r in AGREEMENT] + [
        'Eski bir haritaya bakarken bugünkü yolları hemen bulamayabiliriz.',
        'Çocuk güle güle geldi.', 'Güle, güle.', 'Güle\ngüle.',
        'Ben ve sen geldik.', 'Ben, sen ve o geldik.', 'Biz Türkler geldik.',
        'Onlar geldi.', 'Onlar geldiler.', 'Onların kitabı kayboldu.',
        'Bizimki geldi.', 'Sen ve ben çocuğuz.', 'Ben çocuk muyum?',
        'Benim kitabın kayboldu.', 'Senin kitabım kayboldu.',
        'Benim kitabım kayboldu.', 'Senin kitabın kayboldu.',
        "Ali'nin kitabım kayboldu.", "Ali'nin kitabı kayboldu.",
        'Ben sizin çocuğunuzum.', 'Dünkü bugünkünden güzeldi.',
        'Rapor yeniden yazdırıldı.', '  I\u0307zmir’e 3,5 14.30\'da\tgit.\r\n', '', '😀']
    baselines = {}
    for text in texts:
        out = old.analyze_sentence(text)
        baselines[text] = (out, copy.deepcopy(old.context_selector.audit_captured))
    result = {'status':'PASS', 'unit_contracts':unit, 'diagnostics':{}}
    for arm in ARMS:
        rt = make_runtime(arm, multilevel=True); capture_configurations(rt)
        objective = groups = plans = 0
        for text in texts:
            before, oldcap = baselines[text]
            out = rt.analyze_sentence(text)
            assert Runtime.reconstruct(out) == text
            assert ''.join(p['surface'] for p in out['ab04_multilevel']['pieces']) == text
            for a,b in zip(before['tokens'], out['tokens'], strict=True):
                assert (a['raw'],a['start'],a['end'],a['analysis']) == (b['raw'],b['start'],b['end'],b['analysis'])
            eg.validate_graph(out)
            objective += verify_objective(rt.context_selector, out)
            for sol in out['global_solutions']:
                block = tuple(sol['indices']); new = rt.context_selector.audit_captured[block]
                prior = oldcap[block]['unaries']
                if arm == 'plans':
                    assert new['unaries'] == prior, 'Final-only ablation changed R2 unaries'
                for i in block:
                    aa = out['tokens'][i]['analysis']['analyses']
                    for key in {lemma_pos_key(a) for a in aa}:
                        ids = [a['analysis_id'] for a in aa if lemma_pos_key(a) == key]
                        assert math.isclose(max(new['unaries'][i][aid] for aid in ids), max(prior[i][aid] for aid in ids), abs_tol=1e-8)
                        groups += 1
                uncertain = uncertain_scope(out['tokens'], block)
                assert any(not c['bindings'] and not c['plans'] for c in new['configs']), 'Null plan missing'
                for config in new['configs']:
                    for plan in config['plans']:
                        plans += 1
                        for role in plan['roles']:
                            if not role['relation'].startswith('nsubj') or uncertain:
                                continue
                            i, j = role['argument'], role['predicate']
                            a = next(a for a in out['tokens'][i]['analysis']['analyses'] if a['analysis_id'] == role['argument_analysis_id'])
                            b = next(a for a in out['tokens'][j]['analysis']['analyses'] if a['analysis_id'] == role['predicate_analysis_id'])
                            # Independent checks for explicit personal pronouns and zero-copula leakage.
                            if a['output_pos'] == 'PRON' and a['lemma'] in {'ben','sen','biz','siz'} and not any(m.startswith('REL_KI') for m in a['morpheme_ids']) and not a['features'].get('Person[psor]'):
                                p = '1' if a['lemma'] in {'ben','biz'} else '2'
                                assert b['features'].get('Person') == p
                                if b['features'].get('Number'):
                                    assert b['features']['Number'] == ('Plur' if a['lemma'] in {'biz','siz'} or a['features'].get('Number') == 'Plur' else 'Sing')
                        for link in plan['links']:
                            if link['relation'] != 'nmod:poss' or uncertain:
                                continue
                            a = next(a for a in out['tokens'][link['dependent']]['analysis']['analyses'] if a['analysis_id'] == link['dependent_analysis_id'])
                            b = next(a for a in out['tokens'][link['head']]['analysis']['analyses'] if a['analysis_id'] == link['head_analysis_id'])
                            if a['output_pos'] == 'PRON' and a['lemma'] in {'ben','sen'} and not any(m.startswith('REL_KI') for m in a['morpheme_ids']) and not a['features'].get('Person[psor]'):
                                assert b['features'].get('Person[psor]') == ('1' if a['lemma'] == 'ben' else '2')
        initial = rt.analyze_sentence(texts[0]); rt.analyze_sentence(texts[8]); assert rt.analyze_sentence(texts[0]) == initial
        word = rt.analyze_word('çocuğum'); limited = rt.analyze_word('çocuğum', 1)
        assert limited['selection_truncated'] and limited['full_candidate_count'] == len(word['analyses'])
        assert rt.analyze_word('çocuğum') == word
        ag = agreement_diagnostic(rt); seg = diagnostic(rt)
        save_json(DEST/'contracts'/f'{arm}-agreement.json', ag)
        save_json(DEST/'contracts'/f'{arm}-segmentation.json', seg)
        result['diagnostics'][arm] = {'sentences':len(texts), 'independent_objective_blocks':objective,
            'conserved_group_maxima':groups, 'inspected_retained_plans':plans,
            'agreement':ag['counts'], 'segmentation':{k:v for k,v in seg.items() if k != 'rows'}}
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    result.update(candidate_identity=True, lossless=True, cache_isolation=True,
                  final_only_unaries_identical_to_R2=True, historical_files_unchanged=True)
    save_json(DEST/'contracts/summary.json', result)
    print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == '__main__': main()
