"""Versioned output-only repairs; native analyses, scores and view identities stay fixed."""
import copy
import bootstrap
from r5.lexicon import lower

VERSION='S06E-P5-OUTPUT-FEATURES-1'
COMPONENTS=frozenset({'person','voice','polarity'})
PERSON={'ben':'1','biz':'1','sen':'2','siz':'2','o':'3','onlar':'3'}
NEGATIVE=frozenset({'POLARITY_NEG','ABILITY_NEG_BASE','CONV_MADAN','CONV_MAKSIZIN'})

def project_view(native,view,components=COMPONENTS):
    unknown=set(components)-COMPONENTS
    if unknown:raise ValueError('UNKNOWN_EXPORT_COMPONENT:'+str(unknown))
    v=copy.deepcopy(view)
    original=dict(v.get('projection_base_features',v['features']));f=dict(original);events=[]
    mids=native['morpheme_ids'];lemma=lower(v['lemma'])
    def put(field,value,rule):
        if f.get(field)!=value:
            events.append({'field':field,'before':f.get(field),'after':value,'rule':rule});f[field]=value
    if 'person' in components and 'Person' not in f:
        if (native['root_pos']=='PRON' and native['output_pos']=='PRON' and v['output_pos']=='PRON'
                and lemma==lower(native['lemma']) and lemma in PERSON
                and not f.get('Person[psor]') and f.get('VerbForm')!='Fin'
                and not any(m.startswith('REL_KI') for m in mids)):
            put('Person',PERSON[lemma],'PERSONAL_PRONOUN_REFERENT')
    if 'voice' in components and f.get('Voice')=='Pass':
        chain=f.get('VoiceChain','');chain=tuple(chain.split(',')) if isinstance(chain,str) else tuple(chain)
        voices=tuple(m for m in mids if m.startswith('VOICE_'))
        if chain==('Cau','Pass') and voices==('VOICE_CAUS','VOICE_PASS'):
            put('Voice','CauPass','ORDERED_CAUSATIVE_THEN_PASSIVE')
    if 'polarity' in components and 'Polarity' not in f:
        verbal=native['root_pos']=='VERB' or any(m in {'BECOME','A_BECOME'} for m in mids)
        if (verbal and f.get('VerbForm') in {'Fin','Part','Vnoun','Conv'}
                and not NEGATIVE.intersection(mids) and lower(native['lemma'])!='değil'):
            put('Polarity','Pos','VERBAL_FORM_WITHOUT_NEGATIVE_PATH')
    v['features']=f
    v['projection_base_features']=original
    v['feature_projection']={'version':VERSION,'enabled':sorted(components),'changes':events,
        'native_analysis_rewritten':False,'lemma_pos_or_view_id_changed':False}
    return v

def annotate_word_container(container,components=COMPONENTS):
    # A word-only output publishes alternatives, never a fabricated contextual winner.
    analyses=container.get('analyses',container.get('analysis',{}).get('analyses',[]))
    lookup={a['analysis_id']:a for a in analyses}
    for schema in container.get('lexical_analyses',[]):
        a=lookup[schema['analysis_id']]
        schema['lexical_views']=[project_view(a,v,components) for v in schema['lexical_views']]
        schema['output_feature_projection']=VERSION
    d=container.get('lexical_decision')
    if d and d.get('preferred_view'):
        a=lookup[d['native_preferred_analysis_id']]
        d['preferred_view']=project_view(a,d['preferred_view'],components)
        d['calibrated_confidence']=False
        d['output_feature_projection']=VERSION

def project_output(out,components=COMPONENTS):
    result=copy.deepcopy(out)
    for t in result['tokens']:
        annotate_word_container(t,components)
        layers=t.get('decision_layers',{});aa=t['analysis']['analyses']
        lex=layers.get('lemma_pos');feat=layers.get('declared_features')
        if not aa:state='NO_ANALYSIS'
        elif lex and feat:
            state='SINGLE_GROUP' if lex['single_inventory_group'] and feat['single_inventory_group'] else 'COMPETITIVE'
        else:state='NOT_EVALUATED'
        t['output_confidence']={'morphological_status':state,'analysis_count':len(aa),
            'group_scope':'NATIVE_LEMMA_POS_AND_LEGACY_DECLARED_FEATURES',
            'confidence_score':None,'status':'NOT_CALIBRATED_FOR_PROJECTED_OUTPUT',
            'automatic_acceptance_or_BPE_policy_changed':False}
    result['output_feature_projection']={'version':VERSION,'enabled':sorted(components),
        'post_selection_only':True,'ranking_and_plan_features_unchanged':True,
        'prior_confidence_pilot_applied':False}
    return result
