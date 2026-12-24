"""TRAIN-only sparse conditional candidate scores, with raw local context.

Never consumes chosen neighbor analyses, reference tags or gold at inference.
Every score is attached to one existing analysis ID; no candidate is added.
"""
import json,math
from collections import Counter
from common import lower
from r5.relations import HARD

def enc(*x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def canonical(a):
    return enc(lower(a['lemma']),a['root_pos'],a['output_pos'],a['features'],a['morpheme_ids'])

def features(tokens,index,a):
    raw=tokens[index]['raw'];word=lower(raw);lemma=lower(a['lemma']);pos=a['output_pos'];f=a['features']
    morph=enc(pos,f.get('Case','Nom' if pos in {'NOUN','PROPN','PRON'} else '-'),f.get('VerbForm','-'),f.get('Person[psor]','-'))
    fs={}
    def add(*x,value=1.):fs[enc(*x)]=value
    add('POS',pos);add('LEMMA_POS',lemma,pos);add('ROOT_OUTPUT',a['root_pos'],pos)
    add('WORD_CHOICE',word,lemma,pos);add('MORPH',morph)
    add('COST',pos,value=float(a['cost']))
    add('CAP',raw[:1].isupper(),pos);add('WHOLE',word==lemma,pos)
    for k,v in sorted(f.items()):add('FEAT',pos,k,v)
    for n in [2,3,4]:
        if len(word)>=n:add('SUFFIX',word[-n:],pos)
    for mid in a['morpheme_ids']:add('MID',pos,mid)
    if a['morpheme_ids']:add('LAST_MIDS',pos,*a['morpheme_ids'][-2:])
    for offset in [-2,-1,1,2]:
        j=index+offset;lo,hi=sorted([index,j])
        # Hard punctuation is an observable boundary. No cross-sentence features.
        blocked=j<0 or j>=len(tokens) or any(tokens[k]['raw'] in HARD for k in range(max(0,lo),min(len(tokens),hi+1)) if k!=index)
        if blocked:
            add('BOUNDARY',offset,pos);continue
        neighbor=tokens[j];w=lower(neighbor['raw']);aa=neighbor['analysis']['analyses']
        add('NEIGHBOR_WORD_POS',offset,w,pos);add('NEIGHBOR_WORD_LEMMA',offset,w,lemma,pos)
        add('NEIGHBOR_WORD_MORPH',offset,w,morph)
        for p in sorted({x['output_pos'] for x in aa}):add('NEIGHBOR_POSSIBLE_POS',offset,p,pos)
        if abs(offset)==1:
            for root in sorted({lower(x['lemma']) for x in aa}):add('POSSIBLE_LEMMA_PAIR',offset,root,lemma,pos)
            for x in aa:
                for k in ['Case','Person','Number','Person[psor]','VerbForm']:
                    if k in x['features']:add('NEIGHBOR_POSSIBLE_FEAT',offset,k,x['features'][k],morph)
    return fs

class Ranker:
    def __init__(self,model):self.model=model;self.weights=model['weights']
    def token(self,tokens,i):
        scores={a['analysis_id']:sum(self.weights.get(k,0.)*v for k,v in features(tokens,i,a).items()) for a in tokens[i]['analysis']['analyses']}
        if scores:
            peak=max(scores.values());scores={k:v-peak for k,v in scores.items()}
        return scores
