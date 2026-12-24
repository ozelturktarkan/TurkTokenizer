"""Fast pure stopping/data-contract checks. No torch, inference or experiment."""
import json
from experiments.p162_id_selector.stopping import Stopper
from experiments.p162_id_selector.policy import vocabulary,encode_example,target_known,lattice,parameter_count


def check(config):
    assert config['wall_seconds'] is None and config['training_seconds_limit'] is None
    assert config['max_epochs'] is None and config['profile_steps']==0
    # Continuous improvement must continue past the old artificial 40-epoch cap.
    unlimited=Stopper(config)
    for epoch in range(1,76):
        result=unlimited.update(epoch,1,1,epoch,100)
        assert result['no_best_epochs']==0 and result['stop_reason'] is None
    for epoch in range(76,85):
        result=unlimited.update(epoch,1,1,75,100)
    assert result['stop_reason']=='NO_BEST_9'
    assert unlimited.selected('NO_BEST_9')[1]['epoch']==75
    s = Stopper(config)
    assert s.update(1,1,1,5,10)['no_best_epochs']==0
    for epoch in range(2,10):
        a=s.update(epoch,1,1,5,10)
        assert a['stop_reason'] is None
    a=s.update(10,1,1,5,10)
    assert a['stop_reason']=='NO_BEST_9' and s.selected('NO_BEST_9')[1]['epoch']==1
    s=Stopper(config)
    s.update(1,1,1,5,10)
    s.update(2,1,1,5,10)
    assert s.update(3,1,1,6,10)['no_best_epochs']==0
    # Three risky epochs can each improve accuracy; joker must still win.
    for epoch in range(4,7):
        a=s.update(epoch,1,1.6,epoch+3,10)
    assert a['stop_reason']=='RATIO_3' and a['no_best_epochs']==0
    assert s.selected('RATIO_3')[1]['epoch']==3
    s=Stopper(config)
    s.update(1,1,1.5,5,10)
    s.update(2,1,1.6,5,10)
    assert s.update(3,1,1.5,5,10)['ratio_epochs']==0
    assert s.safe_best['epoch']==1  # Equality 1.5 is safe; equal score is not new best.
    s=Stopper(config)
    for epoch in range(1,4):
        a=s.update(epoch,0,1,5,10)
    assert a['stop_reason']=='RATIO_3'
    try:
        s.selected('RATIO_3')
    except ValueError as e:
        assert 'NO_SAFE_BEST' in str(e)
    else:
        raise AssertionError('Unsafe checkpoint silently returned')
    key=lambda events:json.dumps(['ev','NOUN',events,'NOUN'],ensure_ascii=False)
    a,b=key([['POSS_3_SING','-'],['CASE_ACC','-']]),key([['CASE_ACC','-'],['POSS_3_SING','-']])
    row={'words':['evini'],'index':0,'keys':[a,b],'context_keys':[[a,b]],'gold_key':a}
    vocab=vocabulary([row],config)
    x=encode_example(row,vocab)
    assert x['candidate_ids'][0]!=x['candidate_ids'][1]
    assert encode_example({**row,'gold_key':b,'base_total':[999,-999],'document':'changed'},vocab)==x
    assert target_known([a,b],vocab)
    assert not target_known([a.replace('ev','bilinmeyen'),b],vocab)
    assert 200000 <= parameter_count(config,vocab) <= 500000
    class Provider:
        def candidates(self,word):
            return {'paths':[{'key':a},{'key':b}],'search_complete':True}
    context,reason=lattice(['evini'],0,[a,b],Provider(),config,{})
    assert reason is None and set(context[0])=={a,b}
    limited={**config,'max_context_paths':1}
    assert lattice(['evini'],0,[a,b],Provider(),limited,{})[1]=='CONTEXT_TOTAL_PATH_BOUND'
