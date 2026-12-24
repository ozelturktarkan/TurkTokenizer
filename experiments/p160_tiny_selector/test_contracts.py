"""Pure reporting tests: do not import torch, fit, or run a tokenizer."""
from experiments.p160_tiny_selector.evaluate import comparison


def check():
    class Gate:
        def decide(self, raw, decision, search_complete, encodable):
            return {'accepted': decision['accept'], 'risk_score': 0.95 if decision['accept'] else 0.1}

    def row(number, correct, accept, reachable=True, boundary=True):
        return {'id': str(number), 'unit': 0, 'document': 'evaluation-document', 'text': 'example', 'raw': 'x',
                'gold_key': 'gold', 'reachable': reachable, 'source_label_resolved': True,
                'boundary': {'allowed': boundary}, 'search_complete': True, 'encodable': True,
                'decision': {'path': {'key': 'gold' if correct else 'wrong'}, 'accept': accept},
                'correct': correct, 'p160_in_scope': True, 'p160_score_changed': True}
    old = [row(1, True, True), row(2, False, False), row(3, False, True, reachable=False), row(4, True, True, boundary=False)]
    new = [row(1, False, True), row(2, True, True), row(3, False, False, reachable=False), row(4, True, True, boundary=False)]
    r = comparison(old, new, Gate(), Gate())
    c = r['counts']
    assert c['selection_gains'] == 1 and c['selection_losses'] == 1
    # A still-accepted but now-wrong path is a lost correct acceptance too.
    assert c['lost_old_correct_accepts'] == 1 and c['gained_correct_accepts'] == 1
    assert c['known_unreachable_reference'] == 1
    assert c['p21_accepted'] == 2 and c['p160_accepted'] == 2
    assert c['boundary_blocked'] == 1
    assert c['removed_wrong_accepts'] == 1 and c['added_wrong_accepts'] == 1
    assert len(r['changes']) == 3
    assert c['p21_accepted_correct'] == 1 and c['p160_accepted_correct'] == 1
    try:
        comparison(old, new[:-1], Gate(), Gate())
    except ValueError:
        pass
    else:
        raise AssertionError('Unequal evaluation denominators accepted')
