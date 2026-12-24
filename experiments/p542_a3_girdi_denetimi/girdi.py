"""A3 çağrısında gözlenebilen bilgiler. Dışarıdan seçim veya etiket almaz."""
from functools import lru_cache
import hashlib
import json
from a23.runtime import Scores
from experiments.p417_baglam_isaretleri_archive.gozlem import SURFACE,CONSENSUS,PAIR,endings,_common,_parse

NAMES=SURFACE+CONSENSUS+PAIR
BIT={s:1<<i for i,s in enumerate(NAMES)}
SURF=sum(BIT[k] for k in SURFACE)
TARGET=sum(BIT[k] for k in CONSENSUS)
PAIR_MASK=sum(BIT[k] for k in PAIR)

def mask(flags):
    return sum(BIT[f] for f in flags)

@lru_cache(maxsize=100000)
def shape(keys):
    if not keys or keys!=tuple(sorted(set(keys))):
        raise ValueError("Kanonik aday sırası")
    parsed=tuple(_parse(k) for k in keys)
    # Aynı son harflerin bütün adaylara aynı puanı vermesi sıralamayı değiştiremez.
    varied=len({(pos,events,last) for _,pos,events,last in parsed})>1
    stamp=hashlib.sha256(json.dumps(keys,ensure_ascii=False).encode()).hexdigest()
    return mask(_common(parsed)),varied,stamp

class Probe:
    def score(self,words,index,keys):
        if not isinstance(words,tuple) or not isinstance(keys,tuple) or not 0<=index<len(words):
            raise ValueError("A3 giriş sözleşmesi")
        common,varied,stamp=shape(keys)
        self.result=(mask(endings(words[index])),common,len(keys),int(varied),stamp)
        zero=(0.0,)*len(keys)
        return Scores(zero,zero,zero)
