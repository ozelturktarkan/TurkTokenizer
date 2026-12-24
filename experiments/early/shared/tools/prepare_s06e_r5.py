"""Append dictionary-derived root surfaces; never fit on evaluation text."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, sha
from analyzer_s06e_r5 import R5Analyzer
from morphology_s06e_r4 import key, casing_variants
from s06e_r5bpe import DEPENDENCIES
from s06e_r4bpe import Tokenizer


def main():
    dest = ROOT / 'models/s06e-r5'
    if dest.exists(): raise RuntimeError('Refusing to overwrite R5 model')
    frozen = json.loads((ROOT / 'results_s06e_r5/historical-freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT / n) == h for n, h in frozen.items())
    lexicon = R5Analyzer().lexicon
    base = Tokenizer(); extra = {}
    for entry in lexicon.r5_added:
        for seed in lexicon.seed_variants(entry):
            for surface in casing_variants(seed):
                k = key([entry.id, surface])
                assert ('ROOT', k) not in base.lookup
                extra[k] = {'kind': 'ROOT', 'key': k, 'lexeme_id': entry.id,
                    'lemma': entry.lemma, 'root_pos': entry.pos,
                    'surface_hex': surface.encode('utf-8').hex()}
    save_json(dest / 'roots.json', {'format': 'R5_ROOT_EXTENSION_1', 'start_id': len(base.entries),
        'entries': [extra[k] for k in sorted(extra)], 'source': 'PINNED_LEXICAL_READINGS_ONLY'})
    bundle = {'format': 'R5_APPEND_ROOTS_1', 'parent_bundle_sha256': sha(ROOT / 'models/s06e-r4bpe/bundle.json'),
        'roots_sha256': sha(dest / 'roots.json'), 'dependencies': {n: sha(ROOT / n) for n in sorted(DEPENDENCIES)},
        'original_id_count': len(base.entries), 'appended_roots': len(extra),
        'new_semantic_training': False, 'evaluation_text_used_for_vocabulary': False}
    save_json(dest / 'bundle.json', bundle)
    print(json.dumps(bundle, ensure_ascii=False), flush=True)


if __name__ == '__main__': main()
