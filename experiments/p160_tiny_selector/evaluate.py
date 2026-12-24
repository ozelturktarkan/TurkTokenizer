"""Real P21 paths/decision evidence, batched neural scores, fixed denominators."""
from collections import Counter
import gzip
import json
from a23.runtime import checked_ranker
from experiments.p148_selector.run import equivalent


class FixedScores:
    def __init__(self, words, index, keys, scores):
        self.expected = (words, index, keys)
        self.scores = scores

    def score(self, words, index, keys):
        assert (words, index, keys) == self.expected
        return self.scores


def predict(rows, scorer, provider, codec, config, progress, label):
    from context_p21 import prepare_text
    from candidates_p21 import encodable
    from boundary_p21 import boundaries
    plans, result = {}, []
    counts = Counter(units=len(rows))
    for start in range(0, len(rows), config['batch_size']):
        batch = rows[start:start+config['batch_size']]
        inputs, natives = [], []
        for row in batch:
            if row['text'] not in plans:
                plan = prepare_text(row['text'])
                plans[row['text']] = (plan, boundaries(plan))
            plan, boundary = plans[row['text']]
            unit = plan.units[row['unit']]
            assert (unit.start, unit.end, plan.text[unit.start:unit.end]) == (row['start'], row['end'], row['raw'])
            assert equivalent(boundary[row['unit']], row['boundary'])
            native = provider.candidates(row['raw'])
            keys = tuple(sorted({p['key'] for p in native['paths']}))
            assert native['search_complete'] == row['search_complete']
            assert bool(row['gold_key'] and row['gold_key'] in keys) == row['reachable']
            inputs.append((tuple(plan.words(unit)), unit.index, keys))
            natives.append(native)
        old_scores, new_scores, active = scorer.score_many(inputs)
        for j, (row, (words, index, keys), native) in enumerate(zip(batch, inputs, natives)):
            old = checked_ranker(FixedScores(words, index, keys, old_scores[j])).choose(words, index, native['paths'], codec)
            assert equivalent(old, row['decision']), ('P160_CACHED_P21_CHANGED', row['id'], row['unit'])
            decision = checked_ranker(FixedScores(words, index, keys, new_scores[j])).choose(words, index, native['paths'], codec)
            counts['in_scope'] += j in active
            counts['unchanged_outside_scope'] += j not in active
            counts['score_changed'] += old_scores[j].total != new_scores[j].total
            counts['path_changed'] += bool(old and decision and old['path']['key'] != decision['path']['key'])
            new = {**row, 'decision': decision,
                   'correct': bool(row['gold_key'] and decision and decision['path']['key'] == row['gold_key']),
                   'encodable': bool(decision and encodable(decision['path'], codec)),
                   'p160_in_scope': j in active,
                   'p160_score_changed': old_scores[j].total != new_scores[j].total}
            assert not new['correct'] or row['reachable']
            result.append(new)
        if start % 512 == 0 or start+len(batch) == len(rows):
            progress(label, done=start+len(batch), total=len(rows))
    return result, dict(counts)


def save_rows(path, rows):
    with gzip.open(path, 'wt', encoding='utf8', compresslevel=3) as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(',', ':'))+'\n')


def comparison(old_rows, new_rows, baseline_gate, new_gate):
    counts = Counter(units=len(old_rows))
    changes, doc_counts, risk = [], {}, []
    fields = ['selected_correct', 'accepted_correct', 'accepted_mismatch', 'accepted_unknown', 'accepted']
    for arm in ['p21', 'p160']:
        for field in fields:
            counts[arm+'_'+field] = 0
    for old, new in zip(old_rows, new_rows, strict=True):
        assert all(old[k] == new[k] for k in ['id','unit','text','gold_key','reachable','source_label_resolved','boundary'])
        doc = doc_counts.setdefault(old['document'], Counter())
        selected, accepts, probabilities = [], [], []
        for label, row, gate in [('p21', old, baseline_gate), ('p160', new, new_gate)]:
            d = row['decision']
            a = gate.decide(row['raw'], d, row['search_complete'], row['encodable'])
            accept = bool(a['accepted'] and row['boundary']['allowed'])
            category = 'unknown' if not row['source_label_resolved'] else 'correct' if row['correct'] else 'mismatch'
            counts[label+'_accepted'] += accept
            counts[label+'_accepted_'+category] += accept
            counts[label+'_selected_correct'] += row['correct']
            doc[label+'_selected_correct'] += row['correct']
            doc[label+'_accepted_'+category] += accept
            selected.append(d['path']['key'] if d else None)
            accepts.append(accept)
            probabilities.append(a.get('risk_score') if row['boundary']['allowed'] else None)
        counts['known_unreachable_reference'] += bool(old['source_label_resolved'] and not old['reachable'])
        counts['unknown_reference'] += not old['source_label_resolved']
        counts['incomplete_search'] += not old['search_complete']
        counts['boundary_blocked'] += not old['boundary']['allowed']
        counts['reachable_known'] += bool(old['source_label_resolved'] and old['reachable'])
        gain = bool(old['reachable'] and not old['correct'] and new['correct'])
        loss = bool(old['reachable'] and old['correct'] and not new['correct'])
        counts['selection_gains'] += gain
        counts['selection_losses'] += loss
        doc['selection_gains'] += gain
        doc['selection_losses'] += loss
        lost_correct = bool(accepts[0] and old['correct'] and not (accepts[1] and new['correct']))
        gained_correct = bool(accepts[1] and new['correct'] and not (accepts[0] and old['correct']))
        counts['lost_old_correct_accepts'] += lost_correct
        counts['gained_correct_accepts'] += gained_correct
        counts['lost_correct_accepts_with_unchanged_A3_scores'] += bool(lost_correct and not new['p160_score_changed'])
        old_wrong = bool(accepts[0] and old['source_label_resolved'] and not old['correct'])
        new_wrong = bool(accepts[1] and new['source_label_resolved'] and not new['correct'])
        counts['removed_wrong_accepts'] += old_wrong and not new_wrong
        counts['added_wrong_accepts'] += new_wrong and not old_wrong
        counts['lost_correct_accept_wrong_new_path'] += lost_correct and not new['correct']
        counts['lost_correct_accept_correct_but_rejected'] += lost_correct and new['correct']
        if selected[0] != selected[1] or accepts[0] != accepts[1]:
            changes.append({'id': old['id'], 'unit': old['unit'], 'document': old['document'], 'raw': old['raw'],
                'text': old['text'], 'gold_key': old['gold_key'], 'old_key': selected[0], 'new_key': selected[1],
                'old_correct': old['correct'], 'new_correct': new['correct'], 'old_accepted': accepts[0],
                'new_accepted': accepts[1], 'reachable': old['reachable'], 'in_scope': new['p160_in_scope'],
                'score_changed': new['p160_score_changed'], 'selection_gain': gain, 'selection_loss': loss})
        risk.append((probabilities[1], new))
    curve = []
    # Descriptive fixed grid; DEV is never used to select a threshold.
    for threshold in [0.0, 0.5, 0.75, 0.9, 0.95, 0.99, 1.0]:
        accepted = [r for p, r in risk if p is not None and p >= threshold]
        correct = sum(r['correct'] for r in accepted)
        unknown = sum(not r['source_label_resolved'] for r in accepted)
        curve.append({'threshold': threshold, 'accepted': len(accepted), 'correct': correct,
                      'unknown': unknown, 'mismatch': len(accepted)-correct-unknown,
                      'coverage': len(accepted)/max(1, len(new_rows))})
    return {'scope': 'REUSED_DEV_RUNTIME_UNITS_NOT_INDEPENDENT_TEST', 'counts': dict(counts),
            'per_document': {d: dict(c) for d, c in doc_counts.items()}, 'changes': changes,
            'diagnostic_risk_coverage_grid_not_threshold_selection': curve}
