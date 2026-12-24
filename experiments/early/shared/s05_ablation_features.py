"""Matched S05e ablation. Features use observations and candidate sets only."""
import json
import bootstrap
from bootstrap import ROOT
from common import lower
from context_ranker import features as original_features, enc
from s05six_features import features as six_features, Segmenter
from r5.relations import HARD

ARMS = ('r', 'u', 'c', 'cu', 'cua')
PERSONAL = {'ben': ('1','Sing'), 'sen': ('2','Sing'), 'biz': ('1','Plur'),
            'siz': ('2','Plur'), 'o': ('3','Sing'), 'onlar': ('3','Plur')}

def agreement_sources(a):
    """Possible NOM subject or GEN possessor; never treat all genitives as first person."""
    f = a['features']; pos = a['output_pos']; lemma = lower(a['lemma'])
    if pos == 'PRON' and lemma in PERSONAL and f.get('VerbForm') != 'Fin' and 'Person[psor]' not in f:
        person, number = PERSONAL[lemma]
        # The analyzer defaults lexical biz/siz to Number=Sing when no plural
        # suffix is present. Lexical plurality must survive that default.
        number = 'Plur' if f.get('Number') == 'Plur' else number
    elif pos in {'NOUN', 'PROPN'} and f.get('Case') == 'Gen' and f.get('VerbForm') != 'Fin':
        person, number = '3', f.get('Number', 'Sing')
    else:
        return ()
    case = f.get('Case', 'Nom')
    if case == 'Nom' and pos == 'PRON': return (('subject', person, number),)
    if case == 'Gen': return (('possessor', person, number),)
    return ()

def agreement_features(tokens, index, a):
    f = a['features']; mids = a['morpheme_ids']
    finite = f.get('VerbForm') == 'Fin' or any(m.startswith('COP_') for m in mids)
    path = (a['output_pos'], f.get('VerbForm','-'), f.get('Case','-'),
            finite, f.get('Person','-'), f.get('Number','-'),
            f.get('Person[psor]','-'), f.get('Number[psor]','-'))
    result = {}
    for direction in (-1, 1):
        for distance in range(1, 13):
            j = index + direction * distance
            if not 0 <= j < len(tokens) or tokens[j]['raw'] in HARD or tokens[j]['raw'] == ',': break
            options = sorted({s for x in tokens[j]['analysis']['analyses'] for s in agreement_sources(x)})
            bucket = 1 if distance == 1 else (3 if distance <= 3 else 12)
            for role, person, number in options:
                target_person = f.get('Person') if role == 'subject' and finite else (
                    f.get('Person[psor]') if role == 'possessor' else None)
                target_number = f.get('Number') if role == 'subject' and finite else (
                    f.get('Number[psor]') if role == 'possessor' else None)
                person_match = 'absent' if target_person is None else str(target_person == person)
                number_match = 'absent' if target_number is None else str(target_number == number)
                result[enc('S05ablation','AGREEMENT',role,direction,bucket,person,number,
                           person_match,number_match,len(options)>1,*path)] = 1.
                result[enc('S05ablation','AGREEMENT_SHARED',role,direction,bucket,
                           person_match,number_match,finite,a['output_pos'])] = 1.
    return result

def features(tokens, index, a, arm, segmenter=None):
    if arm not in ARMS: raise ValueError(arm)
    plain = {**a, 'features': {k:v for k,v in a['features'].items() if k != 'VoiceChain'}}
    fs = original_features(tokens,index,plain)
    if arm in {'c','cu','cua'}:
        fs = six_features(tokens,index,a,'b')
        # Keep observable person/path context, but reserve explicit subject
        # equality features for the agreement stage. No b-model weights reused.
        fs = {k:v for k,v in fs.items() if not k.startswith('["S06","SUBJECT_')}
    if arm in {'u','cu','cua'}:
        fs.update(six_features(tokens,index,a,'e',segmenter))
    if arm == 'cua': fs.update(agreement_features(tokens,index,a))
    return fs

class AblationRanker:
    def __init__(self, arm):
        self.arm = arm
        self.model = json.loads((ROOT/f'models/s05-ablation/{arm}-ranker.json').read_text(encoding='utf-8'))
        self.weights = self.model['weights']
        self.segmenter = Segmenter('e') if arm in {'u','cu','cua'} else None
        self._tokens = None; self._cache = {}

    def token(self, tokens, i):
        if self._tokens is not tokens: self._tokens = tokens; self._cache = {}
        if i not in self._cache:
            scores = {a['analysis_id']: sum(self.weights.get(k,0.)*v for k,v in
                       features(tokens,i,a,self.arm,self.segmenter).items()) for a in tokens[i]['analysis']['analyses']}
            peak = max(scores.values(),default=0.)
            self._cache[i] = {k:v-peak for k,v in scores.items()}
        return self._cache[i]
