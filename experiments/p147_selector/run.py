"""CPU-only cached audit; unique outputs, bounded scope, no training/network."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parent


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


def cached_audit():
    from a23.gate_p147 import select_context, veto_reason
    rows = json.loads((ROOT/'experiments/p145_ufakzeka/data/observations.json').read_text(encoding='utf8'))
    counts = Counter(); changes = []
    for row in rows:
        obs = row['observation']; selection = select_context(obs['text'], obs['words'])
        counts['contexts'] += 1
        counts['semantic_'+selection['status']] += 1
        for word in obs['words']:
            evidence = selection['targets'].get(str(word['start']))
            if not evidence:
                continue
            counts['targets'] += 1
            key = word['accepted_key']
            if key is None:
                counts['baseline_fallback'] += 1
                continue
            counts['baseline_accepted'] += 1
            reason = veto_reason(key, evidence)
            if reason:
                counts[reason] += 1
                changes.append({'id': row['id'], 'text': obs['text'], 'raw': word['raw'],
                                'old_key': key, 'reason': reason, 'allowed_keys': evidence['allowed_keys']})
            else:
                counts['retained_accepted'] += 1
    return {'kind': 'REUSED_SYNTHETIC_RULE_CONSISTENCY_NOT_ACCURACY', 'counts': dict(counts), 'changes': changes}


def natural_audit(model):
    from a23.gate_p147 import raw_scope, select_context, inventory, veto_reason
    counts = Counter(); contexts = {}; changes = []
    path = ROOT/'results_architecture_p21/dev-aligned-units.jsonl.gz'
    with gzip.open(path, 'rt', encoding='utf8') as stream:
        for line in stream:
            row = json.loads(line); counts['units'] += 1
            text = row['text']
            if text not in contexts:
                _, scoped = raw_scope(text)
                contexts[text] = select_context(text, inventory(text, model.analyzer, model.codec)) if scoped else None
            selection = contexts[text]
            if selection and selection['targets']:
                counts['units_in_supported_context'] += 1
            evidence = selection['targets'].get(str(row['start'])) if selection else None
            decision = row['decision']
            admission = model.base_gate.decide(row['raw'], decision, row['search_complete'], row['encodable'])
            accepted = admission['accepted'] and row['boundary']['allowed']
            category = 'unresolved' if not row['source_label_resolved'] else 'correct' if row['correct'] else 'wrong'
            counts['baseline_accepted_'+category] += int(accepted)
            reason = veto_reason(decision['path']['key'], evidence) if decision else None
            retained = accepted and not reason
            counts['p147_accepted_'+category] += int(retained)
            counts['unreachable'] += int(not row['reachable'])
            if accepted and reason:
                counts['removed_'+category] += 1
                changes.append({'id': row['id'], 'text': text, 'raw': row['raw'],
                                'reason': reason, 'label_category': category})
    counts['distinct_texts'] = len(contexts)
    counts['supported_distinct_texts'] = sum(bool(c and c['targets']) for c in contexts.values())
    return {'kind': 'REUSED_NATURAL_DEV_SEMI_AUTOMATIC_LABELS_NOT_INDEPENDENT_TEST',
            'counts': dict(counts), 'changes': changes}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, help='Optional UTF-8 text file, one sentence per line')
    args = parser.parse_args()
    started = time.monotonic()
    run = BASE/'runs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    run.mkdir(parents=True, exist_ok=False)

    def log(message):
        print(message, flush=True)
        with (run/'run.log').open('a', encoding='utf8') as stream:
            stream.write(message+'\n')

    def status(state, phase):
        save(run/'status.json', {'state': state, 'phase': phase, 'elapsed_seconds': round(time.monotonic()-started, 2)})

    sources = ['a23/gate_p147.py', 'experiments/p147_selector/run.py', 'experiments/p147_selector/checks.py',
               'experiments/p145_ufakzeka/p143_resolver.py', 'experiments/p145_ufakzeka/data/observations.json',
               'results_architecture_p21/dev-aligned-units.jsonl.gz', 'releases/p21-stable/lock.json']
    try:
        from stable_p21 import verify_lock, digest
        status('RUNNING', 'verify'); log('P147 CPU denetimi. Cikti: '+str(run))
        lock = verify_lock(); hashes = {p: digest(ROOT/p) for p in sources}
        from a23.gate_p147 import Tokenizer
        from experiments.p147_selector.checks import run_checks
        model = Tokenizer()
        status('RUNNING', 'diagnostics'); log('Kisa karsi ornekler ve P21 esdegerligi denetleniyor.')
        checks = run_checks(model); save(run/'checks.json', checks)
        status('RUNNING', 'cached_audit'); cached = cached_audit(); save(run/'cached-audit.json', cached)
        status('RUNNING', 'natural_dev'); log('Mevcut DEV onbellegi taraniyor; egitim yapilmiyor.')
        natural = natural_audit(model); save(run/'natural-dev.json', natural)
        if args.input:
            input_path = args.input.resolve()
            text = input_path.read_text(encoding='utf-8-sig')
            sentences = [s.strip() for s in text.splitlines() if s.strip()]
            if len(sentences) > 500 or any(len(s) > 2000 for s in sentences):
                raise ValueError('P147_INPUT_LIMIT: maximum 500 sentences, 2000 characters each')
            status('RUNNING', 'user_sentences')
            with (run/'user-sentences.jsonl').open('x', encoding='utf8') as stream:
                for sentence in sentences:
                    stream.write(json.dumps(model.analyze_sentence(sentence), ensure_ascii=False)+'\n')
            save(run/'input-receipt.json', {'path': str(input_path), 'sha256': digest(input_path), 'sentences': len(sentences)})
        verify_lock()
        assert hashes == {p: digest(ROOT/p) for p in sources}, 'P147_INPUT_CHANGED_DURING_RUN'
        counts = cached['counts']; nc = natural['counts']
        summary = '\n'.join([
            'P147 tamamlandi. Egitim/GPU/API kullanilmadi.',
            f"P21: {len(lock['files_sha256'])} kilitli dosya degismedi; A3 ayni; yeni A2 yalniz veto eder.",
            f"Tani cumlesi: {checks['diagnostic_sentences']}; bozuk/eksik girdi denetimi: 3; hepsi gecti.",
            f"120 eski sentetik baglamda celiski vetosu: {counts.get('P147_CONTEXT_CONTRADICTION',0)}; belirsizlik vetosu: {counts.get('P147_CONTEXT_AMBIGUOUS',0)}.",
            f"Korunan hedef kabulu: {counts.get('retained_accepted',0)}; eski BPE: {counts.get('baseline_fallback',0)}. Bu dogruluk olcumu degildir.",
            f"Dogal DEV: {nc['units']} birim; kapsam ici farkli metin: {nc['supported_distinct_texts']}.",
            f"DEV dogru kabul: {nc['baseline_accepted_correct']} -> {nc['p147_accepted_correct']}; yanlis kabul: {nc['baseline_accepted_wrong']} -> {nc['p147_accepted_wrong']}.",
            'Bu dar deney genel secici basarisi veya bagimsiz test sonucu degildir. Kararli giris hala P21.',
        ])+'\n'
        (run/'SONUC.txt').write_text(summary, encoding='utf8')
        save(run/'receipt.json', {'status': 'COMPLETE', 'sources_sha256': hashes,
             'a1_contract_id': model.a1_contract_id, 'scorer_id': model.scorer.model_id,
             'gate_id': model.gate.model_id, 'base_gate_id': model.base_gate.model_id,
             'a3_changed': False, 'a2_refitted': False, 'new_rule_veto_only': True,
             'sealed_test_used': False, 'production_selected': False,
             'elapsed_seconds': round(time.monotonic()-started, 2)})
        status('COMPLETE', 'done'); log(summary)
        (BASE/'SON_KOSU.txt').write_text(str(run)+'\n', encoding='utf8')
    except BaseException:
        status('FAILED', 'error'); log(traceback.format_exc())
        raise


if __name__ == '__main__':
    main()
