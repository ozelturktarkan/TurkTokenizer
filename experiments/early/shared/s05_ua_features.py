"""Exact U + existing A feature union, without the C feature package."""
import json
import bootstrap
from bootstrap import ROOT
from s05six_features import features as unigram_features, Segmenter
from s05_ablation_features import agreement_features

def features(tokens,index,a,segmenter):
    fs=unigram_features(tokens,index,a,'e',segmenter)
    fs.update(agreement_features(tokens,index,a))
    return fs

class UARanker:
    def __init__(self):
        self.model=json.loads((ROOT/'models/s05-ua/ua-ranker.json').read_text(encoding='utf-8'))
        self.weights=self.model['weights'];self.segmenter=Segmenter('e')
        self._tokens=None;self._cache={}
    def token(self,tokens,i):
        if self._tokens is not tokens:self._tokens=tokens;self._cache={}
        if i not in self._cache:
            scores={a['analysis_id']:sum(self.weights.get(k,0.)*v for k,v in features(tokens,i,a,self.segmenter).items())
                    for a in tokens[i]['analysis']['analyses']}
            peak=max(scores.values(),default=0.)
            self._cache[i]={k:v-peak for k,v in scores.items()}
        return self._cache[i]
