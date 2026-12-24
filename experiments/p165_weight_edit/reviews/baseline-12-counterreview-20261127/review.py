"""Existing-record counterreview. No model/analyzer imports or label changes."""
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PREVIOUS = HERE.parent/'selector-errors-20261127'
RUN = ROOT/'experiments/p165_weight_edit/runs/20261127T183205843593Z'
VOCAB = ROOT/'experiments/p162_id_selector/runs/20261127T175648228748Z/vocabulary.json'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def rows(path):
    with gzip.open(path,'rt',encoding='utf8') as stream:
        for line in stream:
            yield json.loads(line)


def save(name,data):
    (HERE/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def uid(r):
    return (r['id'],r['unit'])


EVIDENCE = {
 ('3.7.7',44):('SAME_SENTENCE_ADJECTIVE_CONTROL','Aynı cümlenin sonundaki sıfıra yakın ADJ seçiliyor. Konum, harf biçimi ve sözdizimi birlikte farklı; tek başına büyük harfin nedenselliği kanıtlanmadı.'),
 ('3.194.42',18):('FALLBACK_ADJECTIVE_CONTROL','Manyetik kimlik tasmaları örneğinde P21 ADJ seçiyor; mikro ağ burada da kapsam dışında. P21 aday motorunun sıfat yolunu taşıdığını destekler.'),
 ('3.99.19',0):('SUSPECT_NOUN_REFERENCE','Radikal islam başlığında niteleme var; NOUN etiketi temiz isim karşı örneği olarak kullanılamaz.'),
 ('3.99.20',6):('EXISTING_REGRESSION_GUARD','Radikal bir islam hareketi: mevcut 59 koruma örneğinden biri; P21 ADJ, mikro NOUN seçmiş.'),
 ('3.121.14',0):('SUSPECT_NOUN_REFERENCE','Radikal sağcı partinin ifadesi hedef radikal sağcılar ile aynı niteleme işlevini taşıyor; kaynak NOUN etiketi şüpheli.'),
 ('3.139.25',22):('SAME_DOCUMENT_ADJECTIVE_CONTROL','Çıplak ayak ifadesinin metin içindeki kullanımı iki modelde ADJ. Başlıkta PROPN seçimi ayrı bir hata türüdür; harf biçiminin tek başına neden olduğu ölçülmedi.'),
 ('3.137.19',2):('NOUN_READING_COUNTEREXAMPLE_REFERENCE_SUSPECT','İkinci sevgili, Süleyman Beydi: kişi adı/isim okuması destekleniyor. Kaynak ADJ olduğundan bu temiz kaynak-altın negatif değil, ajan inceleme karşı örneğidir.'),
 ('3.297.35',10):('SUSPECT_NOUN_REFERENCE','Sevgili ablacığım hitabındaki NOUN etiketi, Sevgili kızım hedefiyle işlev bakımından tutarsız görünüyor. Mikro ADJ seçimini otomatik kayıp sayma.'),
 ('3.297.58',6):('SUSPECT_NOUN_REFERENCE','Sevgili oğlum hitabında niteleme var; NOUN etiketi temiz isim karşı örneği değildir.'),
 ('3.7.38',4):('SUSPECT_NOUN_REFERENCE','Sevgili Karıma hitabında kaynak NOUN; hitap nitelemesi için bu etiket güvenilir karşı örnek sayılmadı.'),
 ('3.248.62',26):('SUFFIXED_NOUN_GUARD_NOT_STRICT_PAIR','Eşi ve yakınlarıyla: yakın kişi/yakınlar isim okuması destekleniyor. Ek zinciri farklı olduğu için eksiz yakın için sıkı karşı çift sayılmaz; zincir yorumunun tamamı yeniden doğrulanmadı.'),
}


def main():
    protected = {str(p.relative_to(ROOT)):sha(p) for p in PREVIOUS.iterdir() if p.is_file()}
    candidates = read(PREVIOUS/'baseline-error-candidates.json')
    guards = read(PREVIOUS/'micro-regression-guards.json')
    assert len(candidates)==12 and len(guards)==59
    assert len({uid(r) for r in candidates+guards})==71
    vocabulary=read(VOCAB)
    targets={uid(r) for r in candidates+guards}|set(EVIDENCE)
    old_path=ROOT/'results_architecture_p21/dev-aligned-units.jsonl.gz'
    best_path=RUN/'best_epoch4/dev-proposals.jsonl.gz'
    edited_path=RUN/'edited_epoch4/dev-proposals.jsonl.gz'
    old={uid(r):r for r in rows(old_path) if uid(r) in targets}
    best={uid(r):r for r in rows(best_path) if uid(r) in targets}
    edited={uid(r):r for r in rows(edited_path) if uid(r) in targets}
    assert targets <= old.keys() & best.keys() & edited.keys()
    receipt=read(RUN/'receipt.json')
    for name,expected in receipt['outputs_sha256'].items():
        assert sha(RUN/name)==expected,name
    def record(key):
        a,b,c=old[key],best[key],edited[key]
        assert a['gold_key']==b['gold_key']==c['gold_key']
        return {'id':key[0],'unit':key[1],'document':b['document'],'raw':b['raw'],'text':b['text'],
                'source_key_unchanged':b['gold_key'],'P21_key':a['decision']['path']['key'],
                'epoch4_key':b['decision']['path']['key'],'edited_key':c['decision']['path']['key'],
                'micro_in_scope':b['p162_in_scope'],'micro_scores_changed':b['p162_score_changed'],
                'source_candidate_reachable':b['reachable'],
                'authority':'ASSISTANT_REVIEW_NOT_INDEPENDENT_HUMAN_GOLD',
                'eligible_for_training':False,'labels_changed':False}
    output=[]
    for r in candidates:
        key=uid(r); x=record(key)
        target=json.loads(x['source_key_unchanged']); baseline=json.loads(x['P21_key']); neural=json.loads(x['epoch4_key'])
        assert target[1:]==['ADJ',[],'ADJ'] and x['source_candidate_reachable']
        assert baseline[0]==neural[0]==target[0] and baseline[2]==neural[2]==[]
        root=target[0]; root_id=vocabulary['roots'].get(root)
        x['root_id_in_micro_vocabulary']=root_id
        x['linguistic_reading']='CONTEXT_SUPPORTS_ADJ_OVER_SELECTED_NOUN_OR_PROPN'
        if not x['micro_in_scope']:
            assert root in ['manyetik','mazbut'] and root_id is None
            assert x['P21_key']==x['epoch4_key']==x['edited_key']
            assert not x['micro_scores_changed']
            x['category']='P21_ADJ_NOUN_ERROR_MICRO_FALLBACK'
            x['reason']='Niteleme okuması güçlü; fakat mikro sözlük hedef kökü içermiyor ve kayıt kapsam dışı. Çıktı P21 puanlarını koruyor. Öğrenilmiş mikro karar olarak sayılamaz.'
            x['fallback_evidence']='Missing target root is independently sufficient to prevent neural scoring; per-token first fallback branch was not logged.'
            x['support_ids']=[['3.194.42',18]] if root=='manyetik' else []
        elif baseline[1]=='PROPN':
            assert root=='çıplak'
            x['category']='P21_ADJ_PROPN_ERROR_OUTSIDE_PURE_ADJ_NOUN'
            x['reason']='ÇIPLAK AYAK başlığında çıplak ayak niteleniyor. P21 özel ad, mikro ise isim seçiyor; P21 açısından saf ADJ–NOUN ayrımına katılmamalı.'
            x['support_ids']=[['3.139.25',22]]
        else:
            assert baseline[1]==neural[1]=='NOUN' and root_id is not None
            x['category']='ACTIVE_SAME_ROOT_CHAIN_ADJ_NOUN_ERROR'
            if root=='yakın':
                x['reason']='SIFIRA YAKIN ŞANS: yakınlık/ölçü niteliği, kişi bildiren yakın adı değil. Aynı cümlenin sonundaki ADJ okuması mevcut sözleşmede destek kontrolü sağlar.'
                x['support_ids']=[['3.7.7',44],['3.248.62',26]]
            elif root=='radikal':
                x['reason']='Radikal sağ/sağcılar ifadesinde radikal niteleyici. Aynı işlevde NOUN etiketlenmiş komşu kayıtlar temiz negatif değildir; gövdeyi daima ADJ yapan kural çıkarılmadı.'
                x['support_ids']=[['3.99.20',6],['3.99.19',0],['3.121.14',0]]
            else:
                assert root=='sevgili'
                x['reason']='Sevgili kızım hitabında sevgili niteleyici; kişi adı anlamındaki ikinci sevgili karşı bağlamdır. Benzer hitaplarda değişen kaynak etiketleri ayrıca şüpheli sayıldı.'
                x['support_ids']=[['3.137.19',2],['3.297.35',10],['3.297.58',6],['3.7.38',4]]
        x['negative_evidence_limit']=('DEV ve CALIB P165 kayıtlarında bu kök için temiz, eksiz, aynı zincirli NOUN karşı bağlamı saptanmadı; yokluğu dilde yokluk değildir.'
            if root in ['manyetik','mazbut','radikal','yakın','çıplak'] else
            'İsim okumasını destekleyen bağlam mevcut, fakat kaynak etiketi şüpheli; insan doğrulamalı negatif değildir.')
        output.append(x)
    evidence=[]
    for key,(category,reason) in EVIDENCE.items():
        x=record(key); x.update(category=category,reason=reason)
        evidence.append(x)
    changes={uid(r):r for r in read(RUN/'best_epoch4/comparison.json')['changes']}
    guard_ledger=[]
    for g in guards:
        key=uid(g); a,b=old[key],best[key]
        assert a['correct'] and a['reachable'] and not b['correct']
        assert a['decision']['path']['key']==g['source_key_unchanged']==g['P21_key']
        assert b['decision']['path']['key']==g['epoch4_key']
        assert changes[key]['old_correct'] and not changes[key]['new_correct']
        guard_ledger.append({'id':key[0],'unit':key[1],'expected_P21_key':g['P21_key'],
            'saved_P21_accepted':changes[key]['old_accepted'],'original_review_record_unchanged':True})
    import sys
    sys.path.insert(0,str(ROOT))
    from stable_p21 import verify_lock
    lock=verify_lock()
    assert all(sha(ROOT/name)==h for name,h in protected.items())
    categories=dict(Counter(r['category'] for r in output))
    assert sorted(categories.values())==[1,4,7]
    sources=[old_path,best_path,edited_path,VOCAB,ROOT/'a23/model_p162.py',ROOT/'experiments/p162_id_selector/policy.py']
    summary={'kind':'EXISTING_RECORD_COUNTERREVIEW_NO_NEW_EXPERIMENT','targets':12,
        'target_linguistic_review':'All 12 contexts support the adjective reading over the selected noun/proper-name reading; assistant judgment only.',
        'categories':categories,'active_focus_roots':['yakın','radikal','sevgili'],
        'active_focus_records':4,'active_focus_documents':3,
        'P21_pure_adj_noun_targets':11,'P21_propn_target':1,
        'fallback_targets':7,'missing_micro_target_roots':['manyetik','mazbut'],
        'reference_suspects_in_evidence':[{'id':r['id'],'unit':r['unit']} for r in evidence if 'SUSPECT' in r['category']],
        'guards':{'count':59,'sha256':sha(PREVIOUS/'micro-regression-guards.json'),
                  'records_verified_against_saved_P21':59,'saved_P21_accepted':sum(r['saved_P21_accepted'] for r in guard_ledger),
                  'byte_unchanged':True,'new_runtime_regression_test_run':False},
        'protected_previous_review_sha256':protected,
        'sources_sha256':{str(p.relative_to(ROOT)):sha(p) for p in sources},
        'P21_locked_files_verified':len(lock['files_sha256']),
        'P165_output_hashes_verified':len(receipt['outputs_sha256']),
        'forward_passes':0,'training_steps':0,'labels_changed':False,'new_experiment':False,
        'search_scope':'Saved P165 DEV/CALIB outputs and existing review records; no TRAIN mining or sealed TEST.',
        'limits':['Assistant review, not independent human gold.',
                  'Same-document or same-sentence controls are not independent validation.',
                  'Case/position observations do not establish a causal capitalization bug.',
                  'Different affix chains are not strict same-chain counterpairs.',
                  'Fallback first-branch reason was not logged per target; scope flags and missing roots are verified.']}
    save('cases.json',output)
    save('active-focus.json',[r for r in output if r['category']=='ACTIVE_SAME_ROOT_CHAIN_ADJ_NOUN_ERROR'])
    save('counterevidence.json',evidence)
    save('guard-verification.json',guard_ledger)
    save('summary.json',summary)
    save('receipt.json',{'script_sha256':sha(Path(__file__)),
                       'outputs_sha256':{n:sha(HERE/n) for n in ['cases.json','active-focus.json','counterevidence.json','guard-verification.json','summary.json']}})
    print(json.dumps({'categories':categories,'guards':summary['guards'],'reference_suspects':len(summary['reference_suspects_in_evidence']),'P21_files':len(lock['files_sha256'])},ensure_ascii=False))


if __name__=='__main__':
    main()
