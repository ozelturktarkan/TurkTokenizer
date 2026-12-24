"""S06E-R4BPE: frozen R3 morphology with an independent lossless byte fallback.

IDs are immutable in this model bundle. Surface variants carry explicit root
or affix metadata. BPE pieces have no asserted linguistic meaning. A separated
model decision is not a calibrated probability of correctness.
"""
import argparse, hashlib, json, re
from pathlib import Path
import bootstrap
from bootstrap import ROOT
from bpe_s06e_r4 import ByteBPE
from morphology_s06e_r4 import project, key

VERSION = 'S06E-R4BPE-v0.1.0'
MODEL = ROOT/'models/s06e-r4bpe'
POLICIES = ('selective','available')


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def protected_spans(text):
    """Lexical routing only; code and URLs are never executed or normalized."""
    found = []
    # Fences may be unterminated. Consume through EOF in that case.
    opening = re.compile(r'(?m)^[ \t]{0,3}(`{3,}|~{3,})[^\r\n]*(?:\r?\n|$)')
    cursor = 0
    while True:
        match = opening.search(text,cursor)
        if match is None: break
        fence = match.group(1)
        closing = re.compile(r'(?m)^[ \t]{0,3}'+re.escape(fence[0])+r'{'+str(len(fence))+r',}[ \t]*(?:\r?\n|$)')
        end = closing.search(text,match.end())
        stop = end.end() if end else len(text)
        found.append((match.start(),stop,'CODE_FENCE')); cursor = stop
    for pattern,reason in [(r'(`+)([^`\r\n]+)\1','INLINE_CODE'),(r'https?://[^\s<>]+','URL'),
                           (r'\S{129,}','LONG_RUN')]:
        found.extend((m.start(),m.end(),reason) for m in re.finditer(pattern,text))
    # Merge overlapping lexical regions. Boundaries are raw character offsets.
    merged = []
    for start,end,reason in sorted(found):
        if merged and start < merged[-1][1]:
            old = merged[-1]; merged[-1] = (old[0],max(end,old[1]),old[2])
        else: merged.append((start,end,reason))
    return merged


class Tokenizer:
    def __init__(self, policy='selective', model_dir=MODEL):
        if policy not in POLICIES: raise ValueError('UNKNOWN_ROUTING_POLICY')
        self.policy = policy; self.model_dir = Path(model_dir).resolve(); self.native = None
        self.bundle = json.loads((self.model_dir/'bundle.json').read_text(encoding='utf-8'))
        if self.bundle.get('format') != 'R4_BUNDLE_1' or set(self.bundle['files']) != {'bpe.json','vocab.json'}:
            raise ValueError('R4_BUNDLE_FORMAT')
        for name,expected in self.bundle['files'].items():
            if digest(self.model_dir/name) != expected: raise ValueError('R4_MODEL_HASH:'+name)
        expected_dependencies = {'bpe_s06e_r4.py','morphology_s06e_r4.py','s06e_r4bpe.py','S06E-R4BPE-protokol.json',
            's06e_r3.py','context_s06e_r3.py','planner_s06e_r3.py','agreement_s06e_r3.py'}
        if set(self.bundle['dependencies']) != expected_dependencies: raise ValueError('R4_DEPENDENCIES')
        for name,expected in self.bundle['dependencies'].items():
            if digest(ROOT/name) != expected: raise ValueError('R4_SOURCE_HASH:'+name)
        self.bpe = ByteBPE(json.loads((self.model_dir/'bpe.json').read_text(encoding='utf-8')))
        vocab = json.loads((self.model_dir/'vocab.json').read_text(encoding='utf-8'))
        if vocab.get('format') != 'R4_MORPH_BPE_VOCAB_1': raise ValueError('R4_VOCAB_FORMAT')
        self.entries = vocab['entries']; self.ranges = vocab['ranges_half_open']
        if set(self.ranges) != {'special','bpe','root','affix'}: raise ValueError('R4_ID_NAMESPACES')
        cursor = 0; self.lookup = {}; self.surfaces = []
        for name in ['special','bpe','root','affix']:
            start,end = self.ranges[name]
            if type(start) is not int or type(end) is not int or start != cursor or end < start or end > len(self.entries):
                raise ValueError('R4_ID_RANGE_COLLISION')
            for i in range(start,end):
                row = self.entries[i]
                if row['kind'] != name.upper(): raise ValueError('R4_ID_KIND')
                surface = bytes.fromhex(row['surface_hex']); self.surfaces.append(surface)
                if name in {'root','affix'}:
                    text = surface.decode('utf-8')
                    expected = key([row['lexeme_id'],text]) if name == 'root' else key([row['record_id'],row['morpheme_id'],text])
                    if row['key'] != expected or (row['kind'],expected) in self.lookup: raise ValueError('R4_DUPLICATE_MORPH_KEY')
                    self.lookup[row['kind'],expected] = i
                if name == 'bpe' and (row['local_id'] != i-start or surface != self.bpe.pieces[i-start]):
                    raise ValueError('R4_BPE_ID_MAPPING')
            cursor = end
        if cursor != len(self.entries) or self.ranges['special'] != [0,8] or self.ranges['bpe'][1]-8 != len(self.bpe.pieces):
            raise ValueError('R4_VOCAB_SIZE')

    def manifest(self):
        return {'id':VERSION,'bundle_sha256':digest(self.model_dir/'bundle.json'),'policy':self.policy,
            'vocabulary_size':len(self.entries),'id_ranges_half_open':self.ranges,
            'normalization':'NONE','unknown_token':None,'dynamic_id_allocation':False,
            'morphology_base':'S06E-R3 matched','morphology_confidence_calibrated':False,
            'semantic_accuracy_target_percent':92,'fallback_target_percent_max':8,
            'targets_achieved_by_construction':False,'fallback_is_morphological_analysis':False}

    def encode_bytes(self, raw):
        return [8+i for i in self.bpe.encode(raw)]

    def decode_bytes(self, ids):
        if any(type(i) is not int or not 8 <= i < len(self.entries) for i in ids):
            raise ValueError('UNKNOWN_OR_RESERVED_TOKEN_ID')
        return b''.join(self.surfaces[i] for i in ids)

    def decode(self, ids): return self.decode_bytes(ids).decode('utf-8')

    def route_token(self, token, forced=None, policy=None):
        policy = self.policy if policy is None else policy
        if policy not in POLICIES: raise ValueError('UNKNOWN_ROUTING_POLICY')
        raw = token['raw']; a = token.get('context_decision',{}).get('preferred_analysis')
        reason = forced
        if reason is None and not any(c.isalnum() for c in raw): reason = 'STRUCTURAL_OR_SYMBOL'
        if reason is None and not token['analysis'].get('search_complete',False): reason = 'INCOMPLETE_SEARCH'
        if reason is None and a is None: reason = 'NO_ANALYSIS'
        if reason is None and policy == 'selective':
            layers = token.get('decision_layers',{})
            if not all((layers.get(k) or {}).get('model_separated',False) for k in ['lemma_pos','morphology']):
                reason = 'UNRESOLVED_MORPHOLOGY'
        parts = project(a,raw) if reason is None else None
        if reason is None and parts is None: reason = 'UNPROJECTABLE_SURFACE'
        ids = [self.lookup.get((p['kind'],p['key'])) for p in parts] if parts else []
        if reason is None and any(i is None for i in ids): reason = 'MORPH_VOCAB_MISS'
        if reason is None:
            if self.decode(ids) != raw: raise AssertionError('MORPH_ROUNDTRIP')
            return {'route':'MORPH','reason':'MODEL_SEPARATED' if policy == 'selective' else 'CANDIDATE_AVAILABLE',
                'input_ids':ids,'analysis_id':a['analysis_id'],'calibrated_probability':None}
        return {'route':'BPE','reason':reason,'input_ids':self.encode_bytes(raw.encode('utf-8')),
                'analysis_id':None,'calibrated_probability':None}

    def encode_from_analysis(self, output, policy=None):
        """Downstream adapter for validated R3 outputs; never alters a decision."""
        if output.get('tokenizer_version') != 'S06E-UA-Hizalama-R3-v0.1.0': raise ValueError('R4_EXPECTS_R3_OUTPUT')
        text = output['raw']; spans = []; ids = []; cursor = 0; protected = protected_spans(text)
        def append(start,end,item,token_index=None):
            offset = len(ids); ids.extend(item['input_ids'])
            spans.append({'start':start,'end':end,'token_index':token_index,'id_start':offset,'id_end':len(ids),**item})
        for i,t in enumerate(output['tokens']):
            start,end = t['start'],t['end']
            if not cursor <= start <= end <= len(text) or text[start:end] != t['raw']: raise ValueError('INVALID_RAW_SPANS')
            if start > cursor:
                append(cursor,start,{'route':'BPE','reason':'LAYOUT','input_ids':self.encode_bytes(text[cursor:start].encode('utf-8')),'analysis_id':None})
            forced = next((why for lo,hi,why in protected if lo < end and hi > start),None)
            append(start,end,self.route_token(t,forced,policy),i); cursor = end
        if cursor < len(text): append(cursor,len(text),{'route':'BPE','reason':'LAYOUT','input_ids':self.encode_bytes(text[cursor:].encode('utf-8')),'analysis_id':None})
        if self.decode(ids) != text: raise AssertionError('HYBRID_ROUNDTRIP')
        return {'raw':text,'input_ids':ids,'spans':spans,'tokenizer_version':VERSION,
                'policy':policy or self.policy,'lossless':True,'morphology_decisions_changed':False}

    def analyze_sentence(self, text, include_native=False):
        if not isinstance(text,str): raise TypeError('Expected text; use encode_bytes for arbitrary bytes')
        text.encode('utf-8')  # explicit scalar Unicode contract, no replacement characters
        protected = protected_spans(text); regions = []; cursor = 0
        for start,end,reason in protected:
            if cursor < start: regions.append((cursor,start,None))
            regions.append((start,end,reason)); cursor = end
        if cursor < len(text): regions.append((cursor,len(text),None))
        ids = []; spans = []; native = []
        for start,end,reason in regions:
            raw = text[start:end]
            if reason:
                offset = len(ids); encoded = self.encode_bytes(raw.encode('utf-8')); ids.extend(encoded)
                spans.append({'start':start,'end':end,'route':'BPE','reason':reason,'input_ids':encoded,
                    'id_start':offset,'id_end':len(ids),'analysis_id':None,'token_index':None,'morphology_bypassed':True})
            else:
                if self.native is None:
                    from s06e_r3 import make_runtime
                    self.native = make_runtime()
                output = self.native.analyze_sentence(raw); encoded = self.encode_from_analysis(output)
                offset = len(ids); ids.extend(encoded['input_ids'])
                spans.extend({**s,'start':s['start']+start,'end':s['end']+start,
                    'id_start':s['id_start']+offset,'id_end':s['id_end']+offset,'native_segment_start':start} for s in encoded['spans'])
                if include_native: native.append({'start':start,'end':end,'output':output})
        if self.decode(ids) != text: raise AssertionError('LIVE_HYBRID_ROUNDTRIP')
        result = {'tokenizer_version':VERSION,'raw':text,'input_ids':ids,'spans':spans,
            'manifest':self.manifest(),'lossless':True,'fallback_has_semantic_gold_claim':False,
            'protected_regions_are_context_boundaries':True}
        if include_native: result['native_segments'] = native
        return result

    def encode(self, text): return self.analyze_sentence(text)['input_ids']


def make_runtime(policy='selective'): return Tokenizer(policy)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='S06E-R4BPE kayıpsız hibrit tokenizer')
    p.add_argument('text',nargs='?'); p.add_argument('--file',type=Path)
    p.add_argument('--policy',choices=POLICIES,default='selective'); p.add_argument('--output',type=Path)
    p.add_argument('--include-native',action='store_true'); args = p.parse_args()
    if (args.text is None) == (args.file is None): p.error('Metin veya --file verin.')
    text = args.text if args.text is not None else args.file.read_bytes().decode('utf-8')
    out = Tokenizer(args.policy).analyze_sentence(text,args.include_native)
    payload = json.dumps(out,ensure_ascii=False,indent=2)+'\n'
    if args.output: args.output.write_text(payload,encoding='utf-8')
    else: print(payload,end='')
