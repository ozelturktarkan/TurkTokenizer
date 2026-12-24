"""Predeclared DEV selection, CALIB abstention grid, and immutable pre-TEST seal."""
import argparse
import gzip
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import bootstrap
from common import sha,save_json
from s06e_a123 import read
from a123_measurement import a2_summary


def output(path,value):
    if path.exists():raise RuntimeError('Refusing to replace selection or seal: '+str(path))
    save_json(path,value)
    print(json.dumps({k:v for k,v in value.items() if k not in ('grid','files')},ensure_ascii=False),flush=True)


def dev(condition):return read(ROOT/'results_a123/eval'/condition/'dev/summary.json')


def select_a1():
    candidates={arm:dev('a1-'+arm) for arm in ('small','large')}
    arm=min(candidates,key=lambda a:(-candidates[a]['counts']['preferred_lemma_pos'],
                                    candidates[a]['counts']['legacy_selected_lemma_wrong'],a!='large'))
    output(ROOT/'results_a123/A1-selection.json',{'arm':arm,'condition':'a1-'+arm,'selection_pool':'NEW_DEV',
        'rule':read(ROOT/'A1-A2-A3-kosu-v1.json')['A1_selection'],
        'candidates':{a:r['counts'] for a,r in candidates.items()},
        'summary_hashes':{a:sha(ROOT/'results_a123/eval'/('a1-'+a)/'dev/summary.json') for a in candidates}})


def select_a3():
    a1=read(ROOT/'results_a123/A1-selection.json'); base=a1['condition']
    candidates={c:dev(c) for c in (base,'a3-control','a3-hn')}
    def distance(c):return sum((w-1.)**2 for w in candidates[c]['config']['weights'])
    chosen=min(candidates,key=lambda c:(-candidates[c]['counts']['preferred_lemma_pos'],
                                        candidates[c]['counts']['legacy_selected_lemma_wrong'],distance(c),c))
    output(ROOT/'results_a123/A3-selection.json',{'condition':chosen,'config':candidates[chosen]['config'],
        'selection_pool':'NEW_DEV','A1_retained_as_no_ranking_training_control':True,
        'MAIN_training_exposed':chosen=='a3-hn','candidates':{c:r['counts'] for c,r in candidates.items()},
        'summary_hashes':{c:sha(ROOT/'results_a123/eval'/c/'dev/summary.json') for c in candidates}})


def select_a2():
    chosen=read(ROOT/'results_a123/A3-selection.json')['condition']
    path=ROOT/'results_a123/eval'/chosen/'calib/word-metrics.jsonl.gz'
    with gzip.open(path,'rt',encoding='utf-8') as src:rows=[json.loads(l) for l in src]
    grid=read(ROOT/'A1-A2-A3-kosu-v1.json')['A2_threshold_grid']; cells=[]
    for lex in grid:
        for feat in grid:cells.append(a2_summary(rows,{'lemma_threshold':lex,'feature_threshold':feat}))
    feasible=[r for r in cells if r['accepted'] and r['lemma_precision_pct']>=92. and r['feature_precision_pct']>=92.]
    best=min(feasible,key=lambda r:(-r['accepted'],-r['feature_precision_pct'],-r['lemma_precision_pct'],
                                    r['thresholds']['lemma_threshold']+r['thresholds']['feature_threshold'],
                                    r['thresholds']['lemma_threshold'])) if feasible else None
    output(ROOT/'results_a123/A2-selection.json',{'status':'FEASIBLE_ON_CALIB' if best else 'TARGET_INFEASIBLE_ON_PREDECLARED_GRID',
        'condition':chosen,'selection_pool':'NEW_CALIB','config':best['thresholds'] if best else None,
        'selected_metrics':best,'grid':cells,'word_metrics_sha256':sha(path),
        'retains_legacy_full_path_margin_gate':True,'full_path_confidence_calibrated':False,
        'empirical_CALIB_precision_is_not_a_TEST_guarantee':True})


def seal():
    a2=read(ROOT/'results_a123/A2-selection.json');a3=read(ROOT/'results_a123/A3-selection.json')
    output(ROOT/'models/a123/release.json',{'version':'S06E-A123-v1','condition':a3['condition'],
        'arm':a3['config']['arm'],'weights':a3['config']['weights'],'A2':a2['config'],
        'selection_source':'NEW_DEV_AND_CALIB_BEFORE_TEST','historical_default_promoted':False,
        'native_api':'s06e_a123.load_selected','hybrid_api':'s06e_a123bpe.load_selected',
        'vocabulary':'Frozen S06E-R5BPE, 224309 immutable IDs','full_path_confidence_calibrated':False})
    paths=['A1-A2-A3-kosu-v1.json','a1_corpus.py','a123_measurement.py','a123_ranking.py','s06e_a123.py','s06e_a123bpe.py',
           'tools/evaluate_a123.py','tools/select_a123.py','tools/fit_a1.py','tools/fit_a3.py','tools/validate_a123.py',
           'results_a123/A1-selection.json','results_a123/A3-selection.json','results_a123/A2-selection.json',
           'results_a123/contracts.json','training/a1-large-v1/manifest.json',
           'training/a1-large-v1/a3-replay.json']
    paths += [str(p.relative_to(ROOT)).replace('\\','/') for p in (ROOT/'models/a123').rglob('*.json')]
    paths += ['training/a1-large-v1/'+s+'.jsonl' for s in ('train','dev','calib','test')]
    assert read(ROOT/'results_a123/contracts.json')['status']=='PASS'
    historical=read(ROOT/'results_a123/historical-freeze.json');assert all(sha(ROOT/n)==h for n,h in historical.items())
    output(ROOT/'results_a123/pre-test-seal.json',{'version':'A123_TEST_SEAL_1','test_conditions':['r5','a1-small','a1-large','a3-control','a3-hn'],
        'selected_condition':a3['condition'],'selected_config':a3['config'],'A2_config':a2['config'],
        'files':{n:sha(ROOT/n) for n in sorted(set(paths))},'historical_files_verified':len(historical),
        'no_fitting_or_model_selection_after_TEST':True,'default_promoted':False})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['a1','a3','a2','seal']);a=p.parse_args()
    {'a1':select_a1,'a3':select_a3,'a2':select_a2,'seal':seal}[a.stage]()
