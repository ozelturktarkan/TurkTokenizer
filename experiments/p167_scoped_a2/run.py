"""User-run CPU composite-gate pilot; frozen P166 A3/A2, no fitting or retuning."""
import argparse
import ast
from collections import Counter
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time
import traceback

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
sys.path.insert(0,str(ROOT))
sys.dont_write_bytecode=True
from stable_p21 import digest,verify_lock
from experiments.p162_id_selector.io_guard import atomic_json,publish_status
from experiments.p166_pair_local.run import read,records,save_rows,groups,Tee
from experiments.p167_scoped_a2.provenance import clean

PARENT=ROOT/'experiments/p166_pair_local/runs/20261127T205207689332Z'
SIX=ROOT/'experiments/p166_pair_local/reviews/scope-and-nouns-20261128/A2-losses.json'


def verify():
    for p in [*BASE.glob('*.py'),ROOT/'a23/model_p167.py']:
        ast.parse(p.read_text(encoding='utf8'))
    from experiments.p167_scoped_a2.check_contract import check
    checks=check()
    lock=verify_lock()
    prep=read(BASE/'preparation-receipt.json')
    for n,h in prep['sources_sha256'].items():
        if digest(ROOT/n)!=h:raise ValueError('P167_SOURCE_CHANGED:'+n)
    receipt=read(PARENT/'receipt.json')
    for n,h in receipt['outputs_sha256'].items():
        if digest(PARENT/n)!=h:raise ValueError('P167_PARENT_CHANGED:'+n)
    assert digest(ROOT/'experiments/p166_pair_local/preparation-receipt.json')==receipt['preparation_sha256']
    assert read(PARENT/'result.json')['state']=='COMPLETE'
    assert len(read(SIX))==6
    groups()
    return {**checks,'P21_files':len(lock['files_sha256']),
            'pinned_sources':len(prep['sources_sha256']),'parent_outputs':len(receipt['outputs_sha256'])}


def rename_arm(value):
    if isinstance(value,list):return [rename_arm(x) for x in value]
    if isinstance(value,dict):
        return {('p167'+k[4:] if k=='p166' or k.startswith('p166_') else k):rename_arm(v) for k,v in value.items()}
    return value


def certify(session, old, new, ledger):
    for k in ('id','unit','document','raw','text','gold_key','reachable','source_label_resolved','boundary','search_complete'):
        assert old[k]==new[k],('P167_DATA_CHANGED',k)
    a,b=old['decision'],new['decision']
    if ledger is not None:
        assert ledger['raw']==old['raw'] and ledger['text']==old['text']
        decision=session.proofs.vectors(old['raw'],ledger['keys'],ledger['P21'],ledger['P166'],a,b)
    else:
        decision=session.proofs.inactive_cache(old['raw'],a,b,
            (old['boundary'],old['search_complete'],old['encodable']),
            (new['boundary'],new['search_complete'],new['encodable']))
    changed=session.proofs.resolve(old['raw'],decision)[0] if decision else False
    # A stored flag is checked AFTER independently establishing provenance.
    assert changed==new['p166_score_changed']
    return dict(new,decision=decision)


def execute(out,tick):
    tick('verify_frozen_P21_P166_and_routing_contract')
    verification=verify()
    from a23.model_p167 import bundle,ranker,Tokenizer
    from a23.runtime import Tokenizer as BaseTokenizer
    from experiments.p166_pair_local.evaluate import compare,control_report
    from experiments.p148_selector.run import equivalent
    from training_controls.architecture_p21.data import load_provider
    from context_p21 import prepare_text
    from boundary_p21 import boundaries
    from candidates_p21 import encodable
    session=bundle()
    parent_result=read(PARENT/'result.json')
    assert session.scorer.model_id==parent_result['a3_model_id']
    assert session.changed.model_id==parent_result['a2_model_id']
    atomic_json(out/'admission-routing.json',{'model_id':session.gate.model_id,
        'manifest':session.manifest,'parent_receipt_sha256':digest(PARENT/'receipt.json'),
        'preparation_sha256':digest(BASE/'preparation-receipt.json')})
    split=read(PARENT/'split-audit.json')
    docs={k:set(v) for k,v in split['documents'].items()}
    assert not docs['fit']&docs['threshold']
    assert not (docs['fit']|docs['threshold'])&docs['assessment']
    control_groups=groups();control_groups['A2_six']=read(SIX)
    forced={(r['id'],r['unit']) for group in control_groups.values() for r in group}
    data,ledgers={},{}
    for name in ('calib','dev'):
        tick('certify_cached_'+name)
        new=records(PARENT/(name+'-proposals.jsonl.gz'))
        original={(r['id'],r['unit']):r for r in records(ROOT/('results_architecture_p21/'+name+'-aligned-units.jsonl.gz'))}
        ledger={(r['id'],r['unit']):r for r in read(PARENT/(name+'-score-ledger.json'))}
        old,stamped=[],[]
        for i,row in enumerate(new):
            k=(row['id'],row['unit']);a=original[k]
            old.append(a);stamped.append(certify(session,a,row,ledger.get(k)))
            if (i+1)%4096==0:tick('certify_cached_'+name,done=i+1,total=len(new))
        assert len(new)=={'calib':27336,'dev':23119}[name]
        assert {r['document'] for r in new}==(docs['fit']|docs['threshold'] if name=='calib' else docs['assessment'])
        data[name]=(old,stamped);ledgers[name]=ledger
    assert forced <= {(r['id'],r['unit']) for r in data['dev'][0]}
    atomic_json(out/'split-audit.json',{**split,'parent_split_sha256':digest(PARENT/'split-audit.json'),
        'new_data_or_labels':False,'new_fitting_or_threshold_selection':False,
        'exact_context_audit':'INHERITED_HASH_VERIFIED_UNCHANGED_PARENT_POPULATION'})
    tick('live_provenance_check_controls_changed_rows_and_six_losses')
    live=Tokenizer(session)
    cases=[]
    for name in ('calib','dev'):
        for old,new in zip(*data[name],strict=True):
            k=(old['id'],old['unit'])
            if k in ledgers[name] or (name=='dev' and k in forced):cases.append((name,old,new))
    provider=load_provider({a['raw'] for _,a,_ in cases})
    plans={};live_log=[];started=time.monotonic()
    for i,(name,old,cached) in enumerate(cases):
        if old['text'] not in plans:
            plan=prepare_text(old['text']);plans[old['text']]=(plan,boundaries(plan))
        plan,boundary=plans[old['text']];unit=plan.units[old['unit']]
        assert (unit.start,unit.end,plan.text[unit.start:unit.end])==(old['start'],old['end'],old['raw'])
        assert boundary[old['unit']]==old['boundary']
        native=provider.candidates(old['raw'])
        assert native['search_complete']==old['search_complete']
        decision=live.ranker.choose(plan.words(unit),unit.index,native['paths'],live.codec)
        assert equivalent(clean(decision),clean(cached['decision'])),('P167_LIVE_A3_DRIFT',old['id'],old['unit'])
        can_encode=bool(decision and encodable(decision['path'],live.codec))
        assert can_encode==cached['encodable']
        a=session.gate.decide(old['raw'],decision,native['search_complete'],can_encode)
        b=session.gate.decide(old['raw'],cached['decision'],cached['search_complete'],cached['encodable'])
        assert equivalent(a,b),('P167_LIVE_CACHED_GATE_MISMATCH',old['id'],old['unit'])
        live_log.append({'split':name,'id':old['id'],'unit':old['unit'],'raw':old['raw'],
            'score_changed':cached['p166_score_changed'],'route':a.get('p167_branch','SHARED_SAFETY_REJECTION'),
            'live_equals_cached':True})
        if i<8 or (i+1)%32==0:tick('live_checks',done=i+1,total=len(cases))
    atomic_json(out/'live-proof-checks.json',live_log)
    live_seconds=time.monotonic()-started
    try:BaseTokenizer(session.scorer,session.baseline)
    except ValueError as exc:assert str(exc)=='A2_A3_MODEL_PAIR_MISMATCH'
    else:raise AssertionError('P167_OLD_GATE_WRONGLY_BOUND')
    reports,all_units={},{}
    for name in ('calib','dev'):
        tick('measure_'+name+'_scoped_A2')
        report,units=compare(*data[name],session.baseline,session.gate)
        report['scope']='FIXED_CALIB_POLICY_CHECK_NO_RETUNING' if name=='calib' else report['scope']
        reports[name],all_units[name]=report,units
        atomic_json(out/(name+'-comparison.json'),rename_arm(report))
        save_rows(out/(name+'-admission-decisions.jsonl.gz'),rename_arm(units))
    controls=control_report(control_groups,all_units['dev'])
    atomic_json(out/'controls.json',rename_arm(controls))
    # Compare actual gate calls with the earlier saved-decision arithmetic.
    # This is a parity check, not an alternate path chosen using a label.
    saved={(r['id'],r['unit']):r for r in records(PARENT/'dev-admission-decisions.jsonl.gz')}
    restored=[]
    for r in all_units['dev']:
        old=saved[r['id'],r['unit']]
        expected=old['p166'] if r['score_changed'] else old['p21']
        actual=r['p166']
        assert actual['key']==old['p166']['key'], 'P167_A3_CHANGED'
        actual_gate={k:v for k,v in actual['gate'].items() if k!='p167_branch'}
        assert equivalent(actual_gate,expected['gate']) and actual['accepted']==expected['accepted'], 'P167_ROUTING_PARITY_FAILED'
        if actual['accepted']!=old['p166']['accepted']:
            restored.append({'id':r['id'],'unit':r['unit'],'raw':r['raw'],
                'old_P166_accepted':old['p166']['accepted'],'P167_accepted':actual['accepted'],
                'source_correct':actual['correct'],'score_changed':r['score_changed']})
    atomic_json(out/'P166-to-P167-acceptance-changes.json',restored)
    support={}
    for role in ('fit','threshold'):
        rs=[r for r in all_units['calib'] if r['document'] in docs[role]]
        support[role]={}
        for branch,changed in [('unchanged',False),('changed',True)]:
            selected=[r for r in rs if r['score_changed']==changed]
            support[role][branch]={'units':len(selected),'documents':len({r['document'] for r in selected})}
            for arm in ('p21','p166'):
                accepted=[r for r in selected if r[arm]['accepted']]
                support[role][branch][arm]={'accepted':len(accepted),
                    'source_correct':sum(r[arm]['correct'] for r in accepted),
                    'source_mismatch':sum(r['source_label_resolved'] and not r[arm]['correct'] for r in accepted),
                    'source_unknown':sum(not r['source_label_resolved'] for r in accepted)}
    atomic_json(out/'calibration-support.json',rename_arm({'by_role_and_branch':support,
        'thresholds_unchanged':True,'new_fit':False,'limited_changed_subset_not_a_precision_guarantee':True,
        'parent_changed_subset':parent_result['rule_changed_CALIB_support']}))
    tick('lossless_checks_and_final_integrity')
    texts=list(dict.fromkeys(r['text'] for r in control_groups['radikal2']+control_groups['remaining2']))
    texts+=['İletişim: https://example.com/a?q=1 ve test@example.com. 12:30\nYeni satır.']
    for text in texts:
        output=live.analyze_sentence(text)
        assert live.decode(output['input_ids'])==text
    verification=verify()
    counts=rename_arm(reports['dev']['counts'])
    converted=rename_arm(controls)
    guard_ok=all(r['p21']['key']==r['p167']['key'] and r['p21']['accepted']==r['p167']['accepted']
        for name in ('adj59','noun45') for r in converted[name]['rows'])
    target_ok=all(r['p167']['correct'] and r['p167']['accepted'] for r in converted['radikal2']['rows'])
    regression=bool(counts['selection_losses'] or counts['lost_correct_accepts'] or counts['added_wrong_accepts'])
    atomic_json(out/'cost.json',{'device':'CPU','live_score_checks':len(cases),'live_check_seconds':live_seconds,
        'A3_training_steps':0,'A2_fits':0,'automatic_time_budget':None,
        'cached_CALIB_units':27336,'cached_DEV_units':23119})
    return {'state':'COMPLETE','counts':counts,
        'controls':{k:{a:b for a,b in v.items() if a!='rows'} for k,v in converted.items()},
        'all_104_paths_and_acceptance_flags_preserved':guard_ok,'two_radikal_selected_and_accepted':target_ok,
        'restored_vs_P166':restored,'P166_reference_counts':parent_result['counts'],
        'remaining_global_regression':regression,
        'verdict':'A2_SCOPE_FIXED_WITH_REMAINING_A3_REGRESSIONS' if guard_ok and target_ok and regression else 'REVIEW_RESULTS',
        'a3_model_id':session.scorer.model_id,'a2_model_id':session.gate.model_id,'a1_contract_id':session.scorer.a1_contract_id,
        'a3_identical_to_P166':True,'changed_branch_A2_identical_to_P166':True,'wrong_A2_rejected':True,
        'runtime_and_saved_provenance_parity':True,'live_score_checks':len(cases),'lossless_sentences':len(texts),
        'verification':verification,'A3_training_steps':0,'A2_fits':0,'threshold_retuned':False,
        'source_labels_changed':False,'production_changed':False,'sealed_test_read':False,
        'assessment_scope':'REUSED_DEV_SOURCE_AGREEMENT_NOT_INDEPENDENT_TEST'}


def render(r):
    lines=['# P167 Kapsamı ayrılmış A2 pilotu','', 'Durum: '+r['state'],'P21 korunur. Kaynak uyumu bağımsız insan doğruluğu değildir.','']
    if r['state']!='COMPLETE':return '\n'.join(lines+[r['error'],'Ayrıntı: koşunun run.log dosyası.'])+'\n'
    lines+=['| Ölçüm | P21 | P166 | P167 |','|---|---:|---:|---:|']
    for k in ('selected_correct','accepted_correct','accepted_mismatch','accepted_unknown','accepted'):
        lines.append(f"| {k} | {r['counts']['p21_'+k]} | {r['P166_reference_counts']['p166_'+k]} | {r['counts']['p167_'+k]} |")
    lines+=['','| Kontrol | Doğru seçim P21 → P167 | Doğru kabul P21 → P167 |','|---|---:|---:|']
    for name in ('radikal2','adj59','noun45','A2_six'):
        g=r['controls'][name]
        lines.append(f"| {name} | {g['p21_selected_correct']} → {g['p167_selected_correct']} | {g['p21_accepted_correct']} → {g['p167_accepted_correct']} |")
    lines+=['','Sonuç: '+r['verdict'],f"Toplam süre: {r['elapsed_seconds']:.1f} saniye. CPU; yeni eğitim yok.",
        'Kalan kaynak seçim kaybı: '+str(r['counts']['selection_losses']),
        'Kalan doğru kabul kaybı: '+str(r['counts']['lost_correct_accepts']),
        'Ek yanlış kabul: '+str(r['counts']['added_wrong_accepts']),
        'A3 ve eski/yeni dal kapıları değişmedi; eşik ayarlanmadı. Mevcut isim hataları giderilmiş sayılmaz.',
        'COMPLETE teknik tamamlanmadır. Kararlı sürüme otomatik geçiş yok.']
    return '\n'.join(lines)+'\n'


def launch():
    if (BASE/'LATEST_COMPLETE.txt').exists():
        print('P167 tamamlanmis; SONUC.md dosyasini oku. Otomatik tekrar yok.');return 0
    lock=BASE/'RUNNING.lock'
    try:fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:
        print('RUNNING.lock mevcut; once mevcut kosuyu kontrol et.');return 2
    with os.fdopen(fd,'w') as f:f.write(str(os.getpid()))
    out=BASE/'runs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');started=time.monotonic()
    try:
        out.mkdir(parents=True)
        (BASE/'LATEST_RUN.txt').write_text(str(out)+'\n',encoding='utf8')
        with (out/'run.log').open('w',encoding='utf8') as log:
            with redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log)):
                def tick(phase,**details):
                    state=details.pop('state','RUNNING')
                    row={'state':state,'phase':phase,'run':str(out),'updated_utc':datetime.now(timezone.utc).isoformat(),
                         'elapsed_seconds':round(time.monotonic()-started,3),**details}
                    for p in (BASE/'status.json',out/'status.json'):publish_status(p,row,lambda m:print(m,flush=True))
                    with (BASE/'GUNLUK.log').open('a',encoding='utf8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
                    print(json.dumps(row,ensure_ascii=False),flush=True)
                try:
                    tick('starting');result=execute(out,tick)
                except BaseException as exc:
                    traceback.print_exc();result={'state':'FAILED','error':str(exc),'error_type':type(exc).__name__,
                        'production_changed':False,'metrics':None}
                result.update(run=str(out),elapsed_seconds=time.monotonic()-started)
                for p in (out/'result.json',BASE/'result.json'):atomic_json(p,result)
                for p in (out/'SONUC.md',BASE/'SONUC.md'):p.write_text(render(result),encoding='utf8')
                if result['state']=='COMPLETE':
                    hashes={str(p.relative_to(out)):digest(p) for p in out.iterdir() if p.is_file() and p.name not in ('run.log','status.json')}
                    atomic_json(out/'receipt.json',{'outputs_sha256':hashes,'preparation_sha256':digest(BASE/'preparation-receipt.json')})
                    (BASE/'LATEST_COMPLETE.txt').write_text(str(out)+'\n',encoding='utf8')
                tick('complete' if result['state']=='COMPLETE' else 'stopped',state=result['state'])
                return 0 if result['state']=='COMPLETE' else 1
    finally:lock.unlink(missing_ok=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    if args.check:
        print(json.dumps(verify(),ensure_ascii=False));print('P167 hazirlik kontrolu gecti; model/egitim/deney baslatilmadi.')
    else:sys.exit(launch())
