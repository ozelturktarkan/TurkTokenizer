"""Observed neighbor character endings, never a new morphological analysis."""
import json
import zlib
from functools import lru_cache
from r5.lexicon import lower

VERSION='P26-OBSERVED-NEIGHBOR-ENDINGS-1'
DIMENSIONS=262144
STOPS=frozenset({',',';',':','.','!','?'})


@lru_cache(maxsize=30000)
def observations(words,index):
    cues=[]
    for direction in [-1,1]:
        for distance in [1,2,3]:
            j=index+direction*distance
            if not 0<=j<len(words) or words[j] in STOPS:break
            raw=lower(words[j])
            if not raw.isalpha():continue
            for size in [2,3,4]:
                if len(raw)>size:cues.append(f'N{direction*distance}:E{size}={raw[-size:]}')
    return tuple(cues)


@lru_cache(maxsize=150000)
def targets(key):
    root,rp,events,final=json.loads(key)
    roles='/'.join(m+':'+p for m,p in events if m.startswith(('CASE_','POSS_','AGR_','PART_','CONV_','COP_')))
    return ('P='+final,'RP_P='+rp+':'+final,'R_P='+root+':'+final,'ROLE='+final+'/'+roles)


@lru_cache(maxsize=300000)
def index_of(feature):
    return zlib.crc32(feature.encode('utf8'))%DIMENSIONS


def features(words,index,key):
    return sorted({index_of(cue+'|'+target) for cue in observations(tuple(words),index) for target in targets(key)})
