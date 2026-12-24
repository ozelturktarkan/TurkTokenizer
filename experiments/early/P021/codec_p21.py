"""Deterministic append-only IDs for the eight new executable suffix records."""
import itertools
import json
from pathlib import Path
from codec_p20 import Tokenizer as ParentCodec
from grammar_p21 import records
from morphology_s06e_r4 import key
from bootstrap import ROOT

VERSION = 'P21-APPEND-ONLY-CA-CODEC-1'


class Tokenizer(ParentCodec):
    def __init__(self):
        super().__init__()
        self.p21_base_size = len(self.entries)
        registry = json.loads((ROOT/'upstream/base/registry/v0.3.0.json').read_text(encoding='utf8'))
        rows = registry['records']
        extra = []
        for r in records({r['id']: r for r in rows}):
            mid = r['morpheme_ids'][0]
            for letters in itertools.product(*[(c.lower(), c.upper()) for c in r['surface']]):
                surface = ''.join(letters)
                extra.append({'kind': 'AFFIX', 'key': key([r['id'], mid, surface]),
                    'surface_hex': surface.encode('utf8').hex(), 'record_id': r['id'],
                    'morpheme_id': mid, 'origin': 'P21_EXECUTABLE_ADJECTIVE_CA'})
        for row in sorted(extra, key=lambda r: r['key']):
            pair = (row['kind'], row['key']); assert pair not in self.lookup
            self.lookup[pair] = len(self.entries)
            self.entries.append(row); self.surfaces.append(bytes.fromhex(row['surface_hex']))

    def manifest(self):
        import hashlib
        return {**super().manifest(), 'id': VERSION, 'old_ids_unchanged': self.p21_base_size,
                'append_only_extension': [self.p21_base_size, len(self.entries)],
                'P21_codec_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
