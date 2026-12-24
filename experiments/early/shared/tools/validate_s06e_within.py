"""Validate R2 group conservation and existing independent diagnostics."""
import json
import math
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, sha, Runtime
from runtime_s06e_within import make_runtime
from runtime_s06e_ua_hizalama import make_runtime as control_runtime
from validate_s05_ablation import AGREEMENT, agreement_diagnostic
from validate_s05six import diagnostic
from validate_s06 import verify_objective
from analysis_schema_s06e import lemma_pos_key
from audit_s05_ua_scores import capture_configurations
from s06e import make_runtime as public_runtime

DEST = ROOT/'results_s06e_ua_hizalama/r2'


def main():
    frozen = json.loads((DEST/'freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    rt = make_runtime(multilevel=True)
    control = control_runtime('control')
    capture_configurations(rt)
    capture_configurations(control)
    texts = [r[0] for r in AGREEMENT] + ['Çocuk güle güle geldi.', 'Güle, güle.', 'Güle\ngüle.',
        'Rapor yeniden yazdırıldı.', '  I\u0307zmir’e 3,5 14.30\'da\tgit.\r\n', '', '😀']
    groups = objectives = 0
    for text in texts:
        before = control.analyze_sentence(text)
        after = rt.analyze_sentence(text)
        assert Runtime.reconstruct(after) == text
        for a,b in zip(before['tokens'], after['tokens'], strict=True):
            assert (a['raw'], a['start'], a['end'], a['analysis']) == (b['raw'], b['start'], b['end'], b['analysis'])
        for block, captured in rt.context_selector.audit_captured.items():
            # capture_configurations retains prior blocks; inspect this output only.
            if block not in [tuple(s['indices']) for s in after['global_solutions']]:
                continue
            old = control.context_selector.audit_captured[block]['unaries']
            new = captured['unaries']
            for i in block:
                keys = {lemma_pos_key(a) for a in after['tokens'][i]['analysis']['analyses']}
                for key in keys:
                    ids = [a['analysis_id'] for a in after['tokens'][i]['analysis']['analyses'] if lemma_pos_key(a) == key]
                    assert math.isclose(max(old[i][aid] for aid in ids), max(new[i][aid] for aid in ids), abs_tol=1e-9)
                    groups += 1
        objectives += verify_objective(rt.context_selector, after)
    ag = agreement_diagnostic(rt)
    sg = diagnostic(rt)
    save_json(DEST/'agreement.json', ag)
    save_json(DEST/'segmentation.json', sg)
    # The public word API validates the complete inventory before display truncation.
    public = public_runtime('control')
    word = public.analyze_word('çocuğum')
    limited = public.analyze_word('çocuğum', 1)
    assert limited['selection_truncated'] and limited['full_candidate_count'] == len(word['analyses'])
    assert len(limited['analyses']) == len(limited['canonical_analyses']) == 1
    assert public.analyze_word('çocuğum') == word
    assert public.analyze_sentence(texts[0]) == control.analyze_sentence(texts[0])
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    result = {'status': 'PASS', 'sentences': len(texts), 'group_maximum_checks': groups,
              'independent_objective_blocks': objectives, 'agreement': ag['counts'],
              'segmentation': {k:v for k,v in sg.items() if k != 'rows'},
              'public_word_inventory_and_cache_checked': True, 'frozen_files_unchanged': True}
    save_json(DEST/'contracts.json', result)
    print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
