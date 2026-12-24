"""R5 candidate experiment with an append-only extension of R4's token IDs."""
import json
from bootstrap import ROOT
from s06e_r4bpe import Tokenizer as R4Tokenizer, digest, protected_spans
from morphology_s06e_r4 import key
from s06e_r5 import VERSION as NATIVE_VERSION

VERSION = 'S06E-R5BPE-Lexical-v0.1.0'
MODEL = ROOT / 'models/s06e-r5'
DEPENDENCIES = {'analyzer_s06e_r5.py', 's06e_r5.py', 's06e_r5bpe.py',
                'data/s06e-r5/lexical-readings.json', 'S06E-R5-protokol.json'}


class _LazyR5:
    def __init__(self): self.runtime = None

    def analyze_sentence(self, text):
        if self.runtime is None:
            from s06e_r5 import make_runtime
            self.runtime = make_runtime()
        return self.runtime.analyze_sentence(text)


class Tokenizer(R4Tokenizer):
    def __init__(self, policy='selective'):
        super().__init__(policy)
        bundle = json.loads((MODEL / 'bundle.json').read_text(encoding='utf-8'))
        if bundle['format'] != 'R5_APPEND_ROOTS_1' or set(bundle['dependencies']) != DEPENDENCIES:
            raise ValueError('R5_BUNDLE_FORMAT')
        if bundle['parent_bundle_sha256'] != digest(self.model_dir / 'bundle.json'):
            raise ValueError('R5_PARENT_BUNDLE')
        if any(digest(ROOT / n) != h for n, h in bundle['dependencies'].items()):
            raise ValueError('R5_SOURCE_HASH')
        if digest(MODEL / 'roots.json') != bundle['roots_sha256']:
            raise ValueError('R5_ROOTS_HASH')
        extra = json.loads((MODEL / 'roots.json').read_text(encoding='utf-8'))
        start = len(self.entries)
        if extra['start_id'] != start or extra['format'] != 'R5_ROOT_EXTENSION_1':
            raise ValueError('R5_APPEND_START')
        for row in extra['entries']:
            surface = bytes.fromhex(row['surface_hex'])
            expected = key([row['lexeme_id'], surface.decode('utf-8')])
            if row['kind'] != 'ROOT' or row['key'] != expected or ('ROOT', expected) in self.lookup:
                raise ValueError('R5_ROOT_KEY')
            self.lookup['ROOT', expected] = len(self.entries)
            self.entries.append(row)
            self.surfaces.append(surface)
        self.ranges['root_extension_r5'] = [start, len(self.entries)]
        self.r5_bundle_hash = digest(MODEL / 'bundle.json')

    def manifest(self):
        out = super().manifest()
        out.update(id=VERSION, bundle_sha256=self.r5_bundle_hash,
                   parent_bundle_sha256=digest(self.model_dir / 'bundle.json'),
                   morphology_base=NATIVE_VERSION, historical_R4_ids_unchanged=True,
                   old_decoder_accepts_new_extension_ids=False)
        return out

    def encode_from_analysis(self, output, policy=None):
        if output.get('tokenizer_version') != NATIVE_VERSION:
            raise ValueError('R5_EXPECTS_R5_OUTPUT')
        text = output['raw']; spans = []; ids = []; cursor = 0
        protected = protected_spans(text)

        def append(start, end, item, token_index=None):
            offset = len(ids); ids.extend(item['input_ids'])
            spans.append({'start': start, 'end': end, 'token_index': token_index,
                          'id_start': offset, 'id_end': len(ids), **item})

        for i, token in enumerate(output['tokens']):
            start, end = token['start'], token['end']
            if not cursor <= start <= end <= len(text) or text[start:end] != token['raw']:
                raise ValueError('INVALID_RAW_SPANS')
            if start > cursor:
                append(cursor, start, {'route': 'BPE', 'reason': 'LAYOUT',
                    'input_ids': self.encode_bytes(text[cursor:start].encode('utf-8')), 'analysis_id': None})
            forced = next((why for lo, hi, why in protected if lo < end and hi > start), None)
            append(start, end, self.route_token(token, forced, policy), i)
            cursor = end
        if cursor < len(text):
            append(cursor, len(text), {'route': 'BPE', 'reason': 'LAYOUT',
                'input_ids': self.encode_bytes(text[cursor:].encode('utf-8')), 'analysis_id': None})
        if self.decode(ids) != text:
            raise AssertionError('R5_HYBRID_ROUNDTRIP')
        return {'raw': text, 'input_ids': ids, 'spans': spans, 'tokenizer_version': VERSION,
                'policy': policy or self.policy, 'lossless': True, 'morphology_decisions_changed': False}

    def analyze_sentence(self, text, include_native=False):
        if self.native is None:
            self.native = _LazyR5()
        out = super().analyze_sentence(text, include_native)
        out['tokenizer_version'] = VERSION
        return out
