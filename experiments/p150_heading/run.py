"""User-run fixed CPU experiment. --check never loads P21 or runs a fit."""
import argparse
import ast
from collections import Counter
from datetime import datetime,timezone
import json
from pathlib import Path
import re
import sys
import time
import traceback

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
sys.path.insert(0,str(ROOT))
sys.dont_write_bytecode=True
from experiments.p150_heading.rules import exact_match,minimal_pair,in_scope,structural_checks


def read(path):return json.loads(path.read_text(encoding='utf8'))
def save(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def offset(row):
    if 'target_start' in row:
        start=row['target_start']
        assert row['text'][start:start+len(row['target'])]==row['target']
        return start
    hits=list(re.finditer(r'(?<!\w)'+re.escape(row['target'])+r'(?!\w)',row['text']))
    assert len(hits)==1,('TARGET_NOT_UNIQUE',row['id'])
    return hits[0].start()


def check():
    for path in [*BASE.glob('*.py'),ROOT/'a23/model_p150.py']:
        ast.parse(path.read_text(encoding='utf8'),filename=str(path))
    structural_checks();cases=read(BASE/'cases.json')
    assert len(cases)==36 and len({r['id'] for r in cases})==36
    for row in cases:
        offset(row);assert row['eligible_as_training_label'] is False
        assert row['expected_keys']
        for key in row['expected_keys']:
            root,pos,events,final=json.loads(key)
            assert root and pos and final and isinstance(events,list)
            assert all(isinstance(e,list) and len(e)==2 for e in events)
    return cases


def predict(source,baseline,scorer):
    from a23.runtime import checked_ranker
    from candidates_p21 import encodable
    from context_p21 import prepare_text
    from experiments.p148_selector.run import equivalent
    ranker=checked_ranker(scorer);output=[];changes=[];plans={};counts=Counter(units=len(source))
    for row in source:
        if not row['raw'].isalpha() or not row['raw'].isupper():
            output.append(row);continue
        text=row['text']
        if text not in plans:plans[text]=prepare_text(text)
        plan=plans[text];unit=plan.units[row['unit']]
        assert (unit.start,unit.end,text[unit.start:unit.end])==(row['start'],row['end'],row['raw'])
        words=plan.words(unit)
        if not in_scope(words,unit.index):output.append(row);continue
        counts['scoped_units']+=1
        native=baseline.analyzer.candidates(row['raw'])
        original=baseline.ranker.choose(words,unit.index,native['paths'],baseline.codec)
        assert equivalent(original,row['decision']),('CACHED_BASELINE_CHANGED',row['id'],row['raw'])
        assert row['search_complete']==native['search_complete']
        decision=ranker.choose(words,unit.index,native['paths'],baseline.codec)
        new={**row,'decision':decision,
             'correct':bool(row['gold_key'] and decision and decision['path']['key']==row['gold_key']),
             'encodable':bool(decision and encodable(decision['path'],baseline.codec))}
        output.append(new)
        if not equivalent(original,decision):
            old_key=original['path']['key'];new_key=decision['path']['key']
            assert minimal_pair(old_key,new_key,'bare_adj_propn'),('PATH_CONTRACT',row['id'])
            counts['score_changed_units']+=1
            counts['selected_path_changed']+=int(old_key!=new_key)
            counts['reference_selection_gained']+=int(new['correct'] and not row['correct'])
            counts['reference_selection_lost']+=int(row['correct'] and not new['correct'])
            changes.append({'id':row['id'],'document':row['document'],'unit':row['unit'],'raw':row['raw'],
                'text':text,'old_key':old_key,'new_key':new_key,
                'old_correct':row['correct'],'new_correct':new['correct']})
    return output,{'counts':dict(counts),'changes':changes}


def strict_replay(cases,parent_run):
    # Evaluate the saved P149 candidates; this is a measurement change, not a new model result.
    from experiments.p149_counterexamples.run import matches
    source=read(parent_run/'details.json');by_id={r['id']:r for r in cases}
    results=[];counts=Counter()
    for old in source:
        row=by_id[old['id']];keys=old['candidate_keys']
        partial=[k for k in keys if any(matches(k,p) for p in old['allowed'])]
        strict=[k for k in keys if exact_match(k,row['expected_keys'])]
        excluded=sorted(set(partial)-set(strict))
        available=[any(exact_match(k,[expected]) for k in keys) for expected in row['expected_keys']]
        counts['cases']+=1;counts['cases_with_extra_partial_matches']+=bool(excluded)
        counts['extra_partial_candidate_paths']+=len(excluded)
        counts['cases_with_unavailable_exact_expectation']+=not all(available)
        results.append({'id':row['id'],'target':row['target'],'kind':row['kind'],
            'exact_expected_keys':row['expected_keys'],'exact_expectations_available':available,
            'selected_key':old['selected_key'],'selected_exact_match':exact_match(old['selected_key'],row['expected_keys']) if old['selected_key'] else False,
            'partial_matches':partial,'exact_matches':strict,'excluded_from_measurement_only':excluded})
    return {'kind':'MEASUREMENT_CHANGE_ONLY_NOT_RUNTIME_IMPROVEMENT','counts':dict(counts),'cases':results}


def diagnostics(cases,baseline,scorer,gate):
    from context_p21 import prepare_text
    from boundary_p21 import boundaries
    from candidates_p21 import encodable
    from a23.runtime import checked_ranker
    ranker=checked_ranker(scorer);results=[]
    for row in cases:
        plan=prepare_text(row['text']);start=offset(row)
        found=[(j,u) for j,u in enumerate(plan.units) if u.start==start and u.end==start+len(row['target'])]
        assert len(found)==1,('TARGET_BOUNDARY',row['id'])
        j,unit=found[0];words=plan.words(unit);native=baseline.analyzer.candidates(row['target'])
        keys={p['key'] for p in native['paths'] if encodable(p,baseline.codec)}
        available=[any(exact_match(k,[expected]) for k in keys) for expected in row['expected_keys']]
        decisions=[baseline.ranker.choose(words,unit.index,native['paths'],baseline.codec),
                   ranker.choose(words,unit.index,native['paths'],baseline.codec)]
        info=[]
        for decision,admitter in zip(decisions,[baseline.gate,gate]):
            key=decision['path']['key'] if decision else None
            admission=admitter.decide(row['target'],decision,native['search_complete'],bool(decision and encodable(decision['path'],baseline.codec)))
            info.append({'key':key,'exact_match_to_draft':bool(key and exact_match(key,row['expected_keys'])),
                         'accepted':bool(admission['accepted'] and boundaries(plan)[j]['allowed']),
                         'risk_score':admission.get('risk_score')})
        if info[0]['key']!=info[1]['key']:
            assert in_scope(words,unit.index) and minimal_pair(info[0]['key'],info[1]['key'],'bare_adj_propn')
        usable=native['search_complete'] and all(available) and row['kind']=='clear'
        results.append({**row,'exact_expectations_available':available,'search_complete':native['search_complete'],
            'usable_for_draft_comparison':usable,'p21':info[0],'p150':info[1],
            'selection_regression':bool(usable and info[0]['exact_match_to_draft'] and not info[1]['exact_match_to_draft']),
            'selection_gain':bool(usable and not info[0]['exact_match_to_draft'] and info[1]['exact_match_to_draft'])})
    return {'kind':'AGENT_DRAFT_DEVELOPMENT_DIAGNOSTICS_NOT_INDEPENDENT_GOLD',
            'counts':{'cases':len(results),'usable_clear_cases':sum(r['usable_for_draft_comparison'] for r in results),
                      'selection_gains':sum(r['selection_gain'] for r in results),
                      'selection_regressions':sum(r['selection_regression'] for r in results),
                      'cases_with_exact_reading_gap':sum(not all(r['exact_expectations_available']) for r in results)},
            'cases':results}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');parser.add_argument('--force',action='store_true')
    args=parser.parse_args();cases=check()
    if args.check:
        print('GECTI: sozdizimi, 36 tam yol kaydi ve saf islev denetimleri. Model/deney yuklenmedi.');return
    started=time.monotonic();out=None
    def status(phase,state='RUNNING'):
        value={'state':state,'phase':phase,'elapsed_seconds':round(time.monotonic()-started,2)}
        save(out/'status.json',value)
        with (out/'run.log').open('a',encoding='utf8') as stream:stream.write(json.dumps(value)+'\n')
        print(value,flush=True)
    try:
        from stable_p21 import digest,verify_lock
        protocol=read(BASE/'protocol.json');parent=ROOT/protocol['p149_run']
        sources=[ROOT/'a23/model_p150.py',ROOT/'a23/runtime.py',*sorted(BASE.glob('*.py')),BASE/'cases.json',BASE/'protocol.json',
                 parent/'details.json',parent/'receipt.json',ROOT/'experiments/p149_counterexamples/run.py',
                 ROOT/'experiments/p148_selector/run.py',ROOT/'training_controls/architecture_p21/calibrate.py',
                 ROOT/'training_controls/architecture_p21/gate_train.py',ROOT/'releases/p21-stable/lock.json']
        sources += [ROOT/'results_architecture_p21'/name for name in
                    ['calib-aligned-units.jsonl.gz','dev-aligned-units.jsonl.gz','admission-model.json','full-frequencies.json']]
        hashes={str(p.relative_to(ROOT)):digest(p) for p in sources}
        latest=BASE/'LATEST_COMPLETE.txt'
        if latest.exists() and not args.force:
            previous=Path(latest.read_text(encoding='utf8').strip());receipt=read(previous/'receipt.json')
            if receipt['status']=='COMPLETE' and receipt['sources_sha256']==hashes:
                print('Bu paket zaten tamamlandi: '+str(previous/'SONUC.md'));return
        out=BASE/'runs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');out.mkdir(parents=True,exist_ok=False)
        (BASE/'LATEST_RUN.txt').write_text(str(out)+'\n',encoding='utf8');status('verify_and_replay')
        lock=verify_lock()
        for name,expected in read(parent/'receipt.json')['inputs_sha256'].items():assert digest(ROOT/name)==expected,name
        save(out/'preregister.json',{'protocol':protocol,'sources_sha256':hashes,'a1_contract_id':lock['a1_contract_id']})
        replay=strict_replay(cases,parent);save(out/'strict-replay.json',replay)
        from a23.runtime import Tokenizer
        from a23.model_p150 import Scorer,load_gate
        from experiments.p148_selector.run import rows,compare
        from training_controls.architecture_p21.calibrate import train_fixed
        baseline=Tokenizer();scorer=Scorer(baseline.scorer)
        cal,dev=rows('calib'),rows('dev');status('recompute_scoped_proposals')
        new_cal,cal_change=predict(cal,baseline,scorer);save(out/'calib-proposals.json',cal_change)
        new_dev,dev_change=predict(dev,baseline,scorer);save(out/'dev-proposals.json',dev_change)
        old=read(ROOT/'results_architecture_p21/admission-model.json')
        fit=set(old['fit_documents']);threshold=set(old['threshold_documents'])
        assert not fit&threshold and {r['document'] for r in cal}==fit|threshold
        status('fit_model_specific_A2')
        frequencies=read(ROOT/'results_architecture_p21/full-frequencies.json')
        anchor,fitted=train_fixed(new_cal,frequencies,lambda d:'fit' if d in fit else 'threshold')
        save(out/'baseline-fit.json',anchor)
        fitted.update(version='P150-REFITTED-A2-1',scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
                      dependencies_sha256=hashes,production_selected=False,score_is_calibrated_probability=False)
        save(out/'admission-model.json',fitted);gate=load_gate(scorer,out)
        status('compare_unchanged_DEV_and_exact_diagnostics')
        comparison,_=compare(dev,new_dev,baseline.gate,gate)
        comparison['counts']={k.replace('p148','p150'):v for k,v in comparison['counts'].items()}
        save(out/'comparison.json',comparison)
        diag=diagnostics(cases,baseline,scorer,gate);save(out/'diagnostics.json',diag)
        # Contract checks, not assumptions that an experimental score must improve.
        model=Tokenizer(scorer,gate)
        for text in ['BU ZORUNLU BİR KURAL.','ÖZGÜR BUGÜN GELDİ.','Bu zorunlu bir kural.']:
            result=model.analyze_sentence(text);assert result['raw']==text and model.decode(result['input_ids'])==text
        try:Tokenizer(scorer,baseline.gate)
        except ValueError as error:assert str(error)=='A2_A3_MODEL_PAIR_MISMATCH'
        else:raise AssertionError('OLD_GATE_ACCEPTED_NEW_SCORER')
        save(out/'checks.json',{'pure_checks':structural_checks(),'old_gate_rejected':True,'roundtrip_cases':3,
                               'canonical_pair_and_cache_equality_checked':True})
        support={'fit_score_changed':sum(r['document'] in fit for r in cal_change['changes']),
                 'threshold_score_changed':sum(r['document'] in threshold for r in cal_change['changes'])}
        save(out/'calibration-support.json',support)
        c=comparison['counts'];lines=['# P150 — Başlık düzeltmesi ve tam yol denetimi','',
          '**Deney tamamlandı; kararlı seçim P21. Otomatik terfi yok.**','',
          '## Ölçüm değişikliği','',
          'P149 kayıtları eski ve yeni eşleştirmeyle tekrar okundu. Bu ölçüm değişikliği model başarısı değildir. Tam kök, kök türü, sıralı ek/türetim olayları ve son tür eşleşir. ADJ/PROPN karşılaştırması yalnız aynı köklü eksiz sözlük türü çifti için açık istisnadır.','',
          '```json',json.dumps(replay['counts'],ensure_ascii=False,indent=2),'```','',
          '## Aynı doğal DEV referansıyla karşılaştırma','',
          '| Ölçüm | P21 | P150 |','|---|---:|---:|']
        for suffix in ['selected_correct','accepted_correct','accepted_mismatch','accepted_unknown','accepted']:
            lines.append(f"| {suffix} | {c.get('p21_'+suffix,0)} | {c.get('p150_'+suffix,0)} |")
        lines += ['',f"Payda: {c['units']} çalışma birimi. Eski yarı otomatik etiketler değişmedi; bunlar bağımsız test sonucu değildir.",'',
          '## Ayrı tam yol tanıları','', '```json',json.dumps(diag['counts'],ensure_ascii=False,indent=2),'```','',
          '36 ajan taslağı eğitimde veya eşik seçiminde kullanılmadı. Eksik aday ve belirsiz/şema kayıtları ayrı tutuldu. Regresyonlar diagnostics.json ve comparison.json içinde saklandı.','',
          '## Kalibrasyon desteği','',f"Aynı 24 fit/17 eşik belgesinde yeni A2 fit edildi. Eşik: {fitted['threshold']}. Değişmiş puan desteği: {support}. Az/sıfır destek yeni düzeltmenin güveninin gösterildiği anlamına gelmez.",'',
          'Adaylar/ID’ler, fiziksel kök/ek yolu ve ham metin değişmedi. Yalnız başlık içindeki eksiz ADJ/PROPN çiftinin puanları, başlık harf özelliklerinin nötrleştirildiği ikinci skorla 0,5 oranında karıştırıldı. Başka aday kazanacaksa değişiklik iptal edildi. P147/P148 değişiklikleri birleştirilmedi. Kapalı TEST ve 84 metin kullanılmadı.','',
          'SONUC.md ve receipt.json hazır. Kullanıcı sonucu bildirdiğinde dosyalardan inceleme yapılabilir; koşuyu yeniden çalıştırmak gerekmez.']
        (out/'SONUC.md').write_text('\n'.join(lines),encoding='utf8')
        verify_lock();assert hashes=={str(p.relative_to(ROOT)):digest(p) for p in sources},'SOURCE_CHANGED'
        save(out/'receipt.json',{'status':'COMPLETE','sources_sha256':hashes,'a1_contract_id':scorer.a1_contract_id,
            'scorer_id':scorer.model_id,'gate_id':gate.model_id,'a2_refitted':True,'old_labels_changed':False,
            'sealed_test_used':False,'production_selected':False,'locked_files_verified':len(lock['files_sha256']),
            'elapsed_seconds':round(time.monotonic()-started,2)})
        latest.write_text(str(out)+'\n',encoding='utf8');status('done','COMPLETE')
        print('BITTI: '+str(out/'SONUC.md'),flush=True)
    except BaseException:
        if out is not None:
            status('error','FAILED')
            with (out/'run.log').open('a',encoding='utf8') as stream:stream.write(traceback.format_exc())
        raise


if __name__=='__main__':main()
