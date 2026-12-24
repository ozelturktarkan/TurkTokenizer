"""Experimental P10 tokenizer with a CALIB-selected conservative gate."""
import argparse
import json
from s06e_p10 import Tokenizer as BaseTokenizer
from confidence_p10m import Gate

VERSION='S06E-P10M-Experimental-v0.1.0'


class Tokenizer(BaseTokenizer):
    def __init__(self):
        super().__init__();self.gate=Gate();self.previous=None
        if self.gate.policy['selected_model']=='P10G':
            from s06e_p9 import Tokenizer as PreviousTokenizer
            from s06e_p10g import StableRanker
            self.previous=PreviousTokenizer();self.ranker=StableRanker(self.ranker,self.previous)

    def analyze_sentence(self,text):
        out=super().analyze_sentence(text);out['tokenizer_version']=VERSION;return out


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('text');p.add_argument('--compact',action='store_true');a=p.parse_args()
    print(json.dumps(Tokenizer().analyze_sentence(a.text),ensure_ascii=False,indent=None if a.compact else 2))
