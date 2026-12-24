"""Freeze the named S06E package and compatibility adapters before experiments."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, sha
from analysis_schema_s06e import VERSION

if __name__ == '__main__':
    dest = ROOT / 'results_s06e_ua_hizalama'
    target = ROOT / 'models/s06e-ua-hizalama/bundle.json'
    if target.exists() or (dest / 'freeze.json').exists():
        raise RuntimeError('S06E package already frozen')
    old = json.loads((ROOT / 'results_s05_ua_alignment/freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT / n) == h for n, h in old.items())
    specs = {'schema': ('analysis_schema_s06e.py', 'S06E_SCHEMA_1'),
             'ranker': ('models/s05-ua/ua-ranker.json', 'FROZEN_UA_U_PLUS_A'),
             'ngram': ('models/s05six/nominal-case/a-ngram.json', 'ORTHOGRAPHIC_MWT_NOMINAL_CASE_R2'),
             'AB04': ('upstream/models/view-counts.json', 'FROZEN_S05_VOICE_COMPAT'),
             'unigram': ('models/s05six/unigram.model', 'SENTENCEPIECE_E_IDENTITY'),
             'registry': ('registry/s05-v0.3.1.json', 'S05_REGISTRY_031')}
    dependencies = ['analyzer_s05.py', 'analyzer_s04.py', 'analyzer_s02.py', 'runtime_s05.py', 'runtime_s02.py',
                    'lexicon_s04.py', 'data/s04/lexicon-additions.dict', 's05_ua_features.py', 's05_ablation_features.py',
                    's05six_features.py', 'context_ranker.py', 'context_s05.py', 'upstream/view_evidence.py',
                    'upstream/base/src/r5/ngram.py', 'upstream/base/src/r5/sequence.py', 'models/context-ranker.json',
                    'training/context-train-split.json', 'tools/audit_s05six_tag_alignment.py',
                    'results_s05six/fit/MWT-projections.json', 'results_s05six/fit/train-candidates.jsonl.gz']
    bundle = {'id': 'S06E-UA-Hizalama-v0.1.0', 'schema_version': VERSION,
              'resources': {k: {'path': p, 'adapter': a, 'sha256': sha(ROOT / p)} for k, (p, a) in specs.items()},
              'dependencies': {n: sha(ROOT / n) for n in dependencies},
              'training_source_sha256': sha(ROOT / 'upstream/base/data/ngram/tr_imst-ud-train.conllu'),
              'training_ngram_reproduction_required': True, 'new_training': False,
              'legacy_AB04_VoiceChain_projection_explicit': True}
    save_json(target, bundle)
    sources = ['analysis_schema_s06e.py', 'context_s06e.py', 'decoder_s06e.py', 'decisions_s06e.py',
               'runtime_s06e_ua_hizalama.py', 'S06E-UA-Hizalama-protokol.json',
               'tools/prepare_s06e.py', 'tools/build_s06e_decoder.py', 'tools/validate_s06e.py',
               'tools/evaluate_s06e.py', 'models/s06e-ua-hizalama/bundle.json',
               'upstream/base/data/ngram/tr_imst-ud-train.conllu',
               'results_s05_ua_alignment/ngram/summary.json', 'results_s05_ua_alignment/ngram/context-token-scores.jsonl',
               'results_s05_ua_alignment/ngram/context-runtime-decisions.jsonl.gz']
    old.update({n: sha(ROOT / n) for n in sources + dependencies})
    save_json(dest / 'freeze.json', old)
    print(json.dumps({'bundle': str(target), 'frozen_files': len(old)}), flush=True)
