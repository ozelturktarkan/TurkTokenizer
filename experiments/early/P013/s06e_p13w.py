"""Experimental path-first Turkish tokenizer: native paths -> scorer -> risk -> IDs.

This entry uses the new TrMor-supervised path scorer. It does not replace the
selected P6 entry. BPE only encodes bytes; it never consumes a rejected parse.
"""
import argparse
import json

import bootstrap
from candidates_p13 import encodable, encode_path
from typed_candidates_p11 import Analyzer
from confidence_p13w import Gate
from path_ranker_p13 import Ranker
from s06e_r4bpe import protected_spans
from codec_p13 import Tokenizer as ByteCodec
from segmentation_s02 import spans as lexical_spans

VERSION = 'S06E-P13W-PathFirst-Experimental-v0.1.0'


class Tokenizer:
    def __init__(self):
        self.codec = ByteCodec(); self.analyzer = Analyzer(); self.gate = Gate()
        self.ranker = Ranker(bootstrap.ROOT / self.gate.model['ranker_model_directory'])
        self.ranker.set_candidate_lookup(lambda raw:self.analyzer.candidates(raw))
        expected = self.gate.model.get('native_manifest')
        if expected is None or self.analyzer.manifest() != expected:
            raise ValueError('P13_NATIVE_DEPENDENCIES_CHANGED')

    def decode(self, ids): return self.codec.decode(ids)
    def encode(self, text): return self.analyze_sentence(text)['input_ids']

    def analyze_sentence(self, text):
        if not isinstance(text, str): raise TypeError('P13_EXPECTS_UNICODE_TEXT')
        text.encode('utf-8')
        protected = protected_spans(text); regions = []; cursor = 0
        for lo, hi, reason in protected:
            if cursor < lo: regions.append((cursor, lo, None))
            regions.append((lo, hi, reason)); cursor = hi
        if cursor < len(text): regions.append((cursor, len(text), None))
        ids = []; output_spans = []
        def append(lo, hi, route, reason, path=None, decision=None, admission=None):
            raw = text[lo:hi]; first = len(ids)
            encoded = encode_path(path, self.codec, raw) if route == 'MORPH' else self.codec.encode_bytes(raw.encode('utf-8'))
            if route == 'BPE' and any(not self.codec.ranges['bpe'][0] <= i < self.codec.ranges['bpe'][1] for i in encoded):
                raise AssertionError('P13_REJECTED_PATH_ID_LEAK')
            ids.extend(encoded)
            output_spans.append({'start': lo, 'end': hi, 'raw': raw, 'route': route, 'reason': reason,
                                 'id_start': first, 'id_end': len(ids), 'input_ids': encoded,
                                 'accepted_path': path if route == 'MORPH' else None,
                                 'proposal': decision, 'admission': admission})
        for lo, hi, reason in regions:
            if reason:
                append(lo, hi, 'BPE', reason); continue
            region = text[lo:hi]; units = list(lexical_spans(region))
            words = [region[u.start:u.end] for u in units]; cursor = lo
            for i, unit in enumerate(units):
                start, end = lo + unit.start, lo + unit.end; raw = text[start:end]
                if cursor < start: append(cursor, start, 'BPE', 'LAYOUT')
                if unit.kind not in {'WORD', 'ABBREVIATION'}:
                    append(start, end, 'BPE', unit.kind); cursor = end; continue
                candidates = self.analyzer.candidates(raw)
                # Ranking sees every supported path, even if the old ID bundle
                # cannot encode it. An ID miss never silently promotes runner-up.
                decision = self.ranker.choose(words, i, candidates['paths'], codec=self.codec)
                can_emit = bool(decision) and encodable(decision['path'], self.codec)
                admission = self.gate.decide(raw, decision, candidates['search_complete'], can_emit)
                if admission['accepted']:
                    append(start, end, 'MORPH', admission['reason'], decision['path'], decision, admission)
                else:
                    append(start, end, 'BPE', admission['reason'], decision=decision, admission=admission)
                cursor = end
            if cursor < hi: append(cursor, hi, 'BPE', 'LAYOUT')
        if self.decode(ids) != text: raise AssertionError('P13_DOCUMENT_ROUNDTRIP')
        return {'tokenizer_version': VERSION, 'raw': text, 'input_ids': ids, 'spans': output_spans,
                'lossless': True, 'production_selected': False,
                'morphology_target': 'CANONICAL_FUNCTIONAL_PATH',
                'raw_boundary_gold_accuracy': None,
                'vocabulary_size': len(self.codec.entries), 'dynamic_ids': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('text')
    parser.add_argument('--compact', action='store_true')
    args = parser.parse_args(); result = Tokenizer().analyze_sentence(args.text)
    if args.compact:
        result = {'version': result['tokenizer_version'], 'lossless': result['lossless'],
                  'tokens': [{'raw': s['raw'], 'route': s['route'], 'reason': s['reason'],
                              'path': s['accepted_path']['key'] if s['accepted_path'] else None}
                             for s in result['spans'] if not s['raw'].isspace()]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
