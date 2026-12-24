"""Narrow unranked-candidate evidence for a nominal example enumeration."""
import json

VERSION='P168-NOMINAL-EXAMPLE-LIST-GUARD-1'
MAX_ITEMS=6


def lower(word):
    return word.translate(str.maketrans({'I':'ı','İ':'i'})).lower()


def patterns(words,index):
    """Observe a short WORD (, WORD)+ ve WORD gibi HEAD span containing target."""
    for start in range(max(0,index-2*MAX_ITEMS),index+1):
        if not words[start].isalpha():continue
        items=[start];j=start+1;commas=0
        while j+1<len(words) and words[j]==',' and words[j+1].isalpha() and lower(words[j+1])!='ve' and len(items)<MAX_ITEMS-1:
            items.append(j+1);commas+=1;j+=2
        if not commas or len(items)<2 or j+3>=len(words):continue
        if lower(words[j])!='ve' or not words[j+1].isalpha() or lower(words[j+2])!='gibi' or not words[j+3].isalpha():continue
        items.append(j+1)
        if index in items:yield items,j+3


def bare_noun(path):
    return len(path)==4 and path[1]=='NOUN' and path[2]==[] and path[3]=='NOUN'


def noun_list_evidence(words,index,provider):
    """No gold or selected neighbors: only complete frozen native candidate sets."""
    cache={}
    def analyses(position):
        raw=words[position]
        if raw not in cache:
            native=provider.candidates(raw)
            keys=sorted({p['key'] for p in native['paths']}) if native['search_complete'] else []
            cache[raw]=(keys,[json.loads(k) for k in keys])
        return cache[raw]
    for items,head in patterns(words,index):
        anchors=[];proof=[];valid=True
        for position in items:
            keys,paths=analyses(position)
            if not paths or not any(bare_noun(p) for p in paths):valid=False;break
            if position!=index and all(bare_noun(p) for p in paths):anchors.append(position)
            proof.append({'index':position,'raw':words[position],'keys':keys})
        if not valid or len(anchors)<2 or len({lower(words[p]) for p in anchors})<2:continue
        keys,paths=analyses(head)
        # A plural nominal head provides more evidence than punctuation alone.
        if not paths or any(p[3]!='NOUN' for p in paths):continue
        if not any(p[1]=='NOUN' and any(e[0]=='NUMBER_PL' for e in p[2]) for p in paths):continue
        return {'version':VERSION,'kind':'NOMINAL_EXAMPLE_ENUMERATION','target_index':index,
                'items':proof,'noun_anchor_indices':anchors,
                'head':{'index':head,'raw':words[head],'keys':keys}}
    return None
