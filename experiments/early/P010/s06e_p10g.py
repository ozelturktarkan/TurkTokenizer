"""P10 candidate/scorer/IDs with a jointly refit stability-aware risk gate."""
import argparse
import json

from s06e_p10 import Tokenizer as P10
from s06e_p9 import Tokenizer as P9
from candidates_p9 import encodable as old_encodable
from consensus_p10g import Gate,stability

VERSION='S06E-P10G-Stability-Experimental-v0.1.0'


class StableRanker:
    def __init__(self,base,previous):
        self.base=base;self.previous=previous;self.meta=base.meta;self.cache={}

    def choose(self,words,i,paths,codec=None):
        new=self.base.choose(words,i,paths,codec=codec)
        if new is None:return None
        raw=words[i]
        if raw not in self.cache:self.cache[raw]=self.previous.analyzer.candidates(raw)
        c=self.cache[raw];old=self.previous.ranker.choose(words,i,c['paths'],codec=self.previous.codec)
        admission=self.previous.gate.decide(raw,old,c['search_complete'],bool(old) and old_encodable(old['path'],self.previous.codec))
        return {**new,'selector_stability':stability(new,old,admission)}


class Tokenizer(P10):
    def __init__(self):
        super().__init__()
        self.previous=P9();self.ranker=StableRanker(self.ranker,self.previous);self.gate=Gate()

    def analyze_sentence(self,text):
        out=super().analyze_sentence(text);out['tokenizer_version']=VERSION;return out


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('text');p.add_argument('--compact',action='store_true');a=p.parse_args()
    print(json.dumps(Tokenizer().analyze_sentence(a.text),ensure_ascii=False,indent=None if a.compact else 2))
