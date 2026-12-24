"""Versioned TRAIN-licensed bare-object experiment; parent planner is unchanged.
Generated from AgreementProposalPlanner.plans; all original budgets survive.
"""
from collections import defaultdict
import json
from planner_s06e_r3 import AgreementPhrasePlanner
from r5.legacy_context import adjective,nounlike,finite,cheapest,lower,TIME
from agreement_s06e_r3 import subject_compatible,uncertain_scope

class LicensedBarePlanner(AgreementPhrasePlanner):
    def __init__(self,*args,licensed_lemmas=(),**kwargs):
        super().__init__(*args,**kwargs);self.licensed_lemmas=frozenset(licensed_lemmas)

    def _generic(self,predicate,nominal=False):
        frame=super()._generic(predicate,nominal)
        f=predicate['features']
        if (not nominal and predicate['root_pos']=='VERB' and predicate['output_pos']=='VERB'
                and f.get('VerbForm')=='Fin' and f.get('Voice','Act')=='Act'
                and not f.get('VoiceChain') and lower(predicate['lemma']) in self.licensed_lemmas):
            frame['id']='P5_TRAIN_LICENSED_GENERIC'
            for role in frame['roles']:
                if role['relation']=='obj':role['cases']=['Acc','Nom']
        return frame

    def bare_bindings(self,tokens,pi,phrase,noun,state,indices):
        if noun['output_pos']!='NOUN' or noun['features'].get('Person[psor]'):return None
        end=max(phrase['span']);distance=pi-end
        if distance==1:return {}
        if distance!=2:return None
        middle=end+1
        if middle in state['used'] or middle not in indices:return None
        options=[a for a in tokens[middle]['analysis']['analyses'] if a['output_pos']=='ADV'
                 and a['features'].get('VerbForm') not in {'Fin','Conv'}]
        if not options:return None
        best=max(options,key=lambda a:(self.bound_score({middle:a['analysis_id']}),a['analysis_id']))
        return {middle:best['analysis_id']}

    def manifest(self):
        from pathlib import Path
        import hashlib
        return {**super().manifest(),'P5_bare_nominal_license':'IMST_TRAIN_3_SENTENCES',
                'licensed_lemmas':len(self.licensed_lemmas),'sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}

    def plans(self, tokens, indices, use_frames=True, use_phrases=True):
        uncertain = uncertain_scope(tokens, indices)
        phrases = self.noun_phrases(tokens, indices)
        if not use_phrases:phrases = [p for p in phrases if len(p['span']) == 1]
        lookup = {i: {a['analysis_id']: a for a in tokens[i]['analysis']['analyses']} for i in indices}
        predicates = []
        for j, i in enumerate(indices):
            candidates = tokens[i]['analysis']['analyses']
            for a in candidates:
                f = a['features']
                isverbal = finite(a) or (j == len(indices)-1 and f.get('VerbForm') == 'Conv')
                isnominal = (f.get('VerbForm') == 'Fin' and a['output_pos'] != 'VERB')
                if j == len(indices)-1 and (nounlike(a) or adjective(a)) and not any(x['output_pos'] in {'ADV','DET','CCONJ','PART'} for x in cheapest(candidates)):
                    isnominal = True
                if not (isverbal or isnominal):continue
                if isverbal and a['root_pos'] != 'VERB':continue
                frames, status = self.frames.frames_for(a) if use_frames and isverbal else ([], 'GENERIC')
                if not frames:frames = [self._generic(a, isnominal)]
                for frame in frames:predicates.append((i, a, frame, status, isnominal))
        all_plans = []
        pruned = 0
        for pi, predicate, frame, status, nominal in predicates:
            f = predicate['features']
            prior = 2.0 if f.get('VerbForm') == 'Fin' and f.get('Mood') != 'Imp' else 0.0
            if nominal and f.get('VerbForm') != 'Fin':prior = .5
            pool = [p for p in phrases if pi not in p['span']]
            beam = [{'score': prior - predicate['cost'], 'bindings': {pi: predicate['analysis_id']},
                     'used': {pi}, 'roles': [], 'links': []}]
            roles = list(frame['roles'])
            # Optional adjunct supports do not turn every oblique into a core argument.
            if not any(r['relation'] == 'obl' for r in roles):
                roles.append({'role': 'Adjunct', 'cases': ['Loc', 'Ins', 'Abl', 'Postp'], 'relation': 'obl', 'semantic_preference': []})
            for role in roles:
                expanded = list(beam)  # omitted arguments incur exactly zero penalty
                for state in beam:
                    for phrase in pool:
                        case = phrase.get('syntactic_case', phrase['features'].get('Case', 'Nom'))
                        if case not in role['cases'] or state['used'] & set(phrase['span']):continue
                        if lower(tokens[phrase['head']]['raw']) in TIME:continue
                        if role['relation'].startswith('nsubj'):
                            if f.get('Mood') == 'Imp' and phrase['lemma'] not in {'sen', 'siz'}:continue
                            subject = lookup[phrase['head']][phrase['head_analysis_id']]
                            if not subject_compatible(subject, predicate, nominal, uncertain):continue
                        extra_bindings = {}
                        new_bare = role['relation'] == 'obj' and case == 'Nom' and frame['id'] == 'P5_TRAIN_LICENSED_GENERIC'
                        if new_bare:
                            noun = lookup[phrase['head']][phrase['head_analysis_id']]
                            extra_bindings = self.bare_bindings(tokens, pi, phrase, noun, state, indices)
                            if extra_bindings is None:continue
                        elif role['relation'] == 'obj' and case == 'Nom':
                            distance = min(abs(pi-k) for k in phrase['span'])
                            if distance > 3:continue
                        relation_score = 3.0 if role['relation'].startswith('nsubj') else 4.0 if case == 'Acc' else 3.0 if case == 'Dat' else 2.0
                        if role['role'] == 'Adjunct':relation_score = 1.0
                        if new_bare:relation_score += 1.25
                        semantic = self.frames.semantic_bonus(role, phrase['lemma']) if use_frames else 0.0
                        assignment = {'predicate': pi, 'predicate_analysis_id': predicate['analysis_id'],
                                      'argument': phrase['head'], 'argument_analysis_id': phrase['head_analysis_id'],
                                      'role': role['role'], 'relation': role['relation'], 'case': case,
                                      'span': phrase['span'], 'semantic_bonus': semantic}
                        expanded.append({'score': state['score'] + relation_score + semantic + phrase['phrase_score'],
                                         'bindings': {**state['bindings'], **phrase['bindings'], **extra_bindings},
                                         'used': state['used'] | set(phrase['span']) | set(extra_bindings),
                                         'roles': state['roles'] + [assignment], 'links': state['links'] + phrase['links']})
                expanded.sort(key=lambda x: (-self.priority(x), json.dumps(x['bindings'], sort_keys=True)))
                pruned += max(0, len(expanded)-self.beam)
                beam = expanded[:self.beam]
            for state in beam:
                unbound_nominals = [i for i in indices if i not in state['used'] and lower(tokens[i]['raw']) not in TIME
                                    and any(nounlike(a) for a in cheapest(tokens[i]['analysis']['analyses']))]
                score = state['score'] - len(unbound_nominals)
                all_plans.append({'score': score, 'predicate': pi, 'predicate_analysis_id': predicate['analysis_id'],
                                  'predicate_lemma': predicate['lemma'], 'frame_id': frame['id'], 'frame_status': status,
                                  'bindings': state['bindings'], 'roles': state['roles'], 'links': state['links'],
                                  'unbound_nominal_indices': unbound_nominals})
        all_plans.sort(key=lambda x: (-self.priority(x), x['frame_id'], json.dumps(x['bindings'], sort_keys=True)))
        # Retain global alternatives and the best support for each analysis;
        # candidate-specific marginal scores are computed before output limits.
        support = defaultdict(dict)
        for plan in all_plans:
            for i, aid in plan['bindings'].items():
                if aid not in support[i]:support[i][aid] = plan
        return {'indices': indices, 'plans': all_plans[:8], 'support': dict(support),
                'phrase_count': len(phrases), 'pruned_states': pruned,
                'search_exact': False, 'role_beam_truncated': pruned > 0,
                'phrase_modifier_limit': 4, 'phrase_combination_limit': 32,
                'search_is_complete_dependency_parse': False}
