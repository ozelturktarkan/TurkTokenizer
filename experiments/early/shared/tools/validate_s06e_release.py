"""Verify the public facade, stricter registry links, and frozen predictors."""
import copy
import gzip
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, Runtime
from s06e_hizalama import make_runtime, validate_registry_links
from runtime_s06e_within import make_runtime as r2_runtime
from runtime_s06e_ua_hizalama import make_runtime as r1_runtime

if __name__ == '__main__':
    checked = 0
    for arm in ['control', 'within_path']:
        public = make_runtime(arm, multilevel=True)
        old = r2_runtime(multilevel=True) if arm == 'within_path' else r1_runtime(arm, multilevel=True)
        for text in ['Senin çocuğun uyudu.', 'Senin çocukların uyudu.', 'Çocuk güle güle geldi.',
                     'Ben çocuğum.', '  I\u0307zmir’e\tgit.\r\n', '']:
            a, b = public.analyze_sentence(text), old.analyze_sentence(text)
            assert a['tokens'] == b['tokens'] and a['global_solutions'] == b['global_solutions']
            assert a['ab04_multilevel'] == b['ab04_multilevel']
            assert Runtime.reconstruct(a) == text
            checked += 1
        full = public.analyze_word('çocuğum')
        limited = public.analyze_word('çocuğum', 1)
        assert full['full_candidate_count'] == len(full['analyses']) > 1
        assert limited['selection_truncated'] and len(limited['canonical_analyses']) == 1
        assert full == public.analyze_word('çocuğum')
        bad = copy.deepcopy(full['analyses'][0])
        bad['morpheme_ids'][0] = 'NOT_A_REGISTRY_MORPHEME'
        try:
            validate_registry_links([bad], public.analyzer.rows)
        except ValueError as error:
            assert 'REGISTRY_MORPHEME_MISMATCH' in str(error)
        else:
            raise AssertionError('Invalid registry/morpheme pair accepted')
    candidates = 0
    with gzip.open(ROOT/'results_s05six/fit/train-candidates.jsonl.gz', 'rt', encoding='utf-8') as f:
        for line in f:
            for t in json.loads(line)['tokens']:
                validate_registry_links(t['analysis']['analyses'], public.analyzer.rows)
                candidates += len(t['analysis']['analyses'])
    result = {'status': 'PASS', 'public_sentence_replays': checked,
              'TRAIN_registry_candidate_links_checked': candidates,
              'invalid_registry_morpheme_rejected': True, 'word_output_truncation_and_cache': True}
    save_json(ROOT/'results_s06e_ua_hizalama/release-contracts.json', result)
    print(json.dumps(result), flush=True)
