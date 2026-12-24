"""Label-free, conditional full-path evidence; never changes a score or path.

G1 is deliberately small: one left anchor, target, one right finite predicate,
and optionally unambiguously lexical adverbs. All clause content is accounted
for. This is a hypothesis about formal roles, not semantic/valency certainty.
"""
import json
from itertools import product

VERSION = 'P169-TWO-SIDED-POSS-ACC-EVIDENCE-G1'
PERSON = {'ben':'1_SING','sen':'2_SING','biz':'1_PLUR','siz':'2_PLUR',
          'o':'3_SING','onlar':'3_PLUR'}
END = frozenset(('.', '!', '?', ';'))
TENSE = frozenset(('TAM_PAST','TAM_EVID','TAM_AOR','TAM_PROG','TAM_PROG2','TAM_FUT'))


def parse(key):
    p = json.loads(key)
    if not (isinstance(p,list) and len(p)==4 and isinstance(p[0],str) and
            isinstance(p[1],str) and isinstance(p[3],str) and isinstance(p[2],list) and
            all(isinstance(e,list) and len(e)==2 and all(isinstance(x,str) for x in e) for e in p[2])):
        raise ValueError('P169_BAD_CANONICAL_KEY')
    return p


def pairs(keys):
    """Identical root/POS/prefix; only terminal POSS_3_SING vs CASE_ACC differs.

    Do not flatten inflection groups, infer missing candidates or confuse
    POSS+CASE_ACC with the competing bare CASE_ACC path.
    """
    groups = {}
    for key in sorted(set(keys)):
        root,rp,events,fp = parse(key)
        if rp!='NOUN' or fp!='NOUN' or not events:continue
        prefix,last = events[:-1],events[-1]
        if prefix not in ([],[['NUMBER_PL','-']]):continue
        if last not in (['POSS_3_SING','-'],['CASE_ACC','-']):continue
        g = groups.setdefault((root,json.dumps(prefix)),{})
        g[last[0]] = key
    return [{'poss':g['POSS_3_SING'],'acc':g['CASE_ACC']} for _,g in sorted(groups.items())
            if set(g)=={'POSS_3_SING','CASE_ACC'}]


def anchor(key):
    root,rp,events,fp = parse(key)
    if rp==fp=='PRON' and events==[] and root in PERSON and PERSON[root][0] in '12':
        return 'SUBJECT',PERSON[root]
    if rp==fp and rp in ('NOUN','PROPN','PRON') and events and events[-1]==['CASE_GEN','-']:
        if events[:-1] not in ([],[['NUMBER_PL','-']]):return None
        person = PERSON.get(root) if rp=='PRON' else '3_SING'
        if person:return 'OWNER',person
    return None


def predicate(key):
    root,rp,events,fp = parse(key)
    if rp!='VERB' or fp!='VERB' or any(t!='-' for _,t in events):return None
    ids = [e for e,_ in events]
    if ids and ids[0]=='NEG':ids=ids[1:]
    if len(ids)!=2 or ids[0] not in TENSE or not ids[1].startswith('AGR_'):return None
    person = ids[1][4:]
    if person not in PERSON.values():return None
    return root,person


def adverb(key):
    _,rp,events,fp = parse(key)
    return rp==fp=='ADV' and events==[]


def inspect(words,index,context_keys,complete=None):
    """Accept ONLY raw words and complete unselected canonical inventories.

    No label, document ID, chosen-neighbor analysis, model score or frequency
    enters this function. Every witness binds each participating token to ONE
    full canonical path. Witnesses are conditional on the explicit G1 scope.
    """
    if not 0<=index<len(words) or len(words)!=len(context_keys):raise ValueError('P169_CONTEXT_SHAPE')
    complete = [True]*len(words) if complete is None else complete
    if len(complete)!=len(words):raise ValueError('P169_COMPLETE_SHAPE')
    inventories = [tuple(sorted(set(ks))) for ks in context_keys]
    targets = pairs(inventories[index])
    result = {'version':VERSION,'status':'ABSTAIN','reason':None,'pairs':[],
              'predicted_key':None,'changes_scores':False,'scope':'CONDITIONAL_G1_NOT_GENERAL_SYNTAX'}
    if not targets:result['reason']='NO_NARROW_TARGET_PAIR';return result
    lo=index
    while lo>0 and words[lo-1] not in END:lo-=1
    hi=index+1
    while hi<len(words) and words[hi] not in END:hi+=1
    positions=list(range(lo,hi))
    def abstain(reason):
        result['reason']=reason
        result['pairs']=[{**p,'preference':None,'witnesses':[]} for p in targets]
        return result
    if len(positions)>12:return abstain('CLAUSE_LENGTH')
    if any(not w.replace("'",'').replace('’','').isalpha() for w in words[lo:hi]):return abstain('PUNCTUATION_OR_UNSUPPORTED_TOKEN')
    if any(not complete[j] or not inventories[j] or len(inventories[j])>48 for j in positions):return abstain('INCOMPLETE_OR_BOUNDED_CONTEXT')
    # A candidate with an unsupported reading prevents treating that word as a
    # sure lexical adverb. Such alternatives are never silently thrown away.
    structural=[j for j in positions if j==index or not all(adverb(k) for k in inventories[j])]
    if len(structural)!=3 or structural[1]!=index:return abstain('NOT_ANCHOR_TARGET_PREDICATE')
    left,_,right=structural
    if index-left>4 or right-index>8:return abstain('ANCHOR_DISTANCE')
    aa=[anchor(k) for k in inventories[left]]
    pp=[predicate(k) for k in inventories[right]]
    if any(x is None for x in aa):return abstain('ANCHOR_HAS_UNSUPPORTED_READING')
    if any(x is None for x in pp):return abstain('PREDICATE_HAS_UNSUPPORTED_READING')
    result['clause_indices']=[lo,hi]
    result['neutral_adverbs']=[{'index':j,'keys':list(inventories[j])} for j in positions if j not in structural]
    for pair in targets:
        outcomes=[];witnesses=[]
        plural = ['NUMBER_PL','-'] in parse(pair['poss'])[2]
        # Bound of 48x48 already checked; do not truncate enumerated plans.
        for (ak,a),(pk,p) in product(zip(inventories[left],aa),zip(inventories[right],pp)):
            kind,person=a;_,agr=p
            winner=None;edges=[]
            if kind=='OWNER' and person.startswith('3_') and (agr=='3_SING' or (plural and agr=='3_PLUR')):
                winner=pair['poss']
                edges=['GEN_OWNER_TO_SAME_PATH_POSS_3','NOMINAL_HEAD_TO_THIRD_PERSON_PREDICATE']
            elif kind=='SUBJECT' and person==agr:
                winner=pair['acc']
                edges=['OVERT_NOM_PRONOUN_TO_MATCHING_PREDICATE','TARGET_ACC_AS_OBJECT_IN_SAME_SMALL_CLAUSE']
            outcomes.append(winner)
            witnesses.append({'anchor_index':left,'anchor_key':ak,'target_index':index,
                'target_key':winner,'predicate_index':right,'predicate_key':pk,'edges':edges,
                'lexical_verb_valency_verified':False})
        unique=set(outcomes)
        preference=next(iter(unique)) if len(unique)==1 and None not in unique else None
        result['pairs'].append({**pair,'preference':preference,'witnesses':witnesses,
            'all_anchor_predicate_combinations_agree':preference is not None})
    preferences={p['preference'] for p in result['pairs'] if p['preference']}
    # Pair evidence can be recorded even if another root/path competes. A
    # diagnostic whole-target prediction additionally requires exactly 2 paths.
    if len(preferences)==1:
        result['status']='PAIR_EVIDENCE';result['reason']='FULL_PATH_CONDITIONAL_SUPPORT'
        if len(inventories[index])==2 and len(targets)==1:
            result['predicted_key']=next(iter(preferences))
    else:result['reason']='CONFLICT_OR_MISSING_TWO_SIDED_SUPPORT'
    return result
