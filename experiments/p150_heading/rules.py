"""Pure functions: exact paths and bounded headline score changes. No models."""
import json

BLEND = 0.5  # Fixed before running; no search on DEV or diagnostic outcomes.


def tr_lower(text):
    return text.translate(str.maketrans({'I':'ı','İ':'i'})).lower()


def key(root, pos, events=(), final=None):
    return json.dumps([root,pos,list(events),final or pos],ensure_ascii=False,separators=(',',':'))


def exact_match(candidate, expected_keys):
    parsed=json.loads(candidate)
    return any(parsed==json.loads(expected) for expected in expected_keys)


def minimal_pair(left, right, mode):
    a,b=json.loads(left),json.loads(right)
    if a==b:return True
    if mode=='case_possessive':
        return (a[0]==b[0] and a[1]==b[1] and a[3]==b[3]
                and bool(a[2]) and bool(b[2]) and a[2][:-1]==b[2][:-1]
                and {tuple(a[2][-1]),tuple(b[2][-1])}=={('CASE_ACC','-'),('POSS_3_SING','-')})
    if mode=='bare_adj_propn':
        # Explicit exception: lexical root POS differs, but neither path derives.
        return (a[0]==b[0] and not a[2] and not b[2]
                and a[1]==a[3] and b[1]==b[3] and {a[1],b[1]}=={'ADJ','PROPN'})
    return False


def headline_end(words):
    end=next((i for i,w in enumerate(words) if w in (':','.','!','?',';','…')),len(words))
    prefix=words[:end]
    if len(prefix)<3 or not all(w.isalpha() and w.isupper() for w in prefix):
        return None
    return end


def in_scope(words,index):
    end=headline_end(words)
    return end is not None and 0<=index<end


def paired_indices(words,index,keys):
    if not in_scope(words,index):return ()
    wanted={key(tr_lower(words[index]),'ADJ'),key(tr_lower(words[index]),'PROPN')}
    indices=tuple(i for i,k in enumerate(keys) if k in wanted)
    return indices if len(indices)==2 else ()


def mixed_vectors(keys, original, neutral, pair):
    """Only the exact bare pair can change; a third winner cancels the change."""
    if len(pair)!=2:return original
    winner=lambda totals:min(range(len(keys)),key=lambda i:(-totals[i],keys[i]))
    if winner(original[0]) not in pair:return original
    result=[list(vector) for vector in original]
    for channel in range(3):
        for i in pair:
            result[channel][i]+=BLEND*(neutral[channel][i]-original[channel][i])
    if winner(result[0]) not in pair:return original
    return tuple(tuple(v) for v in result)


def structural_checks():
    acc=key('kilise','NOUN',[['NUMBER_PL','-'],['CASE_ACC','-']])
    poss=key('kilise','NOUN',[['NUMBER_PL','-'],['POSS_3_SING','-']])
    derived=key('kilise','NOUN',[['MAKE','VERB'],['PART_AOR','NOUN'],['CASE_ACC','-']])
    assert exact_match(acc,[acc]) and not exact_match(derived,[acc])
    assert minimal_pair(acc,poss,'case_possessive')
    assert not minimal_pair(acc,derived,'case_possessive')
    assert not minimal_pair(acc,key('başka','NOUN',[['NUMBER_PL','-'],['POSS_3_SING','-']]),'case_possessive')
    assert not minimal_pair(acc,key('kilise','ADJ',[['NUMBER_PL','-'],['POSS_3_SING','-']],'NOUN'),'case_possessive')
    adj,proper=key('özgür','ADJ'),key('özgür','PROPN')
    assert minimal_pair(adj,proper,'bare_adj_propn')
    assert not minimal_pair(adj,key('özgür','ADJ',[['ZERO_NOUN','NOUN']],'NOUN'),'bare_adj_propn')
    assert headline_end(('BU','ZORUNLU','BİR','KURAL','.'))==4
    assert headline_end(('ÖZGÜR','bugün','geldi','.')) is None
    assert headline_end(('ZORUNLU',)) is None
    assert headline_end(('"','ZORUNLU','BİR','KURAL','"')) is None
    assert in_scope(('AMERİKA','ZORUNLU','MARKA',':','Ayrıntı'),1)
    assert not in_scope(('AMERİKA','ZORUNLU','MARKA',':','Ayrıntı'),4)
    assert tr_lower('BİR IŞIK')=='bir ışık'
    keys=(adj,proper,'third');original=((4.,6.,0.),(2.,3.,0.),(2.,3.,0.))
    neutral=((8.,2.,99.),(4.,1.,99.),(4.,1.,99.))
    changed=mixed_vectors(keys,original,neutral,(0,1))
    assert changed[0]==(6.,4.,0.) and all(v[2]==0 for v in changed)
    assert mixed_vectors(keys,original,((-10.,-10.,0.),)*3,(0,1))==original
    return {'passed':True,'scope':'PURE_FUNCTIONS_NO_MODEL_OR_EXPERIMENT'}
