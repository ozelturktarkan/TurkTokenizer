"""Artificial interface checks only; no corpus, analyzer, torch or model load."""
import copy
import json
from experiments.p169_poss_acc_evidence.rules import inspect,pairs


def key(root,pos,events=(),final=None):
    return json.dumps([root,pos,list(events),final or pos],ensure_ascii=False,separators=(',',':'))


def check():
    poss=key('ev','NOUN',[['POSS_3_SING','-']]);acc=key('ev','NOUN',[['CASE_ACC','-']])
    target=[poss,acc]
    owner=[key('o','PRON',[['CASE_GEN','-']])]
    subject=[key('ben','PRON')]
    third=[key('dur','VERB',[['TAM_PAST','-'],['AGR_3_SING','-']])]
    first=[key('gör','VERB',[['TAM_PAST','-'],['AGR_1_SING','-']])]
    positives=[(('Onun','evi','durdu','.'),1,[owner,target,third,[]],poss),
               (('Ben','evi','gördüm','.'),1,[subject,target,first,[]],acc)]
    adv=[key('dün','ADV')]
    positives.append((('Ben','dün','evi','gördüm','.'),2,[subject,adv,target,first,[]],acc))
    for words,index,ctx,winner in positives:
        untouched=copy.deepcopy(ctx)
        result=inspect(words,index,ctx)
        assert result['predicted_key']==winner and result['status']=='PAIR_EVIDENCE'
        assert ctx==untouched
        for witness in result['pairs'][0]['witnesses']:
            assert witness['target_key']==winner and len(witness['edges'])==2
            assert witness['anchor_key'] in ctx[witness['anchor_index']]
            assert witness['predicate_key'] in ctx[witness['predicate_index']]
        shuffled=[list(reversed(ks))+ks for ks in ctx]
        assert inspect(words,index,shuffled)==result,'ORDER_OR_DUPLICATE_VOTE'
    # Another root has its own candidate; pair evidence must not select over it.
    mixed=[subject,target+[key('ev','VERB',[['TAM_PAST','-'],['AGR_3_SING','-']])],first,[]]
    r=inspect(('Ben','evi','gördüm','.'),1,mixed)
    assert r['status']=='PAIR_EVIDENCE' and r['predicted_key'] is None
    compound=key('ev','NOUN',[['POSS_3_SING','-'],['CASE_ACC','-']])
    # Correct owner and correct person in different paths cannot be assembled
    # into a fake compatible path. One incompatible alternative => abstain.
    mixed_owner=owner+[key('ben','PRON',[['CASE_GEN','-']])]
    mixed_predicate=third+first
    negatives=[
        (('Onun','evi','gördüm','.'),1,[owner,target,first,[]],None),
        (('Ben','evi','durdu','.'),1,[subject,target,third,[]],None),
        (('Evi','gördüm','.'),0,[target,first,[]],None),
        (('Onun','evi','durdu','.'),1,[mixed_owner,target,third,[]],None),
        (('Onun','evi','durdu','.'),1,[owner,target,mixed_predicate,[]],None),
        (('Onun','evi','durdu','.'),1,[owner+[key('o','NOUN')],target,third,[]],None),
        (('Onun','evi','durdu','.'),1,[owner,target,third+[key('dur','VERB',[['PART_FUT','ADJ']],'ADJ')],[]],None),
        (('Ben',',','evi','gördüm','.'),2,[subject,[],target,first,[]],None),
        (('Onun','evi','durdu','.'),1,[owner,target,third,[]],[False,True,True,True]),
        (('Onun','evi','durdu','.'),1,[owner,target,third,[]],[True,True,False,True]),
        (('Onun','evini','gördüm','.'),1,[owner,[compound,acc],first,[]],None),
        (('Ben','evi','görüp','durdu','.'),1,[subject,target,[key('gör','VERB',[['CONV_IP','ADV']],'ADV')],third,[]],None),
        (('Ben','evi','gördüm','.'),1,[subject,target,[key('gör','VERB',[['PASS','VERB'],['TAM_PAST','-'],['AGR_1_SING','-']])],[]],None),
        (('Ben','dün','evi','gördüm','.'),2,[subject,adv+[key('dün','NOUN')],target,first,[]],None)]
    for words,index,ctx,complete in negatives:
        assert inspect(words,index,ctx,complete)['predicted_key'] is None,(words,ctx)
    assert pairs([poss,key('başka','NOUN',[['CASE_ACC','-']])])==[]
    assert pairs([poss,key('ev','ADJ',[['ZERO_NOUN','NOUN'],['CASE_ACC','-']],'NOUN')])==[]
    assert pairs([compound,acc])==[]
    assert pairs([poss,key('ev','NOUN',[['NUMBER_PL','-'],['CASE_ACC','-']])])==[]
    assert pairs([key('radikal','NOUN'),key('radikal','ADJ')])==[]
    try:inspect(('a',),0,[])
    except ValueError:pass
    else:raise AssertionError('CONTEXT_SHAPE_NOT_REJECTED')
    from experiments.p169_poss_acc_evidence.check_protection import check as protection_check
    protection=protection_check()
    return {'synthetic_positive_cases':len(positives),'synthetic_abstention_cases':len(negatives),
            'pair_boundary_checks':5,'full_path_binding_and_order_checks':True,
            'protection_contract':protection,
            'model_loaded':False,'corpus_evaluated':False,'score_changes':False}


if __name__=='__main__':print(json.dumps(check(),ensure_ascii=False))
