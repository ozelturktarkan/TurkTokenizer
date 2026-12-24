"""Reviewed supervision view over frozen P11 native path identities."""
import json
from functools import lru_cache
import bootstrap
from morphology_p11 import make_path, source_path as original_source_path

VERSION='P12-REVIEWED-FUNCTIONAL-PATH-1'
_review=json.loads((bootstrap.ROOT/'training_controls/architecture_p12/lexical-review.json').read_text(encoding='utf8'))
TEMPLATES={(r['source_root'],r['source_root_pos']):r for r in _review['templates']}


@lru_cache(maxsize=150000)
def source_path(text):
    original=original_source_path(text)
    if original is None:return None
    template=TEMPLATES.get((original['root'],original['root_pos']))
    if template is None:return original
    # Native keys never change. Only the corpus supervision representation does.
    metadata={k:v for k,v in original.items() if k not in {'root','root_pos','events','final_pos','key'}}
    return make_path(template['native_root'],template['native_root_pos'],
        template['prefix_events']+original['events'],original['final_pos'],**metadata,
        original_key=original['key'],reviewed_expansion=template['id'])
