"""Bare-root auxiliary evidence applied only within an existing full-chain pair."""
import json
from pathlib import Path
from a23.runtime import P21Scorer, Scores, BoundGate, Tokenizer
from stable_p21 import ROOT, digest, verify_lock
from experiments.p157_bare_transfer.policy import bounded, pair_for_winner, transport, components


class Scorer:
    def __init__(self, checkpoint, base=None):
        lock = verify_lock()
        self.payload = json.loads(Path(checkpoint).read_text(encoding='utf8'))
        p = self.payload
        if p['format']!='P157-A3-1' or p['a1_contract_id']!=lock['a1_contract_id']:
            raise ValueError('P157_MODEL_CONTRACT')
        for name,expected in p['inference_sources_sha256'].items():
            if digest(ROOT/name)!=expected:
                raise ValueError('P157_SOURCE_CHANGED:'+name)
        self.base = base or P21Scorer(lock)
        if p['base_model_id']!=self.base.model_id:
            raise ValueError('P157_BASE_MODEL_CHANGED')
        self.a1_contract_id = lock['a1_contract_id']
        self.model_id = 'P157:'+digest(Path(checkpoint))
        self.config,self.weights = p['config'],p['weights']

    def proposal(self, words, index, keys, old, ablation='full'):
        if not bounded(words,keys,self.config):
            return old,None
        pair = pair_for_winner(keys,old.total)
        if pair is None:
            return old,None
        root,proper,noun = pair
        parts = components(self.weights,words,index,root)
        modes = {'full':sum(parts.values()),'root_only':parts['bias']+parts['root'],
                 'context_only':parts['bias']+parts['ctx'],'zero':0.0}
        totals = transport(old.total,proper,noun,modes[ablation],self.config['max_gap_delta'])
        new = old if totals == old.total else Scores(totals,old.local,tuple(c+(b-a) for c,a,b in zip(old.context,old.total,totals)))
        new.validate(len(keys))
        detail = {'root':root,'proper_key':keys[proper],'noun_key':keys[noun],'components':parts,
            'old_gap':old.total[proper]-old.total[noun],'new_gap':totals[proper]-totals[noun],
            'fit_root_support':self.payload['root_support'].get(root,{}),'ablation':ablation}
        return new,detail

    def score_many(self, inputs):
        old,new,active = [],[],set()
        for n,(words,index,keys) in enumerate(inputs):
            a = self.base.score(words,index,keys)
            b,detail = self.proposal(words,index,keys,a)
            old.append(a); new.append(b)
            if detail is not None:
                active.add(n)
        return old,new,active

    def score(self, words, index, keys):
        return self.score_many([(words,index,keys)])[1][0]


def load_gate(scorer, directory):
    path = Path(directory)/'admission-model.json'
    model = json.loads(path.read_text(encoding='utf8'))
    if model['version']!='P157-PAIRED-A2-1' or model['scorer_id']!=scorer.model_id or model['a1_contract_id']!=scorer.a1_contract_id:
        raise ValueError('P157_A2_A3_MISMATCH')
    for name,expected in model['dependencies_sha256'].items():
        if digest(ROOT/name)!=expected:
            raise ValueError('P157_GATE_DEPENDENCY_CHANGED:'+name)
    from confidence_p21 import Gate
    delegate = Gate.__new__(Gate)
    delegate.model = model
    delegate.frequencies = json.loads((ROOT/'results_architecture_p21/full-frequencies.json').read_text(encoding='utf8'))
    return BoundGate(delegate,scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,model_id='P157:'+digest(path))


def tokenizer(directory):
    scorer = Scorer(Path(directory)/'model.json')
    return Tokenizer(scorer,load_gate(scorer,directory))
