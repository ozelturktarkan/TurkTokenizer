"""Agent-authored diagnostic expectations, not independent human gold."""
import copy
from a23.gate_p147 import select_context, inventory

# Explicit expectations, never obtained by running the resolver to label examples.
CASES = [
    ("Defteri Ece'ye verdim.", 'resolved', [('CASE_ACC',)]),
    ("Senin defterini Ece'ye verdim.", 'resolved', [('POSS_2_SING', 'CASE_ACC')]),
    ("Onun defterini Ece'ye verdim.", 'resolved', [('POSS_3_SING', 'CASE_ACC')]),
    ("Defterini Ece'ye verdim.", 'ambiguous', [('POSS_2_SING', 'CASE_ACC'), ('POSS_3_SING', 'CASE_ACC')]),
    ('Senin defterin bozuldu.', 'resolved', [('POSS_2_SING',)]),
    ('Onun defteri bozuldu.', 'resolved', [('POSS_3_SING',)]),
    ('Defteri kayboldu.', 'resolved', [('POSS_3_SING',)]),
    ("Ece'ye defteri verdim.", 'resolved', [('CASE_ACC',)]),
    ("Defteri Ece'ye verdim mi?", 'unsupported', []),
    ("Defteri Ece'ye vermedim.", 'unsupported', []),
    ("Defteri. Ece'ye verdim.", 'unsupported', []),
    ("Defteri, Ece'ye verdim.", 'unsupported', []),
    ("'Defteri' Ece'ye verdim.", 'unsupported', []),
    ("Defteri\nEce'ye verdim.", 'unsupported', []),
    ("Defteri ve kalemi Ece'ye verdim.", 'unsupported', []),
    ("https://example.com Defteri Ece'ye verdim.", 'unsupported', []),
    ("Senin defterini onun telefonunu Ece'ye verdim.", 'unsupported', []),
    ('Bugün hava güzel.', 'unsupported', []),
]


def run_checks(model):
    results = []
    from turktokenizer import load_selected
    stable = load_selected()
    for text, status, endings in CASES:
        old, new = model.analyze_pair(text)
        selection = new['context_selection']
        assert selection['status'] == status, (text, selection)
        assert {tuple(r['ending']) for r in selection['readings']} == set(endings), text
        assert model.decode(new['input_ids']) == model.decode(old['input_ids']) == text
        reference = stable.analyze_sentence(text)
        assert reference['input_ids'] == old['input_ids'], ('P21_BASELINE_CHANGED', text)
        for before, after, ref in zip(old['spans'], new['spans'], reference['spans'], strict=True):
            proposal = copy.deepcopy(after['proposal'])
            if proposal:
                proposal.pop('p147_context')
            assert before['proposal'] == proposal == ref['proposal'], ('A3_CHANGED', text)
            if after['route'] == 'MORPH':
                assert before['route'] == 'MORPH'
                assert before['accepted_path'] == after['accepted_path']
                assert before['input_ids'] == after['input_ids']
            if status == 'unsupported':
                assert before['input_ids'] == after['input_ids'], ('OUT_OF_SCOPE_CHANGED', text)
        results.append({'text': text, 'status': status,
                        'vetoes': [s['raw'] for s in new['spans'] if s['reason'].startswith('P147_')]})
    text = "Defteri Ece'ye verdim."
    words = inventory(text, model.analyzer, model.codec)
    broken = copy.deepcopy(words); broken[0]['complete'] = False
    assert select_context(text, broken)['status'] == 'unsupported'
    broken = copy.deepcopy(words); broken[0]['start'] += 1
    assert select_context(text, broken)['status'] == 'unsupported'
    broken = copy.deepcopy(words); broken[0]['paths'] = []
    assert select_context(text, broken)['status'] == 'unsupported'
    assert results[0]['vetoes'] == ['Defteri'], results[0]
    return {'diagnostic_sentences': len(CASES), 'malformed_or_incomplete_checks': 3,
            'passed': True, 'cases': results}
