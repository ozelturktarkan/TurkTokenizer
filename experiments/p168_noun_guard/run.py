"""User-run P168: one list veto, one refitted A2, preserved P167 scope isolation."""
import argparse
import ast
from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import sys
import time
import traceback

BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[1]
sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
from stable_p21 import digest,verify_lock
from experiments.p162_id_selector.io_guard import atomic_json,publish_status
from experiments.p166_pair_local.run import read,records,save_rows,groups,Tee

P166=ROOT/'experiments/p166_pair_local/runs/20261127T205207689332Z'
P167=ROOT/'experiments/p167_scoped_a2/runs/20261128T013011093942Z'
FIVE=ROOT/'experiments/p167_scoped_a2/reviews/five-losses-20261128/cases.json'
SIX=ROOT/'experiments/p166_pair_local/reviews/scope-and-nouns-20261128/A2-losses.json'


def verify():
    for p in [*BASE.glob('*.py'),ROOT/'a23/model_p168.py']:ast.parse(p.read_text(encoding='utf8'))
    from experiments.p168_noun_guard.check_contract import check
    checks=check();lock=verify_lock();prep=read(BASE/'preparation-receipt.json')
    for n,h in prep['sources_sha256'].items():
        if digest(ROOT/n)!=h:raise ValueError('P168_SOURCE_CHANGED:'+n)
    for parent in (P166,P167):
        for n,h in read(parent/'receipt.json')['outputs_sha256'].items():
            if digest(parent/n)!=h:raise ValueError('P168_PARENT_CHANGED:'+str(parent/n))
    assert len(read(FIVE))==5 and len(read(SIX))==6
    return {**checks,'P21_files':len(lock['files_sha256']),'pinned_sources':len(prep['sources_sha256'])}


def rename(value):
    if isinstance(value,list):return [rename(v) for v in value]
    if isinstance(value,dict):return {('p168'+k[4:] if k=='p166' or k.startswith('p166_') else k):rename(v) for k,v in value.items()}
    return value


def execute(out,tick):
    tick('verify_sources_P21_parents_and_guard_contract');verification=verify()
    from a23.runtime import Tokenizer as BaseTokenizer
    from a23.model_p168 import Scorer,Proofs,load_gate,Tokenizer
    from a23.model_p166 import Scorer as OldScorer,load_gate as old_gate
    from experiments.p168_noun_guard.rules import VERSION,patterns
    from experiments.p168_noun_guard.evaluate import predict
    from experiments.p166_pair_local.rules import possibly_active
    from experiments.p166_pair_local.evaluate import compare,control_report
    from experiments.p167_scoped_a2.provenance import clean
    from training_controls.architecture_p21.data import load_provider
    from training_controls.architecture_p21.calibrate import train_fixed,unit_summary
    from context_p21 import prepare_text
    tick('read_frozen_CALIB_DEV_and_controls')
    split=read(P166/'split-audit.json');docs={k:set(v) for k,v in split['documents'].items()}
    assert not docs['fit']&docs['threshold'] and not (docs['fit']|docs['threshold'])&docs['assessment']
    dev_groups=groups();dev_groups['A2_six']=read(SIX)
    five=read(FIVE);dev_groups['cekirdek2']=[r for r in five if r['split']=='dev']
    cal_groups={'tilki1':[r for r in five if r['raw']=='tilki'],
                'uncertain_CALIB2':[r for r in five if r['split']=='calib' and r['raw']!='tilki']}
    assert len(cal_groups['tilki1'])==1 and len(dev_groups['cekirdek2'])==2
    group_map={'calib':cal_groups,'dev':dev_groups}
    forced={k:{(r['id'],r['unit']) for group in v.values() for r in group} for k,v in group_map.items()}
    data={};wanted=set();syntax_plans={}
    for name in ('calib','dev'):
        parent=records(P166/(name+'-proposals.jsonl.gz'))
        old={(r['id'],r['unit']):r for r in records(ROOT/('results_architecture_p21/'+name+'-aligned-units.jsonl.gz'))}
        selected=[]
        for r in parent:
            k=(r['id'],r['unit']);row=old[k]
            assert all(row[f]==r[f] for f in ('text','raw','gold_key','reachable','source_label_resolved','boundary','search_complete'))
            selected.append(row)
            if possibly_active(row['decision']) or k in forced[name]:wanted.add(row['raw'])
            if possibly_active(row['decision']):
                if row['text'] not in syntax_plans:syntax_plans[row['text']]=prepare_text(row['text'])
                plan=syntax_plans[row['text']];unit=plan.units[row['unit']];words=plan.words(unit)
                for items,head in patterns(words,unit.index):wanted.update(words[i] for i in items+[head])
        data[name]=selected
        assert len(selected)=={'calib':27336,'dev':23119}[name]
        assert forced[name]<={(r['id'],r['unit']) for r in selected}
        assert {r['document'] for r in selected}==(docs['fit']|docs['threshold'] if name=='calib' else docs['assessment'])
    atomic_json(out/'split-audit.json',{**split,'new_data_or_labels':False,
        'design_used_known_CALIB_threshold_tilki_case':True,
        'assessment_scope':'REUSED_CALIB_DEV_DEVELOPMENT_NOT_INDEPENDENT_TEST',
        'parent_exact_context_audit_sha256':digest(P166/'split-audit.json')})
    tick('load_CPU_frozen_candidates_and_P21')
    provider=load_provider(wanted);baseline=BaseTokenizer()
    scorer=Scorer(baseline.scorer,provider);proofs=Proofs(scorer)
    new_cal,cal_ledger,cal_counts=predict(data['calib'],scorer,proofs,provider,baseline.codec,forced['calib'],tick,'CALIB')
    save_rows(out/'calib-proposals.jsonl.gz',new_cal);atomic_json(out/'calib-score-ledger.json',cal_ledger)
    tick('fit_one_new_A2_for_P168_on_CALIB_only')
    frequencies=read(ROOT/'results_architecture_p21/full-frequencies.json')
    anchor,model=train_fixed(new_cal,frequencies,lambda d:'fit' if d in docs['fit'] else 'threshold')
    model.update(version='P168-REFITTED-A2-1',guard_version=VERSION,experiment='P168',
        scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
        dependencies_sha256=read(BASE/'preparation-receipt.json')['sources_sha256'],
        scope='FIXED_CALIB_ROLES_REUSED_DEVELOPMENT_NOT_INDEPENDENT_TEST',
        score_is_calibrated_probability=False,statistical_population_precision_guarantee=False,production_promoted=False)
    atomic_json(out/'baseline-fit.json',anchor);atomic_json(out/'admission-model.json',model)
    session=load_gate(scorer,out,proofs)
    atomic_json(out/'admission-routing.json',{'model_id':session.gate.model_id,'manifest':session.manifest})
    # Neither the frozen P21 gate nor the P166-specific fitted gate may bind P168.
    forbidden=[baseline.gate,old_gate(OldScorer(baseline.scorer),P166)]
    for wrong in forbidden:
        try:BaseTokenizer(scorer,wrong)
        except ValueError as exc:assert str(exc)=='A2_A3_MODEL_PAIR_MISMATCH'
        else:raise AssertionError('P168_WRONG_A2_ACCEPTED')
    new_dev,dev_ledger,dev_counts=predict(data['dev'],scorer,proofs,provider,baseline.codec,forced['dev'],tick,'DEV')
    save_rows(out/'dev-proposals.jsonl.gz',new_dev);atomic_json(out/'dev-score-ledger.json',dev_ledger)
    new_data={'calib':new_cal,'dev':new_dev};ledgers={'calib':cal_ledger,'dev':dev_ledger}
    reports,units_by_split,control_summaries={}, {},{}
    for name in ('calib','dev'):
        tick('measure_'+name+'_scoped_A2_and_regressions')
        report,units=compare(data[name],new_data[name],baseline.gate,session.gate)
        report['scope']='REUSED_CALIB_DEVELOPMENT' if name=='calib' else report['scope']
        controls=control_report(group_map[name],units)
        reports[name],units_by_split[name],control_summaries[name]=report,units,controls
        atomic_json(out/(name+'-comparison.json'),rename(report))
        atomic_json(out/(name+'-controls.json'),rename(controls))
        save_rows(out/(name+'-admission-decisions.jsonl.gz'),rename(units))
        for r in units:
            if not r['score_changed']:
                assert r['p21']['key']==r['p166']['key'] and r['p21']['accepted']==r['p166']['accepted'], 'P168_SCOPE_LEAK'
    support={}
    for role in ('fit','threshold'):
        rs=[r for r in new_cal if r['document'] in docs[role]]
        changed=[r for r in rs if r['p166_score_changed']]
        composite=[r for r in units_by_split['calib'] if r['document'] in docs[role]]
        support[role]={'fitted_gate_global_diagnostic':unit_summary(rs,model,frequencies),
            'changed_units':len(changed),'guarded_units':sum(r['p168_guarded'] for r in rs),
            'changed_source_correct':sum(r['correct'] for r in changed),
            'composite_accepted_correct':sum(r['p166']['accepted'] and r['p166']['correct'] for r in composite),
            'composite_accepted_mismatch':sum(r['p166']['accepted'] and r['source_label_resolved'] and not r['p166']['correct'] for r in composite)}
    atomic_json(out/'calibration-support.json',support)
    # Separate A3 veto effects from changes caused by the new fitted A2.
    parent_delta={}
    for name in ('calib','dev'):
        old={(r['id'],r['unit']):r for r in records(P167/(name+'-admission-decisions.jsonl.gz'))}
        differences=[]
        for r in units_by_split[name]:
            a=old[r['id'],r['unit']]['p167'];b=r['p166']
            if a['key']!=b['key'] or a['accepted']!=b['accepted']:
                differences.append({'id':r['id'],'unit':r['unit'],'raw':r['raw'],'text':r['text'],
                    'old_key':a['key'],'new_key':b['key'],'old_accepted':a['accepted'],'new_accepted':b['accepted'],
                    'old_correct':a['correct'],'new_correct':b['correct'],'path_changed':a['key']!=b['key']})
        parent_delta[name]=differences
    atomic_json(out/'P167-to-P168-changes.json',parent_delta)
    guards=[{'split':name,**r} for name,ledger in ledgers.items() for r in ledger if r['guard_evidence']]
    atomic_json(out/'guard-activations.json',guards)
    tick('live_runtime_proof_and_lossless_checks')
    live=Tokenizer(session);plans={};live_checks=[]
    # All scored targets/controls and every veto get a second adapter-level check;
    # scores are frozen, this is not a second fitted model or experiment variant.
    for name in ('calib','dev'):
        wanted_ids={(r['id'],r['unit']) for r in ledgers[name]}
        for row in new_data[name]:
            if (row['id'],row['unit']) not in wanted_ids:continue
            if row['text'] not in plans:plans[row['text']]=prepare_text(row['text'])
            plan=plans[row['text']];unit=plan.units[row['unit']];native=provider.candidates(row['raw'])
            decision=live.ranker.choose(plan.words(unit),unit.index,native['paths'],live.codec)
            assert clean(decision)==clean(row['decision']),('P168_LIVE_SCORE_DRIFT',row['id'],row['unit'])
            assert session.gate.decide(row['raw'],decision,row['search_complete'],row['encodable'])==session.gate.decide(row['raw'],row['decision'],row['search_complete'],row['encodable'])
            live_checks.append({'split':name,'id':row['id'],'unit':row['unit'],'live_equals_evaluation':True})
    atomic_json(out/'live-proof-checks.json',live_checks)
    texts=list(dict.fromkeys(r['text'] for r in five+dev_groups['radikal2']))
    texts+=['İletişim: https://example.com/a?q=1 ve test@example.com. 12:30\nYeni satır.']
    for text in texts:assert live.decode(live.analyze_sentence(text)['input_ids'])==text
    verification=verify()
    dc=rename(reports['dev']['counts']);cc=rename(reports['calib']['counts'])
    dev_control=rename(control_summaries['dev']);cal_control=rename(control_summaries['calib'])
    control_ok=all(r['p21']['key']==r['p168']['key'] and r['p21']['accepted']==r['p168']['accepted']
        for name in ('adj59','noun45') for r in dev_control[name]['rows'])
    radikal_ok=all(r['p168']['correct'] and r['p168']['accepted'] for r in dev_control['radikal2']['rows'])
    tilki=cal_control['tilki1']['rows'][0]
    tilki_ok=tilki['p168']['correct'] and tilki['p168']['accepted']
    atomic_json(out/'cost.json',{'device':'CPU','calib':cal_counts,'dev':dev_counts,'live_checks':len(live_checks),
        'A3_training_steps':0,'A2_fit_pipelines':1,'automatic_time_budget':None})
    return {'state':'COMPLETE','DEV_counts':dc,'CALIB_counts':cc,
        'controls':{name:{k:v for k,v in g.items() if k!='rows'} for name,g in dev_control.items()},
        'CALIB_controls':{name:{k:v for k,v in g.items() if k!='rows'} for name,g in cal_control.items()},
        'all_104_paths_and_accepts_preserved':control_ok,'two_radikal_gains_preserved':radikal_ok,
        'tilki_NOUN_selected_and_accepted':tilki_ok,'guard_activations':len(guards),
        'verdict':'TARGET_AND_CONTROLS_PASS_REVIEW_GLOBAL_LOSSES' if control_ok and radikal_ok and tilki_ok else 'TARGET_OR_CONTROL_REVIEW_REQUIRED',
        'P167_DEV_counts':read(P167/'result.json')['counts'],'P167_CALIB_counts':read(P167/'calib-comparison.json')['counts'],
        'new_A2_fitted_for_P168':True,'wrong_A2_pairs_rejected':2,'lossless_sentences':len(texts),
        'live_score_checks':len(live_checks),'verification':verification,
        'a1_contract_id':scorer.a1_contract_id,'a3_model_id':scorer.model_id,'a2_model_id':session.gate.model_id,
        'changed_gate_id':session.changed.model_id,'threshold':model['threshold'],
        'source_labels_changed':False,'production_changed':False,'sealed_test_read':False,
        'design_used_CALIB_threshold_target':True,'scope':'REUSED_DEVELOPMENT_NOT_INDEPENDENT_TEST'}


def render(r):
    lines=['# P168 Açık isim sıralaması engeli','', 'Durum: '+r['state'],
        'P21 korunur. Tilki CALIB hedefi tasarımda kullanıldı; sonuç bağımsız test değildir.','']
    if r['state']!='COMPLETE':return '\n'.join(lines+[r['error'],'Ayrıntılar koşunun run.log dosyasında.'])+'\n'
    lines+=['| DEV ölçümü | P21 | P167 | P168 |','|---|---:|---:|---:|']
    for k in ('selected_correct','accepted_correct','accepted_mismatch','accepted_unknown','accepted'):
        lines.append(f"| {k} | {r['DEV_counts']['p21_'+k]} | {r['P167_DEV_counts']['p167_'+k]} | {r['DEV_counts']['p168_'+k]} |")
    lines+=['','| Kontrol | Doğru seçim | Doğru kabul |','|---|---:|---:|']
    combined={'tilki1':r['CALIB_controls']['tilki1'],**r['controls']}
    for name in ('tilki1','radikal2','adj59','noun45','A2_six','cekirdek2'):
        g=combined[name];lines.append(f"| {name} | {g['p168_selected_correct']} / {g['units']} | {g['p168_accepted_correct']} |")
    lines+=['', 'Sonuç: '+r['verdict'],f"Toplam süre: {r['elapsed_seconds']:.1f} saniye. CPU, tek yeni A2.",
        'Engellenen yerel ADJ müdahalesi: '+str(r['guard_activations']),
        'DEV seçim kaybı: '+str(r['DEV_counts']['selection_losses'])+'; doğru kabul kaybı: '+str(r['DEV_counts']['lost_correct_accepts']),
        'DEV ek yanlış kabul: '+str(r['DEV_counts']['added_wrong_accepts']),
        'CALIB doğru kabul P167 → P168: '+str(r['P167_CALIB_counts']['p167_accepted_correct'])+' → '+str(r['CALIB_counts']['p168_accepted_correct']),
        'CALIB ek yanlış kabul: '+str(r['CALIB_counts']['added_wrong_accepts']),
        'COMPLETE teknik tamamlanmadır. Kalan isim/referans sorunları ayrı raporlanır; otomatik terfi yok.']
    return '\n'.join(lines)+'\n'


def launch():
    if (BASE/'LATEST_COMPLETE.txt').exists():print('P168 tamamlanmis; SONUC.md dosyasini oku. Otomatik tekrar yok.');return 0
    lock=BASE/'RUNNING.lock'
    try:fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:print('RUNNING.lock mevcut; once mevcut kosuyu kontrol et.');return 2
    with os.fdopen(fd,'w') as f:f.write(str(os.getpid()))
    out=BASE/'runs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');started=time.monotonic()
    try:
        out.mkdir(parents=True);(BASE/'LATEST_RUN.txt').write_text(str(out)+'\n',encoding='utf8')
        with (out/'run.log').open('w',encoding='utf8') as log:
            with redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log)):
                def tick(phase,**details):
                    state=details.pop('state','RUNNING')
                    row={'state':state,'phase':phase,'run':str(out),'updated_utc':datetime.now(timezone.utc).isoformat(),
                        'elapsed_seconds':round(time.monotonic()-started,3),**details}
                    for p in (BASE/'status.json',out/'status.json'):publish_status(p,row,lambda m:print(m,flush=True))
                    with (BASE/'GUNLUK.log').open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
                    print(json.dumps(row,ensure_ascii=False),flush=True)
                try:tick('starting');result=execute(out,tick)
                except BaseException as exc:
                    traceback.print_exc();result={'state':'FAILED','error':str(exc),'error_type':type(exc).__name__,'production_changed':False,'metrics':None}
                result.update(run=str(out),elapsed_seconds=time.monotonic()-started)
                for p in (BASE/'result.json',out/'result.json'):atomic_json(p,result)
                for p in (BASE/'SONUC.md',out/'SONUC.md'):p.write_text(render(result),encoding='utf8')
                if result['state']=='COMPLETE':
                    hashes={str(p.relative_to(out)):digest(p) for p in out.iterdir() if p.is_file() and p.name not in ('run.log','status.json')}
                    atomic_json(out/'receipt.json',{'outputs_sha256':hashes,'preparation_sha256':digest(BASE/'preparation-receipt.json')})
                    (BASE/'LATEST_COMPLETE.txt').write_text(str(out)+'\n',encoding='utf8')
                tick('complete' if result['state']=='COMPLETE' else 'stopped',state=result['state'])
                return 0 if result['state']=='COMPLETE' else 1
    finally:lock.unlink(missing_ok=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    if args.check:print(json.dumps(verify(),ensure_ascii=False));print('P168 hazirlik kontrolu gecti; egitim veya deney baslatilmadi.')
    else:sys.exit(launch())
