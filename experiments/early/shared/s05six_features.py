"""Observable features for the six S05 experiments; no reference access at inference."""
import json, sys
from functools import lru_cache
import bootstrap
from bootstrap import ROOT
from common import lower
from context_ranker import features as original_features, enc
from ranker_s06 import features as path_features
from r5.relations import HARD


def realized_parts(a):
    """Conservative normalized-surface projection; abstain on rewritten suffixes.

    Zero morphemes stay in the analysis path, not in character boundaries.
    Some Turkish alternations change prior suffixes: do not invent their spans.
    """
    rest = lower(a['surface']); tail = []
    for step in reversed(a.get('realization_trace', [])):
        suffix = lower(step['suffix'])
        if suffix:
            if not rest.endswith(suffix): return None
            rest = rest[:-len(suffix)]; tail.append(suffix)
    parts = [rest] + list(reversed(tail))
    return parts if rest and ''.join(parts) == lower(a['surface']) else None


def boundaries(parts):
    cursor=0; result=set()
    for p in parts[:-1]: cursor+=len(p); result.add(cursor)
    return result


class Segmenter:
    def __init__(self, method):
        sys.path.insert(0, str(ROOT/'.deps-s05six'))
        self.method=method
        if method=='d':
            import morfessor
            io=morfessor.MorfessorIO()
            # Text segmentations, no untrusted pickle deserialization.
            self.model=morfessor.BaselineModel()
            self.model.load_segmentations(io.read_segmentation_file(str(ROOT/'models/s05six/morfessor.seg')))
        elif method=='e':
            import sentencepiece as spm
            self.model=spm.SentencePieceProcessor(model_file=str(ROOT/'models/s05six/unigram.model'))
        else: raise ValueError(method)

    @lru_cache(maxsize=50000)
    def split(self, word):
        word=lower(word)
        if not word: return ()
        if self.method=='d': parts=tuple(self.model.viterbi_segment(word)[0])
        else:
            result=self.model.encode_as_immutable_proto(word)
            parts=tuple(piece.surface for piece in result.pieces)
        assert ''.join(parts)==word, ('SUBWORD_RECONSTRUCTION', self.method, word, parts)
        return parts


def features(tokens, index, a, method, segmenter=None):
    plain={**a,'features':{k:v for k,v in a['features'].items() if k!='VoiceChain'}}
    fs=path_features(tokens,index,a) if method in {'b','c'} else original_features(tokens,index,plain)
    pos=a['output_pos']; f=a['features']; mids=a['morpheme_ids']
    if method in {'b','c'}:
        # Longer observable context without using chosen neighbor analyses.
        path=(pos, f.get('VerbForm','-'),f.get('Case','-'),f.get('Person','-'),
              f.get('Number','-'),f.get('Person[psor]','-'))
        def add(*keys): fs[enc('S05six',*keys)]=1.
        for direction in [-1,1]:
            for distance in range(1,13):
                j=index+direction*distance
                if not 0<=j<len(tokens) or tokens[j]['raw'] in HARD or tokens[j]['raw']==',': break
                bucket=1 if distance==1 else (3 if distance<=3 else 12)
                aa=tokens[j]['analysis']['analyses']
                for g in {tuple((k,x['features'].get(k,'-')) for k in ('Case','VerbForm','Person','Number'))
                          for x in aa if x['root_pos'] in {'PRON','VERB'}}:
                    add('CLAUSE_OPTION',direction,bucket,g,*path)
        add('FULL_MORPHEMES',a['root_pos'],*mids)
        return fs
    assert segmenter is not None
    parts=segmenter.split(tokens[index]['raw']); bs=boundaries(parts)
    projected=realized_parts(a)
    def add(*keys,value=1.): fs[enc('S05six',method,*keys)]=value
    add('PIECE_COUNT',pos,value=min(len(parts),10)/10.)
    for p in parts: add('PIECE',p,pos)
    if parts:
        add('LAST_PIECE_PATH',parts[-1],pos,*mids[-2:])
        add('FIRST_PIECE_LEMMA',parts[0],lower(a['lemma']),pos)
    valid=projected is not None and ''.join(projected)==lower(tokens[index]['raw'])
    add('PROJECTABLE',valid,pos)
    if valid:
        ab=boundaries(projected)
        add('BOUNDARY_MATCH',pos,value=len(ab&bs)/max(1,len(ab|bs)))
        add('MORPH_ONLY_BOUNDARY',pos,value=len(ab-bs)/max(1,len(ab)))
        add('SUBWORD_ONLY_BOUNDARY',pos,value=len(bs-ab)/max(1,len(bs)))
        add('EXACT_BOUNDARIES',ab==bs,pos,f.get('VerbForm','-'))
    for offset in [-1,1]:
        j=index+offset
        if 0<=j<len(tokens) and tokens[j]['raw'] not in HARD:
            for p in segmenter.split(tokens[j]['raw']):add('NEIGHBOR_PIECE',offset,p,pos,f.get('VerbForm','-'))
    return fs


class ExperimentalRanker:
    def __init__(self,method):
        self.method=method
        self.model=json.loads((ROOT/f'models/s05six/{method}-ranker.json').read_text(encoding='utf-8'))
        self.weights=self.model['weights']
        self.segmenter=Segmenter(method) if method in {'d','e'} else None
        self._tokens=None; self._cache={}

    def token(self,tokens,i):
        # Retain the object itself so Python object-id reuse cannot poison cache.
        if self._tokens is not tokens:self._tokens=tokens;self._cache={}
        if i not in self._cache:
            values={a['analysis_id']:sum(self.weights.get(k,0.)*v for k,v in
                    features(tokens,i,a,self.method,self.segmenter).items()) for a in tokens[i]['analysis']['analyses']}
            peak=max(values.values(),default=0.)
            self._cache[i]={k:v-peak for k,v in values.items()}
        return self._cache[i]


class PooledRanker:
    def __init__(self, baseline):
        self.experts=[baseline]+[ExperimentalRanker(m) for m in 'bcde']
        self.model={'version':'S05f-equal-local-logarithmic-pool','members':['S05','b','c','d','e']}

    def token(self,tokens,i):
        rows=[e.token(tokens,i) for e in self.experts]
        values={k:sum(row[k] for row in rows)/len(rows) for k in rows[0]}
        peak=max(values.values(),default=0.)
        return {k:v-peak for k,v in values.items()}
