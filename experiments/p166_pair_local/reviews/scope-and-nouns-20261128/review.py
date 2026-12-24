"""Saved-record audit and one fixed routing calculation; no model execution."""
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BASE = ROOT/'experiments/p166_pair_local'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def rows(path):
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:
            yield json.loads(line)


def save(name, value):
    (HERE/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


REVIEWS = {
    ('dev','rulo'):('NOUN_SUPPORTED','REFERENCE_SUPPORTED','rulo şeklinde: şekil bildiren adın isim tamlamasındaki kullanımı; yerel ADJ üstünlüğü yeterli değil.'),
    ('dev','vakıf'):('ADJ_SUPPORTED','REFERENCE_SUSPECT','haklarına vakıf: nitelik/durum okuması; kaynak NOUN etiketi temiz negatif sayılmamalı.'),
    ('dev','ceberut'):('ADJ_SUPPORTED','REFERENCE_SUSPECT','Patron ceberut, ters...: sıralanan nitelik yüklemleri; kaynak NOUN şüpheli.'),
    ('dev','çekirdek'):('UNRESOLVED','POS_CONVENTION','çekirdek değerler: metaforik adla niteleme ve sözcük türü ayrımı netleştirilmeli; iki kaynak uyumlu kabul kaybı korunur.'),
    ('dev','konserve'):('UNRESOLVED','POS_CONVENTION','konserve mantar: ürün/işleme türü ile sıfat işlevi arasındaki etiketleme geleneği kesinleşmedi.'),
    ('calib','tilki'):('NOUN_SUPPORTED','REFERENCE_SUPPORTED','yengeç, tilki, kurt ve kuş gibi hayvanlar: sıralanan hayvan adı; ADJ değişimi hatalı görünüyor.'),
    ('calib','vokal'):('NOUN_SUPPORTED','REFERENCE_SUPPORTED','vokal yaptığı: yapılan etkinliği adlandırıyor; yeni ADJ seçimi bağlamla desteklenmiyor.'),
    ('calib','telif'):('NOUN_SUPPORTED','REFERENCE_SUPPORTED','telif kapsamında: kapsam ilişkisinin ad ögesi; ADJ dönüşümü gerekçesiz.'),
    ('calib','kupon'):('NOUN_SUPPORTED','REFERENCE_SUPPORTED','kupon ödemeli: ödeme türünün/ad nesnesinin kullanımı; her öndeki niteleyici ADJ değildir.'),
    ('calib','sari'):('NOUN_SUPPORTED','REFERENCE_SUSPECT','sari giyen: giyilen şeyin adı okuması; kaynak ADJ ile uyuşma temiz kazanım değildir.'),
    ('calib','lirik'):('ADJ_SUPPORTED','REFERENCE_SUSPECT','lirik fok destanı: eserin niteliği; kaynak NOUN temiz negatif değildir.'),
    ('calib','asalak'):('UNRESOLVED','NOMINALIZATION_CONVENTION','asalak gibi: ad/kişileştirme/adlaşma ayrımı için sözleşme incelemesi gerekli; yalnız gibi komşuluğu evrensel engel olmaz.'),
    ('calib','hasıl'):('UNRESOLVED','COMPOUND_PREDICATE_CONVENTION','maksat hasıl olur: birleşik yüklemde kök türünü sırf yüzey görevinden yeniden etiketleme.')}


def main():
    run = Path((BASE/'LATEST_RUN.txt').read_text(encoding='utf8').strip())
    result, comparison = read(run/'result.json'), read(run/'comparison.json')
    receipt, prep = read(run/'receipt.json'), read(BASE/'preparation-receipt.json')
    assert sha(BASE/'preparation-receipt.json') == receipt['preparation_sha256']
    for name,h in receipt['outputs_sha256'].items(): assert sha(run/name)==h,name
    for name,h in prep['sources_sha256'].items(): assert sha(ROOT/name)==h,name
    lock = read(ROOT/'releases/p21-stable/lock.json')
    for name,h in lock['files_sha256'].items(): assert sha(ROOT/name)==h,name
    previous = HERE.parent/'result-review-20261127'
    for name,h in read(previous/'receipt.json')['outputs_sha256'].items(): assert sha(previous/name)==h,name
    units = list(rows(run/'dev-admission-decisions.jsonl.gz'))
    proposed = {(r['id'],r['unit']):r for r in rows(run/'dev-proposals.jsonl.gz')}
    unchanged = 0
    for old in rows(ROOT/'results_architecture_p21/dev-aligned-units.jsonl.gz'):
        key = (old['id'],old['unit'])
        if key not in proposed: continue
        new = proposed[key]
        if not new['p166_score_changed']:
            assert new['decision']==old['decision'],key
            assert all(new[k]==old[k] for k in ('boundary','search_complete','encodable')),key
            unchanged += 1
    losses = []
    for r in comparison['changes']:
        if not r['lost_correct_accepts'] or r['score_changed']: continue
        a,b = r['p21']['gate'],r['p166']['gate']
        losses.append({'id':r['id'],'unit':r['unit'],'raw':r['raw'], 'text':r['text'],
            'old_score':a['risk_score'],'new_score':b['risk_score'],
            'old_threshold':a['threshold'],'new_threshold':b['threshold'],
            'score_delta':b['risk_score']-a['risk_score'],
            'threshold_delta':b['threshold']-a['threshold'],
            'new_margin':b['risk_score']-b['threshold'],
            'new_score_reaches_old_threshold':b['risk_score']>=a['threshold'],
            'decision_and_safety_inputs_unchanged':True})
    assert len(losses)==6 and sum(r['new_score_reaches_old_threshold'] for r in losses)==3
    routed, restored, by_uid = Counter(), [], {}
    for r in units:
        # Reference/correctness values are used only to summarize afterwards.
        # Routing itself depends ONLY on the saved score-change flag.
        choice = r['p166'] if r['score_changed'] else r['p21']
        by_uid[r['id'],r['unit']] = choice
        routed['selected_correct'] += choice['correct']
        routed['accepted'] += choice['accepted']
        category = 'unknown' if not r['source_label_resolved'] else 'correct' if choice['correct'] else 'mismatch'
        routed['accepted_'+category] += choice['accepted']
        if choice['accepted'] != r['p166']['accepted']:
            assert choice['correct'] and choice['accepted'] and not r['score_changed']
            restored.append({'id':r['id'],'unit':r['unit'],'raw':r['raw']})
    controls = read(run/'controls.json')
    for group in ('adj59','noun45'):
        for r in controls[group]['rows']:
            actual = by_uid[r['id'],r['unit']]
            assert actual['key']==r['p21']['key'] and actual['accepted']==r['p21']['accepted']
    for r in controls['radikal2']['rows']:
        assert by_uid[r['id'],r['unit']]['correct'] and by_uid[r['id'],r['unit']]['accepted']
    assert len(restored)==6 and unchanged==23102
    assert routed['accepted_correct']==19296 and routed['accepted_mismatch']==174
    ledgers = {split:read(run/(split+'-score-ledger.json')) for split in ('dev','calib')}
    losses_ids = {(r['id'],r['unit']) for r in comparison['changes'] if r['selection_losses']}
    calib_ids = {(r['id'],r['unit']) for r in ledgers['calib'] if r['rule_activated']}
    calib = {(r['id'],r['unit']):r for r in rows(run/'calib-proposals.jsonl.gz') if (r['id'],r['unit']) in calib_ids}
    cases, coefficient_limits = [], []
    for split, ledger in ledgers.items():
        for r in ledger:
            if not r['rule_activated']: continue
            key = (r['id'],r['unit'])
            a = next(i for i,k in enumerate(r['keys']) if json.loads(k)[1]=='ADJ'); n = 1-a
            local = r['P21']['local'][a]-r['P21']['local'][n]
            context = r['P21']['context'][n]-r['P21']['context'][a]
            if r['raw'] in ('radikal','rulo','tilki','vokal'):
                coefficient_limits.append({'split':split,'id':r['id'],'unit':r['unit'],'raw':r['raw'],
                    'local_ADJ_advantage':local,'context_NOUN_advantage':context,
                    'tie_at_context_coefficient':local/context,
                    'meaning':'For total=local+alpha*context, ADJ wins below this value; NOUN wins above. Ties not used.'})
            if split=='dev' and key not in losses_ids: continue
            source = proposed[key] if split=='dev' else calib[key]
            reading, reference, reason = REVIEWS[split,r['raw']]
            cases.append({'split':split,'id':r['id'],'unit':r['unit'],'raw':r['raw'],'text':r['text'],
                'source_key_unchanged':source['gold_key'],'P21_key':r['P21_key'],'P166_key':r['P166_key'],
                'linguistic_reading':reading,'reference_review':reference,'reason':reason,
                'scores':r['P21'],'authority':'ASSISTANT_REVIEW_NOT_INDEPENDENT_HUMAN_GOLD',
                'eligible_for_training':False,'label_changed':False})
    assert len(cases)==15
    summary = {'kind':'EXISTING_RECORD_AUDIT_NO_NEW_EXPERIMENT','run':str(run),
        'unchanged_complete_decisions_and_safety_inputs_verified':unchanged,
        'A2_losses':6,'new_score_above_old_threshold':3,'new_score_below_old_threshold':3,
        'fixed_routing_arithmetic_not_new_runtime_result':dict(routed),
        'routing_rule':'P166 gate decision only when P166 A3 changed scores; otherwise frozen P21 decision',
        'restored_accepts':restored,'controls_preserved':104,'radikal_targets_still_accepted':2,
        'remaining_source_selection_losses':result['counts']['selection_losses'],
        'remaining_source_correct_accept_losses':2,
        'new_A2_design_requirements':['Separate model-bound composite gate identity; include both delegates and routing version.',
            'Runtime proof must cover complete total/local/context vectors, canonical candidates, evidence and safety inputs; same winning path alone is insufficient.',
            'Provenance must come from the scorer/adapter, not labels, record IDs or audit flags.',
            'P166-specific newly fitted gate remains on changed-score branch. Frozen P21 gate never scores changed evidence.',
            'Do not relax existing A2/A3 binding checks. A2 never changes the selected physical path.',
            'Composite policy needs CALIB checking before deployment; global gate fit does not prove changed-subset reliability.'],
        'noun_review_rows':15,'noun_review_authority':'AGENT_ONLY',
        'A3_conclusion':'No validated universal scalar repair; radikal requires alpha<0.642977 while vokal NOUN requires alpha>0.876056.',
        'verified_run_outputs':len(receipt['outputs_sha256']),'verified_pinned_sources':len(prep['sources_sha256']),
        'verified_P21_files':len(lock['files_sha256']),
        'forward_passes':0,'training_steps':0,'runtime_changed':False,'labels_changed':False,
        'threshold_changed':False,'new_experiment':False,
        'limits':['This is stored-decision accounting, not measured runtime performance or independent accuracy.',
            'A2 isolation does not fix A3 noun selection errors; two original correct accepts remain lost.',
            'No new threshold, lexical exception, gold label or universal noun-context blocker was selected.']}
    sources = [run/n for n in ('result.json','receipt.json','comparison.json','controls.json','dev-admission-decisions.jsonl.gz',
        'dev-proposals.jsonl.gz','calib-proposals.jsonl.gz','dev-score-ledger.json','calib-score-ledger.json')]
    sources += [ROOT/'results_architecture_p21/dev-aligned-units.jsonl.gz',BASE/'rules.py',ROOT/'a23/model_p166.py',ROOT/'a23/runtime.py']
    summary['sources_sha256'] = {str(p.relative_to(ROOT)):sha(p) for p in sources}
    save('A2-losses.json',losses);save('noun-review.json',cases);save('coefficient-limits.json',coefficient_limits)
    save('summary.json',summary)
    save('receipt.json',{'script_sha256':sha(Path(__file__)),
        'outputs_sha256':{n:sha(HERE/n) for n in ('README.md','A2-losses.json','noun-review.json','coefficient-limits.json','summary.json')}})
    print(json.dumps({'A2_losses':len(losses),'routed_saved_correct_accepts':routed['accepted_correct'],
        'controls_preserved':104,'noun_review_rows':len(cases),'P21_files':len(lock['files_sha256']),'forward_passes':0}))


if __name__=='__main__':
    main()
