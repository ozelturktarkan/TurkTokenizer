"""User-run CPU pilot: one fixed A3 rule, one newly fitted A2, no neural training."""
import argparse
import ast
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timezone
import gzip
import json
import os
from pathlib import Path
import sys
import time
import traceback

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
from stable_p21 import digest, verify_lock
from experiments.p162_id_selector.io_guard import atomic_json, publish_status

REVIEW = ROOT / 'experiments/p165_weight_edit/reviews'
SPLIT = ROOT / 'experiments/p162_id_selector/runs/20261127T175648228748Z/split-audit.json'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def records(path):
    with gzip.open(path, 'rt', encoding='utf8') as stream:
        return [json.loads(line) for line in stream]


def save_rows(path, rows):
    with gzip.open(path, 'wt', encoding='utf8', compresslevel=3) as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(',', ':'))+'\n')


def groups():
    active = read(REVIEW/'baseline-12-counterreview-20261127/active-focus.json')
    nouns = read(REVIEW/'active-four-score-audit-20261127/noun-controls.json')
    adj = read(REVIEW/'selector-errors-20261127/micro-regression-guards.json')
    targets = [r for r in active if (r['id'],r['unit']) in {('3.121.16',4),('3.121.18',4)}]
    assert (len(active),len(targets),len(adj),len(nouns)) == (4,2,59,45)
    return {'radikal2':targets, 'adj59':adj, 'noun45':nouns,
            'remaining2':[r for r in active if r not in targets],
            'counterevidence':read(REVIEW/'baseline-12-counterreview-20261127/counterevidence.json')}


def verify():
    for path in [*BASE.glob('*.py'), ROOT/'a23/model_p166.py']:
        ast.parse(path.read_text(encoding='utf8'))
    from experiments.p166_pair_local.check_rules import check
    checks = check()
    lock = verify_lock()
    receipt = read(BASE/'preparation-receipt.json')
    for name, expected in receipt['sources_sha256'].items():
        if digest(ROOT/name) != expected:
            raise ValueError('P166_SOURCE_CHANGED:'+name)
    parent = ROOT/'experiments/p165_weight_edit/runs/20261127T183205843593Z'
    for name, expected in read(parent/'receipt.json')['outputs_sha256'].items():
        if digest(parent/name) != expected:
            raise ValueError('P166_PARENT_RESULT_CHANGED:'+name)
    groups()
    return {'P21_files':len(lock['files_sha256']), 'pinned_sources':len(receipt['sources_sha256']), **checks}


def execute(out, tick):
    tick('verify_sources_frozen_P21_and_rule_contract')
    verification = verify()
    from a23.runtime import Tokenizer
    from a23.model_p166 import Scorer, load_gate
    from experiments.p166_pair_local.rules import VERSION, possibly_active
    from experiments.p166_pair_local.evaluate import predict, compare, control_report
    from training_controls.architecture_p21.data import load_provider
    from training_controls.architecture_p21.calibrate import train_fixed, unit_summary
    from context_p21 import prepare_text, signature
    folder = ROOT/'results_architecture_p21'
    tick('read_frozen_CALIB_DEV_and_document_split')
    audit = read(SPLIT)
    docs = {name:set(values) for name,values in audit['documents'].items()}
    for i,a in enumerate(docs):
        for b in list(docs)[i+1:]:
            assert not docs[a] & docs[b], ('P166_DOCUMENT_OVERLAP',a,b)
    blocked, signatures = set(audit['blocked_contexts']), {}
    datasets = {}
    for split in ('calib','dev'):
        raw = records(folder/(split+'-aligned-units.jsonl.gz'))
        for r in raw:
            if r['text'] not in signatures:
                signatures[r['text']] = signature(prepare_text(r['text']))
        datasets[split] = [r for r in raw if signatures[r['text']] not in blocked]
    cal, dev = datasets['calib'],datasets['dev']
    assert (len(cal),len(dev)) == (27336,23119)
    assert {r['document'] for r in cal} == docs['fit'] | docs['threshold']
    assert {r['document'] for r in dev} == docs['assessment']
    sets = {role:{signatures[r['text']] for r in cal+dev if r['document'] in docs[role]}
            for role in ('fit','threshold','assessment')}
    assert not sets['fit'] & sets['threshold']
    assert not (sets['fit'] | sets['threshold']) & sets['assessment']
    control_groups = groups()
    forced = {(r['id'],r['unit']) for group in control_groups.values() for r in group}
    assert forced <= {(r['id'],r['unit']) for r in dev}
    atomic_json(out/'split-audit.json', {'documents':{k:sorted(v) for k,v in docs.items()},
        'calib_units':len(cal), 'dev_units':len(dev), 'blocked_signature_count':len(blocked),
        'exact_context_overlap':False, 'near_duplicate_guarantee':False,
        'control_rows_used_for_A2_fit_or_threshold':False, 'source_labels_changed':False,
        'scope':'REUSED_DEVELOPMENT_NOT_INDEPENDENT_TEST'})
    tick('load_CPU_P21_and_required_candidate_cache')
    wanted = {r['raw'] for r in cal+dev if possibly_active(r['decision']) or (r['id'],r['unit']) in forced}
    provider = load_provider(wanted)
    baseline = Tokenizer()
    scorer = Scorer(baseline.scorer)
    new_cal, cal_ledger, cal_counts = predict(cal,scorer,provider,baseline.codec,set(),tick,'CALIB')
    save_rows(out/'calib-proposals.jsonl.gz',new_cal)
    atomic_json(out/'calib-score-ledger.json',cal_ledger)
    tick('fit_new_model_specific_A2_on_CALIB_only')
    frequencies = read(folder/'full-frequencies.json')
    anchor,model = train_fixed(new_cal,frequencies,lambda d:'fit' if d in docs['fit'] else 'threshold')
    model.update(version='P166-PAIRED-A2-1', rule_version=VERSION, experiment='P166',
                 scorer_id=scorer.model_id, a1_contract_id=scorer.a1_contract_id,
                 dependencies_sha256=read(BASE/'preparation-receipt.json')['sources_sha256'],
                 scope='FIXED_CALIB_FIT_AND_THRESHOLD_NO_DEV_TUNING',
                 score_is_calibrated_probability=False, statistical_population_precision_guarantee=False,
                 production_promoted=False)
    atomic_json(out/'baseline-fit.json',anchor)
    atomic_json(out/'admission-model.json',model)
    gate = load_gate(scorer,out)
    try:
        Tokenizer(scorer,baseline.gate)
    except ValueError as exc:
        assert str(exc) == 'A2_A3_MODEL_PAIR_MISMATCH'
    else:
        raise AssertionError('P166_WRONG_A2_ACCEPTED')
    changed_support = {}
    support = {}
    for role in ('fit','threshold'):
        rs = [r for r in new_cal if r['document'] in docs[role]]
        changed = [r for r in rs if r['p166_score_changed']]
        changed_support[role] = {'units':len(changed),
            'documents':len({r['document'] for r in changed}),
            'source_correct':sum(r['correct'] for r in changed),
            'source_mismatch':sum(r['source_label_resolved'] and not r['correct'] for r in changed),
            'source_unknown':sum(not r['source_label_resolved'] for r in changed)}
        support[role] = unit_summary(rs,model,frequencies)
    support['rule_changed_subset'] = changed_support
    atomic_json(out/'calibration-support.json',support)
    new_dev, dev_ledger, dev_counts = predict(dev,scorer,provider,baseline.codec,forced,tick,'DEV')
    save_rows(out/'dev-proposals.jsonl.gz',new_dev)
    atomic_json(out/'dev-score-ledger.json',dev_ledger)
    tick('measure_new_A2_global_regressions_and_104_controls')
    comparison, units = compare(dev,new_dev,baseline.gate,gate)
    controls = control_report(control_groups,units)
    atomic_json(out/'comparison.json',comparison)
    atomic_json(out/'controls.json',controls)
    save_rows(out/'dev-admission-decisions.jsonl.gz',units)
    tick('runtime_pair_binding_and_lossless_smoke')
    pilot = Tokenizer(scorer,gate)
    texts = list(dict.fromkeys(r['text'] for r in control_groups['radikal2']+control_groups['remaining2']))
    texts += ['İletişim: https://example.com/a?q=1 ve test@example.com. 12:30\nYeni satır.']
    for text in texts:
        output = pilot.analyze_sentence(text)
        assert pilot.decode(output['input_ids']) == text
    verification = verify()
    atomic_json(out/'cost.json',{'device':'CPU', 'neural_training_steps':0,
        'rescored_CALIB':cal_counts, 'rescored_DEV':dev_counts,
        'initial_up_to_8_rescores_seconds':sum(r['elapsed_seconds'] for r in (cal_ledger+dev_ledger)[:8]),
        'automatic_time_budget':None, 'profile_is_observation_not_stop_gate':True})
    c = comparison['counts']
    guard_selection_ok = all(controls[n]['selection_losses']==0 for n in ('adj59','noun45'))
    guard_acceptance_ok = all(controls[n]['lost_correct_accepts']==0 for n in ('adj59','noun45'))
    observed_regression = bool(c['selection_losses'] or c['lost_correct_accepts'] or c['added_wrong_accepts'])
    return {'state':'COMPLETE', 'counts':c,
            'controls':{name:{k:v for k,v in data.items() if k!='rows'} for name,data in controls.items()},
            'guard_selection_preserved':guard_selection_ok, 'guard_correct_accepts_preserved':guard_acceptance_ok,
            'observed_global_regression':observed_regression,
            'verdict':'REGRESSION_REVIEW_REQUIRED' if observed_regression else 'NO_REGRESSION_OBSERVED_ON_REUSED_DEV',
            'threshold':model['threshold'], 'a3_model_id':scorer.model_id, 'a2_model_id':gate.model_id,
            'rule_changed_CALIB_support':changed_support,
            'a1_contract_id':scorer.a1_contract_id, 'new_A2_fitted':True, 'wrong_A2_rejected':True,
            'lossless_smoke_sentences':len(texts), 'verification':verification,
            'a3_training_steps':0, 'device':'CPU', 'sealed_test_read':False, 'production_changed':False,
            'source_labels_changed':False, 'assessment_scope':'REUSED_DEV_SOURCE_AGREEMENT_NOT_INDEPENDENT_TEST',
            'next_action':'READ_RESULTS_NO_AUTOMATIC_PROMOTION'}


class Tee:
    def __init__(self, terminal, log):
        self.terminal,self.log = terminal,log
    def write(self,s):
        self.log.write(s); self.log.flush()
        return self.terminal.write(s)
    def flush(self):
        self.log.flush(); self.terminal.flush()


def render(result):
    lines = ['# P166 Dar ADJ–NOUN pilotu','', 'Durum: '+result['state'],
             'P21 korunur. Tek kural, yeni A2; tekrar kullanılan DEV bağımsız test değildir.','']
    if result['state'] != 'COMPLETE':
        return '\n'.join(lines+[result['error'],'Ayrıntılar koşunun run.log dosyasında.'])+'\n'
    lines += ['| Ölçüm | P21 | P166 + yeni A2 |','|---|---:|---:|']
    for name in ('selected_correct','accepted_correct','accepted_mismatch','accepted_unknown','accepted'):
        lines.append(f"| {name} | {result['counts']['p21_'+name]} | {result['counts']['p166_'+name]} |")
    lines += ['', '| Kontrol | Doğru seçim P21 → P166 | Doğru kabul P21 → P166 |', '|---|---:|---:|']
    for name in ('radikal2','adj59','noun45','remaining2'):
        g=result['controls'][name]
        lines.append(f"| {name} | {g['p21_selected_correct']} → {g['p166_selected_correct']} / {g['units']} | {g['p21_accepted_correct']} → {g['p166_accepted_correct']} |")
    lines += ['', 'Gözlenen sonuç: '+result['verdict'],
              f"Toplam süre: {result['elapsed_seconds']:.1f} saniye. CPU; nöral eğitim yok.",
              'Seçim kazanç/kayıp: '+str(result['counts']['selection_gains'])+' / '+str(result['counts']['selection_losses']),
              'Kaybedilen doğru kabul: '+str(result['counts']['lost_correct_accepts']),
              'Yeni yanlış kabul: '+str(result['counts']['added_wrong_accepts']),
              'Kuralın değiştiği CALIB desteği: '+json.dumps(result['rule_changed_CALIB_support'],ensure_ascii=False),
              'Referans şüpheleri ve ek karşı örnekler controls.json içinde ayrı korunur.',
              'COMPLETE yalnız koşunun bitmesidir; otomatik başarı veya kararlı sürüme geçiş değildir.']
    return '\n'.join(lines)+'\n'


def launch():
    if (BASE/'LATEST_COMPLETE.txt').exists():
        print('P166 zaten tamamlandi. SONUC.md dosyasini oku; otomatik tekrar yok.')
        return 0
    lock = BASE/'RUNNING.lock'
    try:
        fd = os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:
        print('P166 RUNNING.lock mevcut; ikinci kosu baslatilmadi. Once mevcut kosuyu kontrol et.')
        return 2
    with os.fdopen(fd,'w') as stream:
        stream.write(str(os.getpid()))
    out = BASE/'runs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    started = time.monotonic()
    try:
        out.mkdir(parents=True)
        (BASE/'LATEST_RUN.txt').write_text(str(out)+'\n',encoding='utf8')
        with (out/'run.log').open('w',encoding='utf8') as log:
            with redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log)):
                def tick(phase, **details):
                    state = details.pop('state','RUNNING')
                    row = {'state':state,'phase':phase,'run':str(out),
                           'updated_utc':datetime.now(timezone.utc).isoformat(),
                           'elapsed_seconds':round(time.monotonic()-started,3), **details}
                    for path in (out/'status.json',BASE/'status.json'):
                        publish_status(path,row,lambda msg:print(msg,flush=True))
                    with (BASE/'GUNLUK.log').open('a',encoding='utf8') as stream:
                        stream.write(json.dumps(row,ensure_ascii=False)+'\n')
                    print(json.dumps(row,ensure_ascii=False),flush=True)
                try:
                    tick('starting')
                    result = execute(out,tick)
                except BaseException as exc:
                    traceback.print_exc()
                    result = {'state':'FAILED','error':str(exc),'error_type':type(exc).__name__,
                              'production_changed':False, 'metrics':None}
                result.update(run=str(out),elapsed_seconds=time.monotonic()-started)
                for path in (out/'result.json',BASE/'result.json'):
                    atomic_json(path,result)
                for path in (out/'SONUC.md',BASE/'SONUC.md'):
                    path.write_text(render(result),encoding='utf8')
                if result['state'] == 'COMPLETE':
                    hashes = {str(p.relative_to(out)):digest(p) for p in out.iterdir()
                              if p.is_file() and p.name not in ('run.log','status.json')}
                    atomic_json(out/'receipt.json',{'outputs_sha256':hashes,
                        'preparation_sha256':digest(BASE/'preparation-receipt.json')})
                    (BASE/'LATEST_COMPLETE.txt').write_text(str(out)+'\n',encoding='utf8')
                tick('complete' if result['state']=='COMPLETE' else 'stopped',state=result['state'])
                return 0 if result['state']=='COMPLETE' else 1
    finally:
        lock.unlink(missing_ok=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    if args.check:
        print(json.dumps(verify(),ensure_ascii=False))
        print('P166 hazirlik kontrolleri gecti; model/deney/A2 egitimi baslatilmadi.')
    else:
        sys.exit(launch())
