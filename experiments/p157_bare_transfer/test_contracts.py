"""Pure reporting tests: do not import torch, fit, or run a tokenizer."""
from experiments.p157_bare_transfer.evaluate import comparison


def check():
    from experiments.p157_bare_transfer.data import metadata_eligible
    sample = {'id':'1.3.68','unit':0,'document':'1.3','inner_group':-1,'context_signature':'excluded'}
    for document_group in (0,1):
        assert not metadata_eligible(sample,document_group,{'excluded'})
        assert metadata_eligible({**sample,'inner_group':document_group,'context_signature':'ok'},document_group,{'excluded'})
        assert not metadata_eligible({**sample,'inner_group':document_group},document_group,{'excluded'})
    for row,expected,message in [(sample,0,'P157_UNEXPLAINED_EXCLUDED_METADATA'),
            ({**sample,'inner_group':1},0,'P157_METADATA_DOCUMENT_GROUP_MISMATCH'),
            ({**sample,'inner_group':0},1,'P157_METADATA_DOCUMENT_GROUP_MISMATCH')]:
        try:
            metadata_eligible(row,expected,set())
        except ValueError as exc:
            assert str(exc).startswith(message)
        else:
            raise AssertionError('P157_BAD_METADATA_GROUP_ACCEPTED')
    # Synthetic score arithmetic only: no checkpoint/model/runtime inference.
    import json
    from a23.runtime import Scores
    from a23.model_p157 import Scorer
    from experiments.p157_bare_transfer.policy import bare_target, components
    key = lambda pos, events, final: json.dumps(['örnek',pos,events,final],ensure_ascii=False,separators=(',', ':'))
    n,p = key('NOUN',[['WITH','ADJ']],'ADJ'),key('PROPN',[['WITH','ADJ']],'ADJ')
    scorer = Scorer.__new__(Scorer)
    scorer.config = {'max_context_words':96,'max_word_bytes':96,'max_candidates':48,'max_path_bytes':384,'max_gap_delta':1.0}
    scorer.weights = {'bias':1.0,'root:word=örnek':1.0,'ctx:1:word=geldi':1.0}
    scorer.payload = {'root_support':{}}
    before = Scores((0.0,-.1),(2.0,3.0),(-2.0,-3.1))
    after,why = scorer.proposal(('Örnekli','geldi'),0,(n,p),before)
    assert after.total[1]>after.total[0] and after.local==before.local
    assert all(abs(c-(b-a)-old)<1e-12 for c,b,a,old in zip(after.context,after.total,before.total,before.context))
    assert why['components']=={'bias':1.0,'root':1.0,'ctx':1.0}
    assert scorer.proposal(('Örnekli','geldi'),0,(n,p),before,'zero')[0]==before
    assert scorer.proposal(('x'*97,),0,(n,p),before)[0]==before
    bn,bp = key('NOUN',[],'NOUN'),key('PROPN',[],'PROPN')
    assert bare_target({'gold_key':bp,'keys':[bn,bp]})==('örnek',1)
    assert bare_target({'gold_key':p,'keys':[n,p]}) is None
    assert bare_target({'gold_key':bp,'keys':[bp]}) is None

    class Gate:
        def decide(self, raw, decision, search_complete, encodable):
            return {'accepted': decision['accept'], 'risk_score': 0.95 if decision['accept'] else 0.1}

    def row(number, correct, accept, reachable=True, boundary=True):
        return {'id': str(number), 'unit': 0, 'document': 'evaluation-document', 'text': 'example', 'raw': 'x',
                'gold_key': 'gold', 'reachable': reachable, 'source_label_resolved': True,
                'boundary': {'allowed': boundary}, 'search_complete': True, 'encodable': True,
                'decision': {'path': {'key': 'gold' if correct else 'wrong'}, 'accept': accept},
                'correct': correct, 'p157_in_scope': True, 'p157_score_changed': True}
    old = [row(1, True, True), row(2, False, False), row(3, False, True, reachable=False), row(4, True, True, boundary=False)]
    new = [row(1, False, True), row(2, True, True), row(3, False, False, reachable=False), row(4, True, True, boundary=False)]
    r = comparison(old, new, Gate(), Gate())
    c = r['counts']
    assert c['selection_gains'] == 1 and c['selection_losses'] == 1
    # A still-accepted but now-wrong path is a lost correct acceptance too.
    assert c['lost_old_correct_accepts'] == 1 and c['gained_correct_accepts'] == 1
    assert c['known_unreachable_reference'] == 1
    assert c['p21_accepted'] == 2 and c['p157_accepted'] == 2
    assert c['boundary_blocked'] == 1
    assert len(r['changes']) == 3
    assert c['p21_accepted_correct'] == 1 and c['p157_accepted_correct'] == 1
    try:
        comparison(old, new[:-1], Gate(), Gate())
    except ValueError:
        pass
    else:
        raise AssertionError('Unequal evaluation denominators accepted')
