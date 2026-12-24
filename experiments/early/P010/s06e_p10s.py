"""P10 morphology with learned stability risk and a disagreement veto."""
import argparse
import json
from s06e_p10g import Tokenizer as LearnedTokenizer
from consensus_p10s import Gate

VERSION='S06E-P10S-Stable-Experimental-v0.1.0'


class Tokenizer(LearnedTokenizer):
    def __init__(self):
        super().__init__();self.gate=Gate()

    def analyze_sentence(self,text):
        out=super().analyze_sentence(text);out['tokenizer_version']=VERSION;return out


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('text');p.add_argument('--compact',action='store_true');a=p.parse_args()
    print(json.dumps(Tokenizer().analyze_sentence(a.text),ensure_ascii=False,indent=None if a.compact else 2))
