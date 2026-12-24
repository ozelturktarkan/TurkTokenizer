"""Observable candidate inventories, never selected/gold neighboring analyses.

These are soft features. ANY and ALL are separate; multiplicity of physical
realizations cannot turn uncertainty into a vote. Punctuation blocks relations.
"""
import json
from functools import lru_cache
from path_ranker_p12 import features as base_features, DIMENSIONS as BASE_DIMENSIONS
import zlib

VERSION='P13-CANDIDATE-CONTEXT-1'
DIMENSIONS=2*BASE_DIMENSIONS
BARRIERS=frozenset(['.',',',';',':','!','?','(',')','[',']','{','}'])
NOMINAL=frozenset(['NOUN','PROPN','PRON','ADJ','NUM'])


@lru_cache(maxsize=200000)
def roles(key):
    root,rp,events,fp=json.loads(key)
    out={'RP='+rp,'FP='+fp}
    mids={m for m,p in events}
    cases=sorted(m for m in mids if m.startswith('CASE_'))
    poss=sorted(m for m in mids if m.startswith('POSS_'))
    if fp in NOMINAL:
        out.update(cases or ['CASE_NOM']);out.update(poss or ['POSS_NONE'])
    if fp=='VERB':
        out.add('PREDICATE')
        out.update(m for m in mids if m.startswith('AGR_'))
    if rp=='PRON':
        person={'ben':'1_SING','sen':'2_SING','o':'3_SING','biz':'1_PLUR','siz':'2_PLUR','onlar':'3_PLUR'}.get(root)
        if person:out.add('PRON_PERSON='+person)
    out.update(m for m in mids if m.startswith(('PART_','VN_','INF_')))
    return frozenset(out)


@lru_cache(maxsize=150000)
def inventory(keys,complete):
    if not complete:return ('INCOMPLETE',)
    if not keys:return ('NO_PATH',)
    rr=[roles(k) for k in keys];any_roles=set().union(*rr);all_roles=set(rr[0]).intersection(*rr[1:])
    return tuple(sorted(['ANY:'+r for r in any_roles]+['ALL:'+r for r in all_roles]))


def sentence_context(words,lookup):
    result=[]
    for raw in words:
        if raw in BARRIERS or not any(c.isalnum() for c in raw):result.append(('BOUNDARY',));continue
        c=lookup(raw)
        if c is None:result.append(('NO_PATH',));continue
        keys=tuple(sorted({p['key'] for p in c['paths']}))
        result.append(inventory(keys,c['search_complete']))
    return tuple(result)


def feature_names(words,i,path,context):
    if context is None or len(context)!=len(words):raise ValueError('P13_CONTEXT_REQUIRED')
    root,rp,events,fp=json.loads(path['key'])
    target=['FP='+fp,'RP='+rp]
    # Keep the ordered local function, but not a lexicalized root cross product.
    target += sorted(r for r in roles(path['key']) if r.startswith(('CASE_','POSS_','AGR_')))
    for off in (-2,-1,1,2):
        j=i+off
        if not 0<=j<len(words):continue
        if any(words[k] in BARRIERS for k in range(min(i,j),max(i,j)+1) if k!=i):continue
        for clue in context[j]:
            for t in target:yield 'CTX'+str(off)+'='+clue+'|'+t
    # Pronoun/person compatibility is a learned feature, not a forced reading.
    own=roles(path['key'])
    for side in (-1,1):
        for dist in range(1,7):
            j=i+side*dist
            if not 0<=j<len(words) or words[j] in BARRIERS:break
            found=[r for r in context[j] if 'PRON_PERSON=' in r]
            if not found:continue
            for clue in found:
                for t in own:
                    if t.startswith(('POSS_','AGR_')):
                        yield 'PERSON_NEAR'+str(side)+'='+clue+'|'+t
            break


def features(words,i,path,context=None):
    old=base_features(words,i,path)
    extra={BASE_DIMENSIONS+zlib.crc32(s.encode('utf8'))%BASE_DIMENSIONS for s in feature_names(words,i,path,context)}
    return old+sorted(extra)
