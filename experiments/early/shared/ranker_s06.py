"""Candidate-path and observable context features for the final S06 repair fit."""
import bootstrap
from context_ranker import features as parent_features, enc, Ranker
from common import lower, compatible
from r5.relations import HARD

PERSONAL = {'ben':('1','Sing'), 'sen':('2','Sing'), 'biz':('1','Plur'), 'siz':('2','Plur')}


def features(tokens, index, a):
    # VoiceChain remains a public morphology annotation, not an accidental
    # change to the frozen S01 feature key space.
    plain = {**a, 'features':{k:v for k,v in a['features'].items() if k!='VoiceChain'}}
    fs = parent_features(tokens,index,plain)
    f = a['features']; mids = a['morpheme_ids']; pos = a['output_pos']
    path = (pos, f.get('VerbForm','-'), f.get('Mood','-'), f.get('Person','-'),
            f.get('Number','-'), f.get('Person[psor]','-'), f.get('Number[psor]','-'))
    def add(*keys): fs[enc('S06',*keys)] = 1.
    add('PATH',*path)
    add('WORD_PATH',lower(tokens[index]['raw']),*path)
    add('ZERO_COPULA','COP_PRESENT' in mids,pos)
    add('REPEAT_SUPPORT',bool(a.get('construction_support')),pos,f.get('VerbForm','-'))
    for offset in [-3,-2,-1,1,2,3]:
        j = index+offset
        lo,hi = sorted((index,j))
        if j<0 or j>=len(tokens) or any(tokens[k]['raw'] in HARD for k in range(lo,hi+1) if k!=index):
            add('PATH_BOUNDARY',offset,*path)
            continue
        t=tokens[j]; aa=t['analysis']['analyses']; word=lower(t['raw'])
        add('NEIGHBOR_PATH',offset,word,*path)
        add('FINITE_OPTION',offset,any(x['features'].get('VerbForm')=='Fin' for x in aa),*path)
        if abs(offset)==1:
            add('SAME_RAW_NEIGHBOR',offset,word==lower(tokens[index]['raw']),*path)
        persons={PERSONAL[lower(x['lemma'])] for x in aa if x['root_pos']=='PRON'
                 and lower(x['lemma']) in PERSONAL and x['features'].get('Case','Nom')=='Nom'}
        for person,number in sorted(persons):
            add('SUBJECT_PERSON_PATH',offset,person,number,*path)
            add('SUBJECT_AGREEMENT',offset,person==f.get('Person') and number==f.get('Number'),
                'COP_PRESENT' in mids, f.get('Person[psor]','-'))
    return fs


def training_compatible(a, gold):
    """Respect explicitly declared nominal person in TRAIN; evaluation unchanged.

    The legacy matcher only checks person on verbs. A nominal zero-copula
    candidate must also match person when TRAIN actually declares that field.
    Pronouns retain their inherited person/possessor conventions.
    """
    if not compatible(a,gold): return False
    if a['output_pos'] in {'NOUN','ADJ','ADV','PROPN'} and 'Person' in gold.get('feats',{}):
        return a['features'].get('Person','3') == gold['feats']['Person']
    return True


class S06Ranker(Ranker):
    def raw_token(self,tokens,i):
        return {a['analysis_id']:sum(self.weights.get(k,0.)*v for k,v in features(tokens,i,a).items())
                for a in tokens[i]['analysis']['analyses']}
    def token(self,tokens,i):
        scores=self.raw_token(tokens,i)
        return {k:v-max(scores.values()) for k,v in scores.items()} if scores else scores
