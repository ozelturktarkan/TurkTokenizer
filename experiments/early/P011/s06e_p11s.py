"""P11 selector and learned gate with a separate conservative name veto."""
from s06e_p11 import Tokenizer as BaseTokenizer
from name_safety_p11s import Gate, Ranker

VERSION='S06E-P11S-NameSafety-Experimental-v0.1.0'


class Tokenizer(BaseTokenizer):
    def __init__(self):
        super().__init__()
        self.ranker=Ranker(self.ranker);self.gate=Gate()

    def analyze_sentence(self,text):
        result=super().analyze_sentence(text)
        result['tokenizer_version']=VERSION
        return result
