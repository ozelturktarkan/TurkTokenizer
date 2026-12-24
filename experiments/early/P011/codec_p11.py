"""Frozen append-only morphology vocabulary; all old IDs are unchanged."""
import json
from pathlib import Path

import bootstrap
from codec_p10 import Tokenizer as BaseCodec
from morphology_s06e_r4 import key
from training_controls.architecture_p11.corpus import RESULTS, digest

VERSION='P11-APPEND-ONLY-CODEC-1'


class Tokenizer(BaseCodec):
    def __init__(self):
        super().__init__()
        manifest=RESULTS/'vocabulary-manifest.json';self.extension_manifest=json.loads(manifest.read_text(encoding='utf8'))
        m=self.extension_manifest
        if m['version']!=VERSION or m['base_size']!=len(self.entries):raise ValueError('P11_CODEC_BASE')
        if digest(self.model_dir/'bundle.json')!=m['base_bundle_sha256']:raise ValueError('P11_CODEC_BASE_CHANGED')
        if digest(bootstrap.ROOT/'results_architecture_p10/vocabulary-manifest.json')!=m['parent_extension_manifest_sha256']:
            raise ValueError('P11_CODEC_PARENT_CHANGED')
        for name,sha in m['source_sha256'].items():
            if digest(bootstrap.ROOT/name)!=sha:raise ValueError('P11_CODEC_SOURCE_CHANGED:'+name)
        p=RESULTS/'vocabulary-extension.json'
        if digest(p)!=m['extension_sha256']:raise ValueError('P11_CODEC_EXTENSION_CHANGED')
        for row in json.loads(p.read_text(encoding='utf8')):
            index=len(self.entries);surface=bytes.fromhex(row['surface_hex']);text=surface.decode('utf8')
            kind=row['kind']
            expected=key([row['lexeme_id'],text]) if kind=='ROOT' else key([row['record_id'],row['morpheme_id'],text])
            if kind not in {'ROOT','AFFIX'} or row['key']!=expected or (kind,expected) in self.lookup:raise ValueError('P11_CODEC_ENTRY')
            self.lookup[kind,expected]=index;self.entries.append(row);self.surfaces.append(surface)
        if len(self.entries)!=m['total_size']:raise ValueError('P11_CODEC_SIZE')

    def manifest(self):
        return {**super().manifest(),'id':VERSION,'old_ids_unchanged':self.extension_manifest['base_size'],
                'append_only_extension':[self.extension_manifest['base_size'],len(self.entries)],
                'semantic_accuracy_target_percent':90,'fallback_target_percent_max':None,
                'fallback_quota_enforced':False,
                'extension_manifest_sha256':digest(RESULTS/'vocabulary-manifest.json')}
