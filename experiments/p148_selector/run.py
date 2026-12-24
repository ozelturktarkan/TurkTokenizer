"""One fixed CPU experiment: reuse proposals, refit A2, report DEV regressions."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import json
import math
from pathlib import Path
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


def rows(split):
    with gzip.open(ROOT/f'results_architecture_p21/{split}-aligned-units.jsonl.gz', 'rt', encoding='utf8') as f:
        return [json.loads(line) for line in f]


def equivalent(a, b):
    if isinstance(a, float) and isinstance(b, (float, int)):
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-10)
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(equivalent(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(equivalent(x, y) for x, y in zip(a, b))
    return a == b


def predict(source, baseline, scorer):
    from a23.model_p148 import in_scope
    from a23.runtime import checked_ranker
    from candidates_p21 import encodable
    from context_p21 import prepare_text
    from r5.lexicon import lower
    ranker = checked_ranker(scorer)
    output = []; changes = []; counts = Counter(units=len(source)); plans = {}
    for row in source:
        # The only new feature concerns bare bu. All other score vectors are identical.
        if lower(row['raw']) != 'bu':
            output.append(row); continue
        text = row['text']
        if text not in plans:
            plans[text] = prepare_text(text)
        plan = plans[text]; unit = plan.units[row['unit']]
        assert (unit.start, unit.end, text[unit.start:unit.end]) == (row['start'], row['end'], row['raw'])
        words = plan.words(unit)
        if not in_scope(words, unit.index):
            output.append(row); continue
        counts['scoped_units'] += 1
        native = baseline.analyzer.candidates(row['raw'])
        old = baseline.ranker.choose(words, unit.index, native['paths'], baseline.codec)
        if not equivalent(old, row['decision']):
            raise ValueError('P148_CACHED_BASELINE_MISMATCH:'+row['id'])
        assert row['search_complete'] == native['search_complete']
        decision = ranker.choose(words, unit.index, native['paths'], baseline.codec)
        new = {**row, 'decision': decision,
               'correct': bool(row['gold_key'] and decision and decision['path']['key'] == row['gold_key']),
               'encodable': bool(decision and encodable(decision['path'], baseline.codec))}
        output.append(new)
        if not equivalent(old, decision):
            counts['score_changed_units'] += 1
            key_changed = old['path']['key'] != decision['path']['key']
            counts['selected_path_changed'] += int(key_changed)
            counts['reference_selection_gained'] += int(new['correct'] and not row['correct'])
            counts['reference_selection_lost'] += int(row['correct'] and not new['correct'])
            changes.append({'id': row['id'], 'unit': row['unit'], 'text': text, 'raw': row['raw'],
                'old_key': old['path']['key'], 'new_key': decision['path']['key'],
                'old_correct': row['correct'], 'new_correct': new['correct'], 'reference_key': row['gold_key'],
                'old_score': old['score'], 'new_score': decision['score'],
                'old_margin': old['margin'], 'new_margin': decision['margin']})
    return output, {'counts': dict(counts), 'changes': changes}


def compare(old_rows, new_rows, old_gate, new_gate):
    counts = Counter(); changes = []; by_id = {}
    for old, new in zip(old_rows, new_rows, strict=True):
        assert all(old[k] == new[k] for k in ('id','unit','text','gold_key','reachable','boundary','source_label_resolved'))
        accepted = []
        for label, row, gate in [('p21', old, old_gate), ('p148', new, new_gate)]:
            gate_result = gate.decide(row['raw'], row['decision'], row['search_complete'], row['encodable'])
            a = bool(gate_result['accepted'] and row['boundary']['allowed']); accepted.append(a)
            category = 'unknown' if not row['source_label_resolved'] else 'correct' if row['correct'] else 'mismatch'
            counts[label+'_accepted_'+category] += int(a)
            counts[label+'_accepted'] += int(a)
            counts[label+'_selected_correct'] += int(row['correct'])
        old_key = old['decision']['path']['key'] if old['decision'] else None
        new_key = new['decision']['path']['key'] if new['decision'] else None
        counts['units'] += 1
        counts['unreachable_reference'] += int(not old['reachable'])
        if accepted[0] and not accepted[1]:
            counts['lost_old_correct_accepts' if old['correct'] else 'removed_old_other_accepts'] += 1
        if accepted[1] and not accepted[0]:
            counts['gained_new_correct_accepts' if new['correct'] else 'added_new_other_accepts'] += 1
        record = {'id': old['id'], 'unit': old['unit'], 'raw': old['raw'], 'text': old['text'],
                  'old_key': old_key, 'new_key': new_key, 'old_accepted': accepted[0], 'new_accepted': accepted[1],
                  'old_reference_agreement': old['correct'], 'new_reference_agreement': new['correct']}
        by_id[(old['id'],old['raw'],old['start'])] = record
        if accepted[0] != accepted[1] or old_key != new_key:
            changes.append(record)
    return {'kind': 'REUSED_DEV_UNCHANGED_SEMI_AUTOMATIC_REFERENCES', 'counts': dict(counts), 'changes': changes}, by_id


def runtime_checks(model, baseline):
    from a23.runtime import Tokenizer
    from a23.model_p148 import DET, PRON
    from turktokenizer import load_selected
    stable = load_selected()
    positives = ['Olay bu ...', 'Sorun bu.', 'Sebebi bu!', 'Aradığın bu?', 'Benim söylediğim bu.']
    negatives = ['Bu kitap güzel.', 'Sorun bu kitap.', 'Bu.', 'Sorun bu:', 'Bu kitap mı?',
                 'Sorun "bu".', 'Sorun bu https://example.com', 'Sorun bu, çözüm başka.',
                 'Olay bu', 'Bu çocuk geldi.']
    records = []
    for text in positives+negatives:
        before = baseline.analyze_sentence(text); after = model.analyze_sentence(text)
        assert before['input_ids'] == stable.encode(text), ('P21_BASE_CHANGED',text)
        assert model.decode(after['input_ids']) == text
        new_bu = [s for s in after['spans'] if s['raw'].lower() == 'bu']
        if text in positives:
            assert new_bu and all(s['proposal']['path']['key'] == PRON for s in new_bu), text
        else:
            assert all(a['proposal'] == b['proposal'] for a,b in zip(before['spans'],after['spans'],strict=True)), text
        for span in after['spans']:
            if span['accepted_path']:
                keys = {p['key'] for p in model.analyzer.candidates(span['raw'])['paths']}
                assert span['accepted_path']['key'] in keys
        records.append({'text':text, 'expected': 'PRON' if text in positives else 'unchanged_A3',
                        'bu_routes':[s['route'] for s in new_bu]})
    try:
        Tokenizer(model.scorer, baseline.gate)
    except ValueError as error:
        assert str(error) == 'A2_A3_MODEL_PAIR_MISMATCH'
    else:
        raise AssertionError('OLD_GATE_ACCEPTED_NEW_SCORER')
    return {'passed':True, 'authored_sentences':len(records), 'old_gate_rejected':True, 'cases':records}


def main():
    parser = argparse.ArgumentParser(); parser.parse_args()
    started = time.monotonic()
    out = BASE/'runs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out.mkdir(parents=True, exist_ok=False)
    def status(phase, state='RUNNING'):
        message = {'state': state, 'phase': phase, 'elapsed_seconds': round(time.monotonic()-started,2)}
        save(out/'status.json', message)
        with (out/'run.log').open('a',encoding='utf8') as stream:
            stream.write(json.dumps(message)+'\n')
        print(message, flush=True)
    try:
        status('verify_and_load')
        from stable_p21 import verify_lock, digest
        from a23.runtime import Tokenizer
        from a23.model_p148 import Scorer, load_gate
        from training_controls.architecture_p21.calibrate import train_fixed
        files = ['a23/model_p148.py','experiments/p148_selector/run.py','experiments/p148_selector/protocol.json',
                 'experiments/p148_selector/review.jsonl', 'experiments/p148_selector/make_review.py',
                 'results_architecture_p21/calib-aligned-units.jsonl.gz',
                 'results_architecture_p21/dev-aligned-units.jsonl.gz',
                 'results_architecture_p21/admission-model.json','results_architecture_p21/full-frequencies.json',
                 'training_controls/architecture_p21/calibrate.py','training_controls/architecture_p21/gate_train.py',
                 'releases/p21-stable/lock.json']
        lock = verify_lock(); hashes = {p:digest(ROOT/p) for p in files}
        save(out/'preregister.json', {'protocol':read(BASE/'protocol.json'),'sources_sha256':hashes,
                                    'a1_contract_id':lock['a1_contract_id']})
        baseline = Tokenizer(); scorer = Scorer(baseline.scorer)
        cal = rows('calib'); dev = rows('dev')
        status('recompute_scoped_proposals')
        new_cal, cal_delta = predict(cal, baseline, scorer); save(out/'calib-proposals.json', cal_delta)
        new_dev, dev_delta = predict(dev, baseline, scorer); save(out/'dev-proposals.json', dev_delta)
        print({'CALIB':cal_delta['counts'],'DEV':dev_delta['counts']},flush=True)
        status('fit_new_A2')
        original = read(ROOT/'results_architecture_p21/admission-model.json')
        fit_docs = set(original['fit_documents']); threshold_docs = set(original['threshold_documents'])
        assert not fit_docs & threshold_docs
        assert {r['document'] for r in cal} == fit_docs | threshold_docs
        frequencies = read(ROOT/'results_architecture_p21/full-frequencies.json')
        anchor, fitted = train_fixed(new_cal, frequencies, lambda d: 'fit' if d in fit_docs else 'threshold')
        save(out/'baseline-fit.json', anchor)
        fitted.update(version='P148-REFITTED-A2-1', scorer_id=scorer.model_id,
            a1_contract_id=scorer.a1_contract_id, dependencies_sha256=hashes,
            production_selected=False, score_is_calibrated_probability=False,
            scope='NEW_A3_ORIGINAL_CALIB_LABELS_AND_DOCUMENT_SPLIT')
        save(out/'admission-model.json', fitted)
        gate = load_gate(scorer,out)
        status('evaluate_unchanged_DEV')
        comparison, by_id = compare(dev,new_dev,baseline.gate,gate)
        save(out/'comparison.json',comparison)
        review = [json.loads(line) for line in (BASE/'review.jsonl').read_text(encoding='utf8').splitlines()]
        reviewed = [{**r, 'experiment':by_id[(r['id'],r['raw'],r['start'])]} for r in review]
        save(out/'review-comparison.json',reviewed)
        status('runtime_and_binding_checks')
        model = Tokenizer(scorer,gate)
        save(out/'checks.json',runtime_checks(model,baseline))
        verify_lock(); assert hashes == {p:digest(ROOT/p) for p in files}, 'P148_SOURCE_CHANGED'
        save(out/'receipt.json', {'status':'COMPLETE','sources_sha256':hashes,
             'a1_contract_id':scorer.a1_contract_id,'scorer_id':scorer.model_id,'gate_id':gate.model_id,
             'threshold':fitted['threshold'],'fit_documents':len(fit_docs),'threshold_documents':len(threshold_docs),
             'a2_refitted':True,'labels_changed':False,'sealed_used':False,'production_selected':False,
             'elapsed_seconds':round(time.monotonic()-started,2),'locked_files_verified':len(lock['files_sha256'])})
        (BASE/'LATEST_COMPLETE.txt').write_text(str(out)+'\n',encoding='utf8')
        print(json.dumps({'counts':comparison['counts'],'threshold':fitted['threshold'],'output':str(out)},ensure_ascii=False),flush=True)
        status('done','COMPLETE')
    except BaseException:
        status('error','FAILED')
        with (out/'run.log').open('a',encoding='utf8') as stream:
            stream.write(traceback.format_exc())
        raise


if __name__ == '__main__':
    main()
