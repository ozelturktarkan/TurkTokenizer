"""Versioned A3 scorer and its own A2, using the locked P21 lattice/codec."""
import json
from pathlib import Path
from stable_p21 import ROOT, verify_lock, digest
from a23.runtime import Scores, BoundGate, Tokenizer
from path_ranker_p21 import features as base_features, DIMENSIONS as BASE_SIZE, BASE_DIMENSIONS
from a23.context_p26 import features as extra_features, DIMENSIONS as EXTRA_SIZE, VERSION

DIRECTORY=ROOT/'results_architecture_p26'


def read(path):return json.loads(path.read_text(encoding='utf8'))


def verify_dependencies(mapping):
    for name,sha in mapping.items():
        if digest(ROOT/name)!=sha:raise ValueError('P26_DEPENDENCY_CHANGED:'+name)


class Scorer:
    def __init__(self):
        lock=verify_lock()
        from training_controls.architecture_p17.native_train import np
        self.meta=read(DIRECTORY/'model/manifest.json')
        if self.meta['feature_version']!=VERSION:raise ValueError('P26_SCORER_SCHEMA')
        verify_dependencies(self.meta['dependencies_sha256'])
        path=DIRECTORY/'model/weights.npy'
        if digest(path)!=self.meta['weights_sha256']:raise ValueError('P26_WEIGHTS_CHANGED')
        self.weights=np.load(path,allow_pickle=False)
        if self.weights.shape!=(BASE_SIZE+EXTRA_SIZE,) or not np.isfinite(self.weights).all():
            raise ValueError('P26_INVALID_WEIGHTS')
        self.a1_contract_id=lock['a1_contract_id']
        if self.meta['a1_contract_id']!=self.a1_contract_id:raise ValueError('P26_A1_MISMATCH')
        self.model_id='P26:'+digest(path)+':'+digest(ROOT/'a23/model_p26.py')+':'+digest(ROOT/'a23/context_p26.py')

    def score(self,words,index,keys):
        total=[];local=[];context=[]
        for key in keys:
            ids=base_features(words,index,{'key':key})
            extra=[BASE_SIZE+j for j in extra_features(words,index,key)]
            delta=float(self.weights[extra].sum())
            total.append(float(self.weights[ids].sum())+delta)
            local.append(float(self.weights[[j for j in ids if j<BASE_DIMENSIONS]].sum()))
            context.append(float(self.weights[[j for j in ids if j>=BASE_DIMENSIONS]].sum())+delta)
        return Scores(tuple(total),tuple(local),tuple(context))


def load_gate(scorer):
    from confidence_p21 import Gate as OriginalGate
    model=read(DIRECTORY/'admission-model.json')
    if model['version']!='P26-REFITTED-A2-1':raise ValueError('P26_GATE_SCHEMA')
    verify_dependencies(model['dependencies_sha256'])
    if model['scorer_id']!=scorer.model_id:raise ValueError('P26_SCORER_GATE_MISMATCH')
    if model['a1_contract_id']!=scorer.a1_contract_id:raise ValueError('P26_GATE_A1_MISMATCH')
    delegate=OriginalGate.__new__(OriginalGate)
    delegate.model=model
    delegate.frequencies=read(ROOT/'results_architecture_p21/full-frequencies.json')
    return BoundGate(delegate,scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
        model_id='P26:'+digest(DIRECTORY/'admission-model.json'))


def tokenizer():
    scorer=Scorer()
    return Tokenizer(scorer,load_gate(scorer))
