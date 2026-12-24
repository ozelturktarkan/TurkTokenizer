"""Prepare a small review queue from existing DEV; never create training labels."""
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True


def main():
    from a23.runtime import P21Scorer, p21_gate
    from stable_p21 import digest, verify_lock
    lock = verify_lock(); gate = p21_gate(P21Scorer(lock))
    source = ROOT/'results_architecture_p21/dev-aligned-units.jsonl.gz'
    destination = ROOT/'experiments/p147_selector/error-review'
    destination.mkdir(exist_ok=False)
    rows = []; families = Counter(); reachable_families = Counter()
    with gzip.open(source, 'rt', encoding='utf8') as stream:
        for line in stream:
            row = json.loads(line)
            if row['correct'] or not row['source_label_resolved'] or not row['boundary']['allowed']:
                continue
            admission = gate.decide(row['raw'], row['decision'], row['search_complete'], row['encodable'])
            if not admission['accepted']:
                continue
            selected = json.loads(row['decision']['path']['key']); gold = json.loads(row['gold_key'])
            if selected[0] != gold[0]:
                family = 'ROOT_DISAGREEMENT'
            elif (selected[1], selected[3]) != (gold[1], gold[3]):
                family = f'POS:{selected[1]}>{selected[3]} / {gold[1]}>{gold[3]}'
            else:
                left = '+'.join(e[0] for e in selected[2]) or 'NONE'
                right = '+'.join(e[0] for e in gold[2]) or 'NONE'
                family = left+' / '+right
            families[family] += 1
            reachable_families[family] += int(row['reachable'])
            rows.append({'id': row['id'], 'document': row['document'], 'text': row['text'],
                'raw': row['raw'], 'start': row['start'], 'end': row['end'], 'family': family,
                'reference_reachable': row['reachable'], 'selected_key': row['decision']['path']['key'],
                'cached_reference_key': row['gold_key'], 'risk_score': admission.get('risk_score'),
                'review_status': 'UNREVIEWED_SEMI_AUTOMATIC_REFERENCE_DISAGREEMENT',
                'eligible_as_training_label': False})
    queue = []; used = set(); documents = Counter()
    by_family = defaultdict(list)
    for row in rows:
        if row['reference_reachable']:
            by_family[row['family']].append(row)
    # Round-robin across common confusions; cap repeats from one document.
    for depth in range(20):
        for family, _ in reachable_families.most_common():
            options = [r for r in by_family[family] if r['id'] not in used and documents[r['document']] < 2]
            if options and len(queue) < 20:
                item = options[0]; queue.append(item); used.add(item['id']); documents[item['document']] += 1
    for name, data in [('all-disagreements.jsonl', rows), ('review-first-20.jsonl', queue)]:
        with (destination/name).open('x', encoding='utf8') as stream:
            for row in data:
                stream.write(json.dumps(row, ensure_ascii=False)+'\n')
    summary = {'kind': 'REUSED_DEV_REVIEW_QUEUE_NOT_GOLD_OR_TRAINING_DATA',
        'accepted_reference_disagreements': len(rows),
        'reference_reachable': sum(r['reference_reachable'] for r in rows),
        'reference_unreachable_not_selector_error': sum(not r['reference_reachable'] for r in rows),
        'review_queue_size': len(queue), 'families': families.most_common(),
        'reachable_families': reachable_families.most_common(), 'sealed_used': False,
        'a1_contract_id': lock['a1_contract_id'], 'source_sha256': digest(source),
        'script_sha256': digest(Path(__file__))}
    (destination/'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('families','reachable_families')}, ensure_ascii=False))
    print('Top reachable families:', summary['reachable_families'][:6])


if __name__ == '__main__':
    main()
