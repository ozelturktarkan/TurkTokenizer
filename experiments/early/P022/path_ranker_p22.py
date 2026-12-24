"""Frozen P21 score plus a learned, bounded morphological-context correction."""
import json
import math
from pathlib import Path
import bootstrap
from path_ranker_p21 import Ranker as ParentRanker, BASE_DIMENSIONS
from morphology_p21 import VERSION as PATH_VERSION
from morph_context_p22 import DIMENSIONS, VERSION as CONTEXT_VERSION, prepare, cues, features

VERSION='P22-BOUNDED-MORPH-CONTEXT-RANKER-1'
CORRECTION_BOUND=2.0


class Ranker(ParentRanker):
    def __init__(self,model_dir=None):
        from training_controls.architecture_p21.corpus import digest
        directory=Path(model_dir or bootstrap.ROOT/'results_architecture_p22/native-trained/model')
        meta=json.loads((directory/'manifest.json').read_text(encoding='utf8'))
        if meta['feature_version']!=VERSION or meta['path_version']!=PATH_VERSION: raise ValueError('P22_RANKER_SCHEMA')
        for n,sha in meta['source_sha256'].items():
            if digest(bootstrap.ROOT/n)!=sha: raise ValueError('P22_RANKER_SOURCE_CHANGED:'+n)
        base=bootstrap.ROOT/meta['base_model_directory']
        if digest(base/'manifest.json')!=meta['base_manifest_sha256']: raise ValueError('P22_BASE_MODEL_CHANGED')
        super().__init__(base)
        if digest(directory/'weights.npy')!=meta['weights_sha256']: raise ValueError('P22_CORRECTION_CHANGED')
        self.delta_weights=self.np.load(directory/'weights.npy',allow_pickle=False)
        if self.delta_weights.shape!=(DIMENSIONS,) or not self.np.isfinite(self.delta_weights).all(): raise ValueError('P22_INVALID_CORRECTION')
        self.meta=meta; self.directory=directory

    @classmethod
    def from_weights(cls,base,correction):
        result=cls.__new__(cls); result.weights=base; result.delta_weights=correction; result.layout='split'
        return result

    def bind_context(self,plan,provider):
        self.observations=prepare(plan,provider)

    def score(self,words,i,paths):
        if not hasattr(self,'observations') or id(words) not in self.observations:
            raise ValueError('P22_RAW_CONTEXT_NOT_BOUND')
        observed,info=cues(words,i,self.observations[id(words)])
        base=super().score(words,i,paths); self.base_scores={p['key']:s for p,s in zip(paths,base)}
        self.correction_scores={}; self.context_info=info; result=[]
        for p,b in zip(paths,base):
            z=float(self.delta_weights[features(observed,p['key'])].sum())
            delta=CORRECTION_BOUND*math.tanh(z/CORRECTION_BOUND)
            self.correction_scores[p['key']]=delta
            total,local,context=self._evidence_scores[p['key']]
            self._evidence_scores[p['key']]=(total+delta,local,context+delta)
            result.append(b+delta)
        return result

    def choose(self,words,i,paths,codec=None):
        decision=super().choose(words,i,paths,codec)
        if decision is None: return None
        selected=decision['path']['key']; keys=sorted(self.base_scores)
        old=min(keys,key=lambda k:(-self.base_scores[k],k)); others=[k for k in keys if k!=selected]
        peak=self.base_scores[old]; denominator=sum(math.exp(v-peak) for v in self.base_scores.values())
        margin=self.base_scores[selected]-max((self.base_scores[k] for k in others),default=self.base_scores[selected])
        delta_margin=self.correction_scores[selected]-max((self.correction_scores[k] for k in others),default=self.correction_scores[selected])
        fs={'mc_bias':1.,'mc_selected_changed':float(selected!=old),'mc_base_top_probability':1/denominator,
            'mc_selected_base_margin':max(-20.,min(20.,margin)),
            'mc_selected_correction':self.correction_scores[selected],'mc_correction_margin':delta_margin,
            'mc_supported_neighbors':math.log1p(self.context_info['supported']),
            'mc_supported_fraction':self.context_info['supported']/max(1,self.context_info['seen'])}
        decision['morph_context']={'version':CONTEXT_VERSION,'base_selected_key':old,'features':fs}
        return decision
