"""User-run, cached TRAIN-only evidence pilot. No score changes or model fit."""
import argparse
import ast
from collections import Counter,defaultdict
from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
import gzip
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
from experiments.p169_poss_acc_evidence.data import read,records
from experiments.p169_poss_acc_evidence.rules import inspect,pairs,VERSION


class Tee:
    def __init__(self,*streams):self.streams=streams
    def write(self,text):
        for stream in self.streams:stream.write(text);stream.flush()
        return len(text)
    def flush(self):
        for stream in self.streams:stream.flush()


def verify():
    for path in BASE.glob('*.py'):ast.parse(path.read_text(encoding='utf8'),filename=str(path))
    from experiments.p169_poss_acc_evidence.check_contract import check
    contract=check();lock=verify_lock();prep=read(BASE/'preparation-receipt.json')
    for name,expected in prep['sources_sha256'].items():
        path=(ROOT/name).resolve()
        if not path.is_relative_to(ROOT) or digest(path)!=expected:raise ValueError('P169_SOURCE_CHANGED:'+name)
    config=read(BASE/'config.json');parent=ROOT/config['protected_run']
    receipt=read(parent/'receipt.json')
    for name,expected in receipt['outputs_sha256'].items():
        assert digest(parent/name)==expected,('P169_P168_OUTPUT_CHANGED',name)
    data_root=ROOT/config['source_run'];data_receipt=read(data_root/'receipt.json')
    for name in ('split-audit.json','dataset-manifest.json','train-id-choices.jsonl.gz','validation-id-choices.jsonl.gz'):
        assert digest(data_root/name)==data_receipt['outputs_sha256'][name],name
    assert config['roles']==['train','heldout'] and not config['fit_or_threshold_search']
    assert not config['score_changes'] and not config['new_model_or_A2'] and not config['sealed_test_allowed']
    return {'P21_files':len(lock['files_sha256']),'pinned_sources':len(prep['sources_sha256']),
            'P168_outputs':len(receipt['outputs_sha256']),'contract':contract}


def protection(config,out):
    """Static scope and immutable output audit, explicitly not live rescoring."""
    assert config['score_changes'] is False and config['new_model_or_A2'] is False,'P169_PROTECTION_REQUIRES_OBSERVER_ONLY'
    parent=ROOT/config['protected_run'];result=read(parent/'result.json')
    assert result['state']=='COMPLETE'
    ledgers={s:{(r['id'],r['unit']):r for r in read(parent/(s+'-score-ledger.json'))} for s in ('calib','dev')}
    protected={};snapshot=[]
    for split,names in (('dev',('adj59','noun45','radikal2','A2_six')),('calib',('tilki1',))):
        controls=read(parent/(split+'-controls.json'))
        for name in names:
            rows=controls[name]['rows'];active=0;selected_in_pair=0
            for r in rows:
                ledger=ledgers[split][r['id'],r['unit']]
                possible=pairs(ledger['keys']);active+=bool(possible)
                selected_overlap=any(r['p168']['key'] in (p['poss'],p['acc']) for p in possible)
                selected_in_pair+=selected_overlap
                if name in ('adj59','noun45'):
                    assert r['p21']['key']==r['p168']['key'] and r['p21']['accepted']==r['p168']['accepted']
                if name in ('radikal2','tilki1','A2_six'):assert r['p168']['correct'] and r['p168']['accepted']
                snapshot.append({'split':split,'group':name,'id':r['id'],'unit':r['unit'],'raw':r['raw'],
                    'frozen_P168':r['p168'],'P169_pair_scope':possible,
                    'frozen_selection_in_pair':selected_overlap,'contextual_rule_evaluated':False,'live_decision_changed':False})
            protected[name]={'units':len(rows),'narrow_pair_scope_hits':active,
                'frozen_selection_in_pair':selected_in_pair,'scores_and_decisions_unchanged':True}
    assert protected['adj59']['units']+protected['noun45']['units']==104
    assert protected['radikal2']['units']==2 and protected['tilki1']['units']==1
    # Inventory overlap is a diagnostic, not a mutation. For example "kuru"
    # may have a selected bare ADJ and unselected kur+POSS / kur+ACC paths.
    # No corpus rule inference or production scoring occurs in this audit.
    atomic_json(out/'protected-control-records.json',snapshot)
    report={'mode':'STATIC_SCOPE_AND_IMMUTABLE_RECORDS_NOT_NEW_RUNTIME_REGRESSION','groups':protected,
            'candidate_pair_presence_is_not_rule_activation':True,
            'a3_score_changes':0,'a2_changes':0,'P168_DEV_counts':result['DEV_counts'],
            'P168_CALIB_counts':result['CALIB_counts'],'P168_A3_identity':result['a3_model_id'],
            'P168_A2_identity':result['a2_model_id'],'production_changed':False}
    atomic_json(out/'protection.json',report)
    return report


def evaluate(rows,role,out,tick):
    counts=Counter(rows=len(rows),eligible_targets=0,pairs=0,evaluable_pairs=0,
        reference_support=0,reference_conflict=0,abstained_pairs=0,reference_outside_pair=0,
        reference_outside_supported_pair=0,whole_target_predictions=0,
        whole_target_reference_support=0,whole_target_reference_conflict=0)
    reasons=Counter();per_doc=defaultdict(Counter);support_docs=set();support_roots=set()
    queue=[];profile=[]
    with gzip.open(out/(role+'-evidence.jsonl.gz'),'wt',encoding='utf8',compresslevel=3) as stream:
        for n,row in enumerate(rows):
            candidate_pairs=pairs(row['keys'])
            if candidate_pairs:
                counts['eligible_targets']+=1
                before=time.perf_counter()
                evidence=inspect(row['words'],row['index'],row['context_keys'])
                elapsed=time.perf_counter()-before
                if len(profile)<8:profile.append(elapsed)
                assert not evidence['changes_scores']
                reasons[evidence['reason']]+=1
                outcomes=[]
                for pair in evidence['pairs']:
                    counts['pairs']+=1;doc=per_doc[row['document']];doc['pairs']+=1
                    gold_inside=row['gold_key'] in (pair['poss'],pair['acc'])
                    if not gold_inside:
                        status='REFERENCE_OUTSIDE_PAIR';counts['reference_outside_pair']+=1
                        counts['reference_outside_supported_pair']+=pair['preference'] is not None
                    else:
                        counts['evaluable_pairs']+=1;doc['evaluable_pairs']+=1
                        if pair['preference'] is None:status='ABSTAIN';counts['abstained_pairs']+=1;doc['abstain']+=1
                        elif pair['preference']==row['gold_key']:
                            status='REFERENCE_SUPPORT';counts['reference_support']+=1;doc['reference_support']+=1
                            support_docs.add(row['document']);support_roots.add(json.loads(pair['preference'])[0])
                        else:status='REFERENCE_CONFLICT';counts['reference_conflict']+=1;doc['reference_conflict']+=1
                    outcomes.append({'poss':pair['poss'],'acc':pair['acc'],'preference':pair['preference'],'status':status})
                assert counts['pairs']>=counts['evaluable_pairs']
                prediction=evidence['predicted_key']
                if prediction:
                    counts['whole_target_predictions']+=1
                    counts['whole_target_reference_support' if prediction==row['gold_key'] else 'whole_target_reference_conflict']+=1
                record={k:row[k] for k in ('id','unit','document','words','index','keys','gold_key','source_gold','context_signature')}
                record.update(role=role,evidence=evidence,pair_reference_comparison=outcomes,
                    semantic_human_validation=False,labels_changed=False,eligible_as_new_training_gold=False)
                stream.write(json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n')
                # Keep all eligible cases on disk, including conflicts and abstentions.
                queue.append(record)
            if (n+1)%512==0 or n+1==len(rows):tick('inspect_'+role,done=n+1,total=len(rows),eligible=counts['eligible_targets'])
    assert counts['evaluable_pairs']==counts['reference_support']+counts['reference_conflict']+counts['abstained_pairs']
    evaluated=counts['evaluable_pairs'];decided=counts['reference_support']+counts['reference_conflict']
    summary={'counts':dict(counts),'abstention_reasons':dict(reasons),
        'reference_agreement_when_decided':counts['reference_support']/decided if decided else None,
        'pair_decision_coverage':decided/evaluated if evaluated else None,
        'support_documents':sorted(support_docs),'support_roots':sorted(support_roots),
        'per_document':{k:dict(v) for k,v in per_doc.items()},'first_up_to_8_eligible_seconds':profile,
        'predictions_are_diagnostic_only':True,'reference_warning':'Unchanged source labels, not independent semantic gold'}
    return summary,queue


def execute(out,tick):
    tick('verify_sources_and_frozen_P21_P168');verification=verify();config=read(BASE/'config.json')
    guards=protection(config,out)
    from experiments.p169_poss_acc_evidence.data import load
    rows,audit=load(ROOT,config,tick);atomic_json(out/'split-source-audit.json',audit)
    summaries={};queue=[];start=time.perf_counter()
    for role in ('train','heldout'):
        summaries[role],cases=evaluate(rows[role],role,out,tick);queue.extend(cases)
    # Review ordering is independent of rule fitting (there is no fit). Conflicts
    # remain in the full ledgers and are shown first, with a document cap.
    def category(r):
        ss={p['status'] for p in r['pair_reference_comparison']}
        if 'REFERENCE_CONFLICT' in ss:return 0
        if 'REFERENCE_SUPPORT' in ss:return 1
        return 2
    queue.sort(key=lambda r:(category(r),r['role'],r['document'],r['id'],r['unit']))
    excerpt=[];doc_cap=Counter();category_cap=Counter()
    for r in queue:
        c=category(r);key=(r['role'],r['document'],c)
        if doc_cap[key]>=2 or category_cap[c]>=20:continue
        excerpt.append(r);doc_cap[key]+=1;category_cap[c]+=1
    atomic_json(out/'review-queue.json',{'selection':'All conflicts retained in evidence ledgers; excerpt up to 20 per category, max 2/doc/role/category',
        'examples':excerpt,'agent_or_source_review_not_gold':True,'automatic_relabeling':False})
    total_support=sum(s['counts']['reference_support'] for s in summaries.values())
    total_conflicts=sum(s['counts']['reference_conflict'] for s in summaries.values())
    verdict='NO_TWO_SIDED_SUPPORT_IN_REUSED_SAMPLE' if not total_support and not total_conflicts else 'REFERENCE_CONFLICTS_NEED_REVIEW' if total_conflicts else 'EVIDENCE_FOUND_NOT_A_SELECTION_GAIN'
    atomic_json(out/'cost.json',{'device':'CPU','neural_training_steps':0,'A2_fit_pipelines':0,'model_inference_calls':0,
        'evidence_seconds':time.perf_counter()-start,'automatic_time_budget':None,
        'source_reuse':'P162 frozen candidates; no native candidate regeneration or vocabulary rebuild'})
    verification=verify()
    return {'state':'COMPLETE','verdict':verdict,'rule_version':VERSION,'roles':summaries,
        'verification':verification,'protection':guards['groups'],'source_audit':audit,
        'score_changes':0,'new_A2':False,'production_changed':False,'sealed_test_read':False,
        'no_runtime_accuracy_improvement_claimed':True,'human_semantic_validation':False}


def render(r):
    lines=['# P169 — TRAIN iyelik–belirtme kanıt pilotu','', 'Durum: '+r['state'],'']
    if r['state']!='COMPLETE':return '\n'.join(lines+[r['error'],'Ayrıntı: koşunun run.log dosyası.'])+'\n'
    lines+=['P21/P168 puanları ve A2 değişmedi. Bu bir kanıt ölçümüdür; seçim/kabul kazanımı değildir.',
        'Temiz = kaynak bütünlüğü denetlenmiş, bilinen şüpheli belgeler ve tam bağlam örtüşmeleri dışlanmış. İnsan doğruluğu garantisi yok.','',
        '| Ölçüm | TRAIN | TRAIN iç doğrulama |','|---|---:|---:|']
    for key,label in [('rows','Önbellekten okunan hedef'),('eligible_targets','Dar aday çifti olan hedef'),
        ('evaluable_pairs','Referansın çiftte bulunduğu karşıt'),('reference_support','Referansı destekleyen kanıt'),
        ('reference_conflict','Referansa ters kanıt'),('abstained_pairs','Kararsız karşıt'),
        ('reference_outside_pair','Referansı çift dışında kalan karşıt'),('whole_target_predictions','İki adaylı tanısal tercih')]:
        lines.append(f"| {label} | {r['roles']['train']['counts'][key]} | {r['roles']['heldout']['counts'][key]} |")
    lines+=['','Sonuç: '+r['verdict'],
        f"Toplam süre: {r['elapsed_seconds']:.2f} saniye. CPU; eğitim, indirme, GPU ve API yok.",
        '104 kontrol + iki radikal + tilki + altı A2 kazanımı: kayıt hash ve dar kural kapsamı denetimi geçti. Canlı regresyon yeniden çalıştırılmadı.',
        'İç doğrulama ayrı TRAIN belgeleridir; P162 seçiminde önceden kullanıldı, bağımsız test değildir.',
        'G1 basit cümle varsayımıdır; fiilin sözcüksel istemi ve anlamı kanıtlanmaz. Destek tek başına doğru seçim garantisi değildir.',
        'Tam kayıtlar: train-evidence.jsonl.gz / heldout-evidence.jsonl.gz. İnceleme kuyruğu: review-queue.json.',
        'Sıfır destek veya çelişki teknik hata sayılmaz; otomatik kural genişletme, eşik arama veya yeniden koşu yok.']
    return '\n'.join(lines)+'\n'


def launch():
    if (BASE/'LATEST_COMPLETE.txt').exists():print('P169 tamamlanmis; SONUC.md dosyasini oku. Otomatik tekrar yok.');return 0
    lock=BASE/'RUNNING.lock'
    try:fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:print('RUNNING.lock mevcut; once calisan kosuyu kontrol et.');return 2
    with os.fdopen(fd,'w') as stream:stream.write(str(os.getpid()))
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
                    with (BASE/'GUNLUK.log').open('a',encoding='utf8') as stream:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
                    print(json.dumps(row,ensure_ascii=False),flush=True)
                try:tick('starting');result=execute(out,tick)
                except BaseException as exc:
                    traceback.print_exc();result={'state':'FAILED','error':str(exc) or repr(exc),'error_type':type(exc).__name__,'production_changed':False}
                result.update(run=str(out),elapsed_seconds=time.monotonic()-started)
                for p in (BASE/'result.json',out/'result.json'):atomic_json(p,result)
                for p in (BASE/'SONUC.md',out/'SONUC.md'):p.write_text(render(result),encoding='utf8')
                if result['state']=='COMPLETE':
                    hashes={p.name:digest(p) for p in out.iterdir() if p.is_file() and p.name not in ('run.log','status.json')}
                    atomic_json(out/'receipt.json',{'outputs_sha256':hashes,'preparation_sha256':digest(BASE/'preparation-receipt.json')})
                    (BASE/'LATEST_COMPLETE.txt').write_text(str(out)+'\n',encoding='utf8')
                tick('complete' if result['state']=='COMPLETE' else 'stopped',state=result['state'])
                return 0 if result['state']=='COMPLETE' else 1
    finally:lock.unlink(missing_ok=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    if args.check:
        print(json.dumps(verify(),ensure_ascii=False));print('Hazirlik kontrolu gecti; TRAIN kanit pilotu calistirilmadi.')
    else:sys.exit(launch())
