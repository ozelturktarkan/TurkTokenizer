"""Reuse proven-inactive P21 rows; rescore possible activations and fixed guards."""
from collections import Counter
import json
import time
from a23.runtime import checked_ranker
from experiments.p148_selector.run import equivalent
from experiments.p166_pair_local.rules import possibly_active


class FixedScores:
    def __init__(self, inputs, scores):
        self.inputs, self.scores = inputs, scores

    def score(self, words, index, keys):
        assert (words, index, keys) == self.inputs
        return self.scores


def predict(rows, scorer, provider, codec, forced, tick, label):
    from context_p21 import prepare_text
    from boundary_p21 import boundaries
    from candidates_p21 import encodable
    result, ledger, plans = [], [], {}
    counts = Counter(units=len(rows))
    started = time.monotonic()
    for index, row in enumerate(rows):
        key = (row['id'], row['unit'])
        active = possibly_active(row['decision'])
        new = dict(row, p166_score_changed=False)
        if active or key in forced:
            before = time.monotonic()
            if row['text'] not in plans:
                plan = prepare_text(row['text'])
                plans[row['text']] = plan, boundaries(plan)
            plan, boundary = plans[row['text']]
            unit = plan.units[row['unit']]
            assert (unit.start, unit.end, plan.text[unit.start:unit.end]) == (row['start'], row['end'], row['raw'])
            assert equivalent(boundary[row['unit']], row['boundary'])
            native = provider.candidates(row['raw'])
            keys = tuple(sorted({p['key'] for p in native['paths']}))
            assert native['search_complete'] == row['search_complete']
            assert bool(row['gold_key'] and row['gold_key'] in keys) == row['reachable']
            inputs = (tuple(plan.words(unit)), unit.index, keys)
            old_scores = scorer.base.score(*inputs)
            new_scores = scorer.transform(keys, old_scores)
            old = checked_ranker(FixedScores(inputs, old_scores)).choose(inputs[0], inputs[1], native['paths'], codec)
            assert equivalent(old, row['decision']), ('P166_CACHED_P21_CHANGED', key)
            decision = checked_ranker(FixedScores(inputs, new_scores)).choose(inputs[0], inputs[1], native['paths'], codec)
            changed = old_scores.total != new_scores.total
            assert not changed or active, ('P166_PREFILTER_FALSE_NEGATIVE', key)
            new.update(decision=decision, p166_score_changed=changed,
                       correct=bool(row['gold_key'] and decision and decision['path']['key'] == row['gold_key']),
                       encodable=bool(decision and encodable(decision['path'], codec)))
            if not changed:
                assert equivalent(decision, old)
            counts['rescored'] += 1
            counts['rule_activated'] += changed
            ledger.append({'id': key[0], 'unit': key[1], 'raw': row['raw'], 'text': row['text'],
                           'forced_control': key in forced, 'rule_activated': changed,
                           'keys': keys, 'P21': {'total': old_scores.total, 'local': old_scores.local, 'context': old_scores.context},
                           'P166': {'total': new_scores.total, 'local': new_scores.local, 'context': new_scores.context},
                           'P21_key': old['path']['key'] if old else None,
                           'P166_key': decision['path']['key'] if decision else None,
                           'elapsed_seconds': time.monotonic()-before})
            if counts['rescored'] <= 8:
                tick(label+'_initial_cost', rescored=counts['rescored'], elapsed_seconds_so_far=time.monotonic()-started)
        else:
            counts['cached_proven_inactive'] += 1
        result.append(new)
        if (index+1) % 2048 == 0 or index+1 == len(rows):
            tick(label, done=index+1, total=len(rows), **dict(counts))
    return result, ledger, dict(counts)


def compare(old_rows, new_rows, baseline_gate, pilot_gate):
    counts = Counter(units=len(old_rows))
    for arm in ('p21', 'p166'):
        for metric in ('selected_correct', 'accepted', 'accepted_correct', 'accepted_mismatch', 'accepted_unknown'):
            counts[arm+'_'+metric] = 0
    changes, all_units, documents = [], [], {}
    for old, new in zip(old_rows, new_rows, strict=True):
        assert all(old[k] == new[k] for k in ('id','unit','text','gold_key','reachable','source_label_resolved','boundary'))
        detail = {k: old[k] for k in ('id','unit','document','raw','text','gold_key','reachable','source_label_resolved')}
        for arm, row, gate in (('p21',old,baseline_gate), ('p166',new,pilot_gate)):
            decision = row['decision']
            acceptance = gate.decide(row['raw'], decision, row['search_complete'], row['encodable'])
            accepted = bool(acceptance['accepted'] and row['boundary']['allowed'])
            category = 'unknown' if not row['source_label_resolved'] else 'correct' if row['correct'] else 'mismatch'
            detail[arm] = {'key': decision['path']['key'] if decision else None,
                           'correct': row['correct'], 'accepted': accepted, 'gate': acceptance,
                           'boundary_allowed': row['boundary']['allowed']}
            counts[arm+'_selected_correct'] += row['correct']
            counts[arm+'_accepted'] += accepted
            counts[arm+'_accepted_'+category] += accepted
        a,b = detail['p21'],detail['p166']
        gain = bool(old['reachable'] and not a['correct'] and b['correct'])
        loss = bool(old['reachable'] and a['correct'] and not b['correct'])
        lost = bool(a['correct'] and a['accepted'] and not (b['correct'] and b['accepted']))
        gained = bool(b['correct'] and b['accepted'] and not (a['correct'] and a['accepted']))
        old_wrong = bool(old['source_label_resolved'] and a['accepted'] and not a['correct'])
        new_wrong = bool(old['source_label_resolved'] and b['accepted'] and not b['correct'])
        events = {'selection_gains':gain, 'selection_losses':loss,
                  'lost_correct_accepts':lost, 'gained_correct_accepts':gained,
                  'added_wrong_accepts':new_wrong and not old_wrong,
                  'removed_wrong_accepts':old_wrong and not new_wrong,
                  'lost_correct_accepts_unchanged_A3':lost and not new['p166_score_changed'],
                  'path_changes':a['key'] != b['key'], 'acceptance_changes':a['accepted'] != b['accepted']}
        for field,value in events.items():
            counts[field] += value
            documents.setdefault(old['document'],Counter())[field] += value
        counts['known_unreachable_reference'] += bool(old['source_label_resolved'] and not old['reachable'])
        counts['unknown_reference'] += not old['source_label_resolved']
        detail.update(events, score_changed=new['p166_score_changed'])
        all_units.append(detail)
        if events['path_changes'] or events['acceptance_changes']:
            changes.append(detail)
    return {'counts':dict(counts), 'per_document':{k:dict(v) for k,v in documents.items()},
            'changes':changes, 'scope':'REUSED_DEV_SOURCE_AGREEMENT_NOT_INDEPENDENT_TEST'}, all_units


def control_report(groups, units):
    by_id = {(r['id'],r['unit']):r for r in units}
    result = {}
    for name, records in groups.items():
        rows = []
        for source in records:
            detail = dict(by_id[source['id'],source['unit']])
            detail['review_authority'] = 'PRIOR_ASSISTANT_REVIEW_NOT_INDEPENDENT_HUMAN_GOLD'
            detail['eligible_for_training'] = False
            detail['prior_review'] = {k:source[k] for k in (
                'category','reason','review_status','linguistic_reading','negative_evidence_limit',
                'source_key_unchanged','P21_key') if k in source}
            if name in ('adj59','noun45'):
                assert detail['p21']['key'] == source['P21_key'] and detail['p21']['correct']
            rows.append(detail)
        result[name] = {'units':len(rows),
                       'p21_selected_correct':sum(r['p21']['correct'] for r in rows),
                       'p166_selected_correct':sum(r['p166']['correct'] for r in rows),
                       'p21_accepted_correct':sum(r['p21']['accepted'] and r['p21']['correct'] for r in rows),
                       'p166_accepted_correct':sum(r['p166']['accepted'] and r['p166']['correct'] for r in rows),
                       'selection_losses':sum(r['selection_losses'] for r in rows),
                       'lost_correct_accepts':sum(r['lost_correct_accepts'] for r in rows),
                       'added_wrong_accepts':sum(r['added_wrong_accepts'] for r in rows), 'rows':rows}
    return result
