"""Read-only P21 diagnosis and shadow heuristic audit; no A3/A2 mutation."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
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


def save(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def read(path):return json.loads(path.read_text(encoding='utf8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def target_offset(row):
    if 'target_start' in row:
        start=row['target_start']
        assert row['text'][start:start+len(row['target'])]==row['target']
        return start
    hits=list(re.finditer(r'(?<!\w)'+re.escape(row['target'])+r'(?!\w)',row['text']))
    if len(hits)!=1:raise ValueError('TARGET_NOT_UNIQUE:'+row['id'])
    return hits[0].start()


def validate():
    rows=read(BASE/'cases.json')
    assert len(rows)==28 and len({r['id'] for r in rows})==28
    assert Counter(r['family'] for r in rows)==dict.fromkeys(['object','caps','ancak','together'],7)
    for row in rows:
        target_offset(row)
        assert row['allowed'] and row['eligible_as_training_label'] is False
        assert row['kind'] in ('clear','ambiguous','schema','provisional')
        for p in row['allowed']:
            assert p['pos'] in ('NOUN','PROPN','ADJ','ADV','ADP','CONJ')
    return rows


def matches(key,pattern):
    _,_,events,final=json.loads(key); events={e[0] for e in events}
    return (final==pattern['pos'] and set(pattern.get('require',[]))<=events
            and not set(pattern.get('forbid',[]))&events)


def hypothesis(family,words,index,keys):
    """Deliberately simple hypotheses to challenge, never runtime corrections."""
    word=words[index]; previous=words[index-1].lower() if index else ''
    following=words[index+1].lower() if index+1<len(words) else ''
    wanted=None
    if family=='object' and following=='görmek':
        wanted={'pos':'NOUN','require':['CASE_ACC'],'forbid':['POSS_2_SING','POSS_3_SING','POSS_3_PLUR']}
    elif family=='caps' and word.isupper():
        wanted={'pos':'ADJ'}
    elif family=='ancak' and (following[:1].isdigit() or following in ('bir','iki','üç','dört','beş','on','yirmi')):
        wanted={'pos':'ADV'}
    elif family=='together' and previous!='ile' and not previous.endswith(('la','le')):
        wanted={'pos':'ADV'}
    if wanted is None:return None
    return [key for key in keys if matches(key,wanted)]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');parser.add_argument('--force',action='store_true')
    args=parser.parse_args();rows=validate()
    if args.check:
        print('28 kaydin yapisi/hedef konumlari gecerli. P21 yuklenmedi; deney calistirilmadi.');return
    started=time.monotonic()
    files=[BASE/'run.py',BASE/'cases.json',ROOT/'releases/p21-stable/lock.json',ROOT/'experiments/p148_selector/review.jsonl']
    hashes={str(p.relative_to(ROOT)):sha(p) for p in files}
    latest=BASE/'LATEST_COMPLETE.txt'
    if latest.exists() and not args.force:
        previous=Path(latest.read_text(encoding='utf8').strip())
        if (previous/'receipt.json').exists():
            receipt=read(previous/'receipt.json')
            if receipt['status']=='COMPLETE' and receipt['inputs_sha256']==hashes:
                print('Ayni paket zaten tamamlanmis. Mevcut sonuc: '+str(previous/'SONUC.md'));return
    out=BASE/'runs'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out.mkdir(parents=True,exist_ok=False)
    (BASE/'LATEST_RUN.txt').write_text(str(out)+'\n',encoding='utf8')
    def log(phase,state='RUNNING',done=0):
        value={'state':state,'phase':phase,'completed':done,'total':len(rows),'elapsed_seconds':round(time.monotonic()-started,2)}
        save(out/'status.json',value)
        with (out/'run.log').open('a',encoding='utf8') as stream:stream.write(json.dumps(value)+'\n')
        print(value,flush=True)
    try:
        log('load_frozen_P21')
        from stable_p21 import verify_lock
        from a23.runtime import Tokenizer
        from context_p21 import prepare_text
        from boundary_p21 import boundaries
        from candidates_p21 import encodable
        lock=verify_lock();model=Tokenizer();results=[]
        for row in rows:
            plan=prepare_text(row['text']);start=target_offset(row)
            found=[(j,u) for j,u in enumerate(plan.units) if u.start==start and u.end==start+len(row['target'])]
            if len(found)!=1:raise ValueError('TARGET_BOUNDARY:'+row['id'])
            j,unit=found[0];words=plan.words(unit);native=model.analyzer.candidates(row['target'])
            keys=sorted({p['key'] for p in native['paths'] if encodable(p,model.codec)})
            decision=model.ranker.choose(words,unit.index,native['paths'],model.codec)
            selected=decision['path']['key'] if decision else None
            if 'cached_selected_key' in row and selected!=row['cached_selected_key']:
                raise ValueError('CACHED_P21_CHANGED:'+row['id'])
            available=[any(matches(k,p) for k in keys) for p in row['allowed']]
            admitted=model.gate.decide(row['target'],decision,native['search_complete'],bool(decision and encodable(decision['path'],model.codec)))
            accepted=bool(admitted['accepted'] and boundaries(plan)[j]['allowed'])
            projected=hypothesis(row['family'],words,unit.index,keys)
            if not native['search_complete']:audit='INCOMPLETE_SEARCH_UNRESOLVED'
            elif projected is None:audit='NOT_TRIGGERED'
            elif not projected:audit='PROPOSED_READING_UNAVAILABLE'
            elif not all(available):audit='REFERENCE_READING_UNAVAILABLE_NOT_SELECTOR_ERROR'
            elif any(not any(matches(k,p) for p in row['allowed']) for k in projected):audit='COUNTEREXAMPLE'
            elif any(not any(matches(k,p) for k in projected) for p in row['allowed']):audit='WOULD_ERASE_ALTERNATIVE'
            else:audit='COMPATIBLE_WITH_AGENT_DRAFT'
            selected_matches=bool(selected and any(matches(selected,p) for p in row['allowed']))
            if not native['search_complete']:diagnosis='INCOMPLETE_SEARCH'
            elif not all(available):diagnosis='A1_READING_GAP_NOT_SELECTOR_ERROR'
            elif row['kind']!='clear':diagnosis='REVIEW_OR_AMBIGUITY_REMAINS'
            elif selected_matches:diagnosis='SELECTION_COMPATIBLE_WITH_DRAFT'
            else:diagnosis='SELECTOR_MISMATCH_TO_AGENT_DRAFT'
            results.append({**row,'native_complete':native['search_complete'],'candidate_keys':keys,
                'allowed_readings_available':available,'selected_key':selected,'accepted':accepted,
                'diagnosis':diagnosis,'shadow_proposed_keys':projected,'hypothesis_audit':audit,
                'runtime_changed':False})
            log(row['id'],done=len(results))
        save(out/'details.json',results)
        family={}
        for name in ('object','caps','ancak','together'):
            group=[r for r in results if r['family']==name]
            counts=Counter(r['hypothesis_audit'] for r in group)
            family[name]={'audit_counts':dict(counts),'diagnoses':dict(Counter(r['diagnosis'] for r in group)),
                          'automatic_runtime_change_allowed':False,
                          'next_action':'REJECT_BROAD_HEURISTIC' if counts['COUNTEREXAMPLE'] or counts['WOULD_ERASE_ALTERNATIVE'] else 'REQUIRES_REVIEW_AND_NATURAL_CALIBRATION',
                          'counterexample_ids':[r['id'] for r in group if r['hypothesis_audit'] in ('COUNTEREXAMPLE','WOULD_ERASE_ALTERNATIVE')]}
        save(out/'comparison.json',family)
        lines=['# P149 — Dört ailede karşı örnek denetimi','',
            'P21/A3/A2 değişmedi. Yeni eğitim veya kalibrasyon yapılmadı. 24 ajan yazımı örnek + 4 eski DEV hedefi incelendi; bunlar bağımsız altın veri değildir. Gölgede sınanan kestirmeler yalnız öneri kümeleridir; modele uygulanmaz.', '',
            '| Aile | Kestirmeye karşı örnekler | Sonraki adım |','|---|---|---|']
        for name,report in family.items():lines.append(f"| {name} | {', '.join(report['counterexample_ids']) or 'Bu sette saptanmadı'} | {report['next_action']} |")
        lines+=['','Adayı bulunmayan veya araması eksik okumalar seçici hatası sayılmadı. Çok okuma/şema farkı olan satırlar zorla tek etikete indirgenmedi. COMPATIBLE_WITH_AGENT_DRAFT yalnız bu taslakla uyumdur; genel kural doğruluğu değildir.','',
                '## Dört eski hedef','']
        for r in results:
            if r['origin']=='REUSED_DEV_AGENT_REVIEW':lines.append(f"- **{r['target']}**: `{r['diagnosis']}`; öneri denetimi `{r['hypothesis_audit']}`; P21 kabulü: {r['accepted']}.")
        lines+=['','## Cümle bazında kayıt','']
        for r in results:
            lines += [f"### {r['id']} — {r['target']}",'',r['text'],'',r['reason'],'',f"Tanı: `{r['diagnosis']}`. Kestirme: `{r['hypothesis_audit']}`.",'']
        (out/'SONUC.md').write_text('\n'.join(lines),encoding='utf8')
        verify_lock();assert hashes=={str(p.relative_to(ROOT)):sha(p) for p in files},'INPUT_CHANGED'
        save(out/'receipt.json',{'status':'COMPLETE','inputs_sha256':hashes,'a1_contract_id':lock['a1_contract_id'],
             'scorer_id':model.scorer.model_id,'gate_id':model.gate.model_id,'runtime_changed':False,
             'training_labels_changed':False,'sealed_test_used':False,'locked_files_verified':len(lock['files_sha256']),
             'elapsed_seconds':round(time.monotonic()-started,2)})
        latest.write_text(str(out)+'\n',encoding='utf8');log('done','COMPLETE',len(results))
        print('BITTI. Sonuc: '+str(out/'SONUC.md'),flush=True)
    except BaseException:
        log('error','FAILED')
        with (out/'run.log').open('a',encoding='utf8') as stream:stream.write(traceback.format_exc())
        raise


if __name__=='__main__':main()
