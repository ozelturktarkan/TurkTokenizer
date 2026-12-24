"""Abstain when an inflected common-root title cuts a known complete name.

No word list, gold labels, alternate-path promotion or score threshold is used.
The ambiguity is between executable candidates from the frozen P11 provider.
"""
import json
from pathlib import Path

import bootstrap
from candidates_p11 import encodable
from confidence_p11 import Gate as BaseGate
from training_controls.architecture_p11.corpus import digest

RESULTS=bootstrap.ROOT/'results_architecture_p11s'
VERSION='P11S-KNOWN-NAME-AMBIGUITY-1'


def annotate(raw, decision, paths, codec=None):
    if decision is None:return None
    decision=dict(decision)
    chosen=decision['path']; conflicts=[]
    if chosen.get('name_reading_provenance',{}).get('kind')=='INFLECTED_TITLE':
        quotes=[i for i,c in enumerate(raw) if c in "'’"]
        if len(quotes)==1:
            prefix=raw[:quotes[0]]
            for path in paths:
                if path['root_pos']!='PROPN' or path['root']==chosen['root']:continue
                if path.get('name_reading_provenance'):continue
                if not path['parts'] or path['parts'][0]['surface']!=prefix:continue
                if codec is not None and not encodable(path,codec):continue
                conflicts.append({'key':path['key'],'lexeme_id':path['registry_analysis']['lexeme_id']})
    unique={r['key']:r for r in conflicts}
    decision['known_name_ambiguity']={'veto':bool(unique),
        'literal_name_candidates':[unique[k] for k in sorted(unique)],'version':VERSION}
    return decision


class Ranker:
    def __init__(self,base):self.base=base;self.meta=base.meta

    def choose(self,words,i,paths,codec=None):
        return annotate(words[i],self.base.choose(words,i,paths,codec=codec),paths,codec)


class Gate(BaseGate):
    def __init__(self):
        super().__init__()
        self.policy=json.loads((RESULTS/'policy.json').read_text(encoding='utf8'))
        if self.policy['version']!=VERSION:raise ValueError('P11S_POLICY_VERSION')
        for name,sha in self.policy['dependency_sha256'].items():
            if digest(bootstrap.ROOT/name)!=sha:raise ValueError('P11S_DEPENDENCY_CHANGED:'+name)

    def decide(self,raw,decision,search_complete,can_encode):
        base=super().decide(raw,decision,search_complete,can_encode)
        if decision and decision.get('known_name_ambiguity',{}).get('veto'):
            return {**base,'accepted':False,'reason':'P11S_KNOWN_NAME_ROOT_AMBIGUITY',
                    'base_would_accept':base['accepted']}
        return base
