"""Unselected neighbor morphology, with explicit ambiguity and raw boundaries."""
import collections
import json
import zlib
from functools import lru_cache
from boundary_p21 import boundaries
from context_p21 import MORPH_KINDS

VERSION='P22-OBSERVABLE-NEIGHBOR-MORPHOLOGY-1'
DIMENSIONS=131072
STOPS=frozenset({'.',',',';',':','!','?'})


@lru_cache(maxsize=150000)
def path_properties(key):
    root,pos,events,final=json.loads(key); mids=[e[0] for e in events]
    f={'P='+final}
    if final in {'NOUN','PRON','PROPN'}:
        case=next((m for m in reversed(mids) if m.startswith('CASE_')),'CASE_NOM')
        poss=next((m for m in reversed(mids) if m.startswith('POSS_')),'POSS_NONE')
        f.update({case,poss,'NUMBER_PL' if 'NUMBER_PL' in mids else 'NUMBER_SG'})
    if final in {'VERB','PART'}:
        f.update(m for m in mids if m.startswith(('AGR_','TAM_','COP_')))
    if any(m.startswith('PART_') for m in mids): f.add('PARTICIPLE')
    if any(m.startswith('CONV_') for m in mids): f.add('CONVERB')
    if pos=='PRON' and root in {'ben','sen','o','biz','siz','onlar'}:
        f.add('PRON_PERSON='+{'ben':'1SG','sen':'2SG','o':'3SG','biz':'1PL','siz':'2PL','onlar':'3PL'}[root])
    return frozenset(f)


def summarize(output):
    if not output['search_complete']: return ('STATE=INCOMPLETE',)
    keys={p['key'] for p in output['paths']}
    if not keys: return ('STATE=UNKNOWN',)
    counts=collections.Counter(x for key in keys for x in path_properties(key))
    return tuple(sorted(x+('=ALL' if n==len(keys) else '=SOME') for x,n in counts.items()))


def prepare(plan,provider):
    boundary=boundaries(plan); groups=[[] for _ in plan.groups]
    for j,u in enumerate(plan.units):
        if u.group is None: continue
        raw=plan.text[u.start:u.end]
        if u.kind not in MORPH_KINDS: s=('STATE='+u.kind,)
        elif not boundary[j]['allowed']: s=('STATE=BOUNDARY_REFUSED',)
        elif hasattr(provider,'summary'): s=provider.summary(raw)
        else: s=summarize(provider.candidates(raw))
        assert len(groups[u.group])==u.index
        groups[u.group].append(tuple(s))
    return {id(words):tuple(group) for words,group in zip(plan.groups,groups)}


def cues(words,i,summaries):
    result=set(); supported=seen=0
    for direction in (-1,1):
        for distance in range(1,9):
            j=i+direction*distance
            if not 0<=j<len(words) or words[j] in STOPS: break
            s=summaries[j]; known=not all(x.startswith('STATE=') for x in s)
            seen+=1; supported+=known
            label=str(direction*distance) if distance<=2 else ('L3_8' if direction<0 else 'R3_8')
            for tag in s: result.add(label+':'+tag)
    # No observable grammatical evidence => exactly zero score correction.
    if not supported: return (),{'supported':0,'seen':seen}
    return tuple(sorted(result)),{'supported':supported,'seen':seen}


@lru_cache(maxsize=150000)
def target_tags(key):
    root,pos,events,final=json.loads(key)
    roles=[m for m,p in events if m.startswith(('CASE_','POSS_','AGR_','PART_','CONV_'))]
    return tuple(sorted({'P='+final,'RP='+pos+'|P='+final,'ROLE='+'/'.join(roles),
                         *('M='+m for m in roles)}))


def features(observed,key):
    return sorted({zlib.crc32((c+'|'+t).encode('utf8'))%DIMENSIONS for c in observed for t in target_tags(key)})
