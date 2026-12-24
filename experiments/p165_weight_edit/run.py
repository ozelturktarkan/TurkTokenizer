"""User-run comparison of epoch 4 and one frozen weight edit; no A3 training."""
import argparse
import ast
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import sys
import time
import traceback

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
sys.path.insert(0,str(ROOT))
sys.dont_write_bytecode = True
from experiments.p165_weight_edit.edit import PARENT, digest, read, records, verify_parent
from experiments.p162_id_selector.io_guard import atomic_json, publish_status


def verify():
    for path in BASE.glob('*.py'):
        ast.parse(path.read_text(encoding='utf8'))
    verify_parent()
    receipt = read(BASE/'preparation-receipt.json')
    for name, expected in receipt['sources_sha256'].items():
        if digest(ROOT/name) != expected:
            raise ValueError('P165_SOURCE_CHANGED:'+name)
    for name, expected in read(BASE/'edit-receipt.json')['outputs_sha256'].items():
        if digest(BASE/'artifacts'/name) != expected:
            raise ValueError('P165_EDIT_CHANGED:'+name)
    return receipt


def execute(out, tick):
    import torch
    from a23.runtime import Tokenizer
    from a23.model_p162 import Scorer, load_gate
    from experiments.p162_id_selector.train import measure
    from experiments.p162_id_selector.evaluate import predict, comparison, save_rows
    from training_controls.architecture_p21.data import load_provider
    from training_controls.architecture_p21.calibrate import train_fixed, unit_summary
    from context_p21 import prepare_text, signature
    assert torch.cuda.is_available(), 'Local CUDA required'
    torch.set_num_threads(2)
    torch.backends.cudnn.benchmark = False
    device = torch.device('cuda:0')
    _,total = torch.cuda.mem_get_info(device)
    torch.cuda.set_per_process_memory_fraction(min(1,4096*2**20/total),device)
    torch.cuda.reset_peak_memory_stats(device)
    tick('load_frozen_rows')
    val = list(records(PARENT/'validation-id-choices.jsonl.gz'))
    folder = ROOT/'results_architecture_p21'
    cal = list(records(folder/'calib-aligned-units.jsonl.gz'))
    dev = list(records(folder/'dev-aligned-units.jsonl.gz'))
    audit = read(PARENT/'split-audit.json')
    docs = {k:set(v) for k,v in audit['documents'].items()}
    signatures = {}
    for row in cal+dev:
        if row['text'] not in signatures:
            signatures[row['text']] = signature(prepare_text(row['text']))
    blocked = set(audit['blocked_contexts'])
    cal = [r for r in cal if signatures[r['text']] not in blocked]
    dev = [r for r in dev if signatures[r['text']] not in blocked]
    assert (len(val),len(cal),len(dev)) == (477,27336,23119)
    assert {r['document'] for r in cal} == docs['fit']|docs['threshold']
    assert {r['document'] for r in dev} == docs['assessment']
    wanted = {r['raw'] for r in cal+dev}|{w for r in val for w in r['words']}
    provider = load_provider(wanted)
    baseline = Tokenizer()
    frequencies = read(folder/'full-frequencies.json')
    reports, predictions = {}, {}
    cache = {}
    for arm, name in [('best_epoch4','best-epoch4.pt'),('edited_epoch4','edited-epoch4.pt')]:
        directory = out/arm
        directory.mkdir()
        import shutil
        shutil.copyfile(BASE/'artifacts'/name,directory/'model.pt')
        scorer = Scorer(directory/'model.pt','cuda:0',base=baseline.scorer,provider=provider)
        scorer.context_cache = cache
        tick(arm+'_validation')
        validation = measure(scorer.model,val,scorer.config,device)
        if arm == 'best_epoch4':
            assert validation['correct'] == 428
            assert math.isclose(validation['loss'],0.3308528948348773,rel_tol=1e-5,abs_tol=1e-6)
        # Per-example check: contexts with no root UNK must be identical.
        from experiments.p162_id_selector.model import collate
        rows = []
        with torch.no_grad():
            for start in range(0,len(val),scorer.config['batch_size']):
                batch = val[start:start+scorer.config['batch_size']]
                scores = scorer.model(collate(batch,device)).cpu().tolist()
                for row,values in zip(batch,scores):
                    values = values[:len(row['keys'])]
                    index = max(range(len(values)),key=values.__getitem__)
                    unknown = any(p[0]==1 for word in row['encoded']['context_ids'] for p in word)
                    rows.append({'id':row['id'],'unit':row['unit'],'root_unk_context':unknown,
                                 'correct':index==row['target_index'],'scores':values})
        predictions[arm] = rows
        atomic_json(directory/'validation.json',{'summary':validation,'rows':rows})
        new_cal, cal_counts = predict(cal,scorer,provider,baseline.codec,scorer.config,tick,arm+'_CALIB')
        save_rows(directory/'calib-proposals.jsonl.gz',new_cal)
        tick(arm+'_fit_own_A2')
        anchor,gate_model = train_fixed(new_cal,frequencies,lambda d:'fit' if d in docs['fit'] else 'threshold')
        dependencies = read(BASE/'preparation-receipt.json')['sources_sha256']
        gate_model.update(version='P162-PAIRED-A2-1',experiment='P165',arm=arm,
            scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
            dependencies_sha256=dependencies,scope='FIXED_CALIB_NO_DEV_TUNING',
            score_is_calibrated_probability=False,statistical_population_precision_guarantee=False,
            production_promoted=False)
        atomic_json(directory/'baseline-fit.json',anchor)
        atomic_json(directory/'admission-model.json',gate_model)
        gate = load_gate(scorer,directory)
        # An older model's A2 cannot silently be attached to these weights.
        try:
            Tokenizer(scorer,baseline.gate)
        except ValueError as exc:
            assert str(exc)=='A2_A3_MODEL_PAIR_MISMATCH'
        else:
            raise AssertionError('Wrong A2 was accepted')
        support = {role:unit_summary([r for r in new_cal if r['document'] in docs[role]],gate_model,frequencies)
                   for role in ('fit','threshold')}
        atomic_json(directory/'calibration-support.json',support)
        new_dev, dev_counts = predict(dev,scorer,provider,baseline.codec,scorer.config,tick,arm+'_DEV')
        save_rows(directory/'dev-proposals.jsonl.gz',new_dev)
        report = comparison(dev,new_dev,baseline.gate,gate)
        atomic_json(directory/'comparison.json',report)
        reports[arm] = {'validation':validation,'counts':report['counts'],
            'calib_scope':cal_counts,'dev_scope':dev_counts,'threshold':gate_model['threshold'],
            'a3_model_id':scorer.model_id,'a2_model_id':gate.model_id}
        del scorer,gate,new_cal,new_dev
        torch.cuda.empty_cache()
    before,after = predictions['best_epoch4'],predictions['edited_epoch4']
    changed_known = 0
    max_known_delta = 0.0
    for a,b in zip(before,after,strict=True):
        assert (a['id'],a['unit']) == (b['id'],b['unit'])
        if not a['root_unk_context']:
            max_known_delta = max(max_known_delta,max(abs(x-y) for x,y in zip(a['scores'],b['scores'],strict=True)))
            changed_known += any(not math.isclose(x,y,abs_tol=2e-4,rel_tol=1e-4) for x,y in zip(a['scores'],b['scores'],strict=True))
    assert changed_known == 0, 'Edit affected a context without UNK roots'
    fields = ['selected_correct','accepted_correct','accepted_mismatch','accepted_unknown','accepted']
    delta = {k:reports['edited_epoch4']['counts']['p162_'+k]-reports['best_epoch4']['counts']['p162_'+k] for k in fields}
    strata = {}
    for unknown in [False,True]:
        pairs = [(a,b) for a,b in zip(before,after) if a['root_unk_context']==unknown]
        strata[str(unknown)] = {'units':len(pairs),'before_correct':sum(a['correct'] for a,b in pairs),
            'after_correct':sum(b['correct'] for a,b in pairs),'gains':sum(not a['correct'] and b['correct'] for a,b in pairs),
            'losses':sum(a['correct'] and not b['correct'] for a,b in pairs)}
    verify()
    return {'state':'COMPLETE','arms':reports,'edited_minus_best_epoch4':delta,
        'validation_by_unknown_context':strata,'known_context_score_changes':changed_known,
        'known_context_max_absolute_score_delta':max_known_delta,
        'a3_training_steps':0,'A2_fitted_separately_for_both_arms':True,
        'production_changed':False,'sealed_test_read':False,
        'scope':'REUSED_DEVELOPMENT_SOURCE_AGREEMENT_NOT_INDEPENDENT_TEST',
        'cuda_peak_allocated_mib':torch.cuda.max_memory_allocated(device)/2**20,
        'cuda_peak_reserved_mib':torch.cuda.max_memory_reserved(device)/2**20,
        'next_action':'REVIEW_RESULTS_NO_AUTOMATIC_PROMOTION'}


class Tee:
    def __init__(self, terminal, log):
        self.terminal,self.log = terminal,log
    def write(self,s):
        self.log.write(s); self.log.flush()
        return self.terminal.write(s)
    def flush(self):
        self.log.flush(); self.terminal.flush()


def launch():
    verify()
    if (BASE/'LATEST_COMPLETE.txt').exists():
        print('Bu paket zaten tamamlandi. Sonuc: '+str(BASE/'SONUC.md'))
        return 0
    lock = BASE/'RUNNING.lock'
    try:
        fd = os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:
        print('P165 zaten calisiyor veya onceki pencere kesildi. RUNNING.lock kontrol edilmeli.')
        return 2
    os.close(fd)
    out = BASE/'runs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    started = time.monotonic()
    try:
        out.mkdir(parents=True)
        (BASE/'LATEST_RUN.txt').write_text(str(out)+'\n',encoding='utf8')
        def tick(phase,**details):
            state = details.pop('state','RUNNING')
            row = {'state':state,'phase':phase,'run':str(out),
                   'updated_utc':datetime.now(timezone.utc).isoformat(),
                   'elapsed_seconds':round(time.monotonic()-started,3),**details}
            for path in [out/'status.json',BASE/'status.json']:
                publish_status(path,row,lambda msg:print(msg,flush=True))
            with (BASE/'GUNLUK.log').open('a',encoding='utf8') as stream:
                stream.write(json.dumps(row,ensure_ascii=False)+'\n')
            print(json.dumps(row,ensure_ascii=False),flush=True)
        with (out/'run.log').open('w',encoding='utf8') as log:
            with redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log)):
                try:
                    tick('starting')
                    result = execute(out,tick)
                except BaseException as exc:
                    traceback.print_exc()
                    result = {'state':'FAILED','error':str(exc),'error_type':type(exc).__name__,
                              'production_changed':False,'metrics':None}
                result.update(run=str(out),elapsed_seconds=time.monotonic()-started)
                for path in [out/'result.json',BASE/'result.json']:
                    atomic_json(path,result)
                lines = ['# P165 Ağırlık müdahalesi karşılaştırması','',
                         'Durum: '+result['state'],
                         'Kaynak referansıyla uyum; bağımsız insan doğruluğu değildir.','']
                if result['state']=='COMPLETE':
                    lines += ['| Ölçüm | Epoch 4 | 24 ağırlık düzenlemesi |','|---|---:|---:|']
                    for key in ['selected_correct','accepted_correct','accepted_mismatch','accepted']:
                        values = [result['arms'][a]['counts']['p162_'+key] for a in ['best_epoch4','edited_epoch4']]
                        lines.append(f'| {key} | {values[0]} | {values[1]} |')
                    lines += ['', 'Her iki modele ayrı A2 kalibre edildi. A3 yeniden eğitilmedi.',
                              'P21 değişmedi. Sonuçlar incelenmeden düzenleme başarılı sayılmaz.']
                    hashes = {str(p.relative_to(out)):digest(p) for p in out.rglob('*') if p.is_file() and p.name not in ['run.log','status.json']}
                    atomic_json(out/'receipt.json',{'outputs_sha256':hashes,'preparation_sha256':digest(BASE/'preparation-receipt.json')})
                    (BASE/'LATEST_COMPLETE.txt').write_text(str(out)+'\n',encoding='utf8')
                else:
                    lines += [result['error'],'','Ayrıntılar run.log dosyasında. Otomatik yeniden başlatma yok.']
                for path in [out/'SONUC.md',BASE/'SONUC.md']:
                    path.write_text('\n'.join(lines)+'\n',encoding='utf8')
                tick('complete' if result['state']=='COMPLETE' else 'stopped',state=result['state'])
                return 0 if result['state']=='COMPLETE' else 1
    finally:
        lock.unlink(missing_ok=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    if args.check:
        verify()
        print('P165 kaynak/checkpoint/P21 kontrolleri gecti; model cikarimi veya egitim yapilmadi.')
    else:
        sys.exit(launch())
