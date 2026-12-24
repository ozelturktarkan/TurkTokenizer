"""Verify the frozen historical releases and seal this experiment's local delivery."""
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import bootstrap
from common import sha,save_json
from s06e_a123 import verified_selection,read
from s06e_a123bpe import load_selected


def main():
    dest=ROOT/'results_a123/delivery-manifest.json'
    if dest.exists():raise RuntimeError('Delivery manifest exists')
    seal=verified_selection();summary=read(ROOT/'results_a123/comparison.json');assert summary['status']=='COMPLETE'
    frozen=read(ROOT/'results_a123/historical-freeze.json');assert all(sha(ROOT/n)==h for n,h in frozen.items())
    for condition in seal['test_conditions']:
        for split in ('dev','test'):
            folder=ROOT/'results_a123/eval'/condition/split;r=read(folder/'summary.json')
            assert r['status']=='COMPLETE' and r['outputs_sha256']==sha(folder/'outputs.jsonl.gz')
            assert r['word_metrics_sha256']==sha(folder/'word-metrics.jsonl.gz')
    codec=load_selected();text='Benim çocuğum kitabı okuyor.'
    encoded=codec.analyze_sentence(text,True);assert codec.decode(encoded['input_ids'])==text
    assert encoded['manifest']['A1_arm']==seal['selected_config']['arm']
    assert encoded['manifest']['component_weights']==seal['selected_config']['weights']
    save_json(ROOT/'results_a123/selected-loader-receipt.json',{'status':'PASS','condition':seal['selected_condition'],
        'encoded':encoded,'sealed_model_and_source_hashes_verified':True,'historical_files_unchanged':len(frozen)})
    paths=set(seal['files'])|{'S06E-A123-degerlendirmesi.md','a1_corpus.py','a123_measurement.py','a123_ranking.py',
        's06e_a123.py','s06e_a123bpe.py','tools/fetch_a1_corpora.py','tools/partition_a1_corpus.py',
        'tools/prepare_a1_training.py','tools/fit_a1.py','tools/fit_a3.py','tools/evaluate_a123.py',
        'tools/evaluate_a123_history.py','tools/select_a123.py','tools/validate_a123.py','tools/report_a123.py','tools/finalize_a123.py'}
    for root in ('models/a123','data/a1a2a3-sources-v1','training/a1-large-v1','results_a123'):
        paths.update(str(p.relative_to(ROOT)).replace('\\','/') for p in (ROOT/root).rglob('*') if p.is_file())
    files={p:sha(ROOT/p) for p in sorted(paths)}
    save_json(dest,{'version':'A123_DELIVERY_1','status':'COMPLETE','files':files,'historical_files_unchanged':len(frozen),
        'TEST_did_not_select_model_or_thresholds':True,'default_promoted':False,'new_GitHub_push_performed':False,
        'scope':'Local scored experiment and reusable native/BPE entries; full original R5 workspace dependencies required'})
    verified_selection();assert all(sha(ROOT/p)==h for p,h in files.items())
    print(json.dumps({'status':'COMPLETE','delivery_files':len(files),'historical_files_unchanged':len(frozen),
                      'selected':seal['selected_condition'],'local_report':'S06E-A123-degerlendirmesi.md'},ensure_ascii=False),flush=True)


if __name__=='__main__':main()
