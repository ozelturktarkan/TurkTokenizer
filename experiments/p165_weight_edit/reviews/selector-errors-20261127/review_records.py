"""Review saved P165 records only. No model imports, inference or label mutation."""
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RUN = ROOT/'experiments/p165_weight_edit/runs/20261127T183205843593Z'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def records(path):
    with gzip.open(path,'rt',encoding='utf8') as stream:
        for line in stream:
            yield json.loads(line)


def save(name,data):
    (HERE/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def signature(row):
    a,b = json.loads(row['gold_key']),json.loads(row['decision']['path']['key'])
    return ('SAME_ROOT' if a[0]==b[0] else 'DIFFERENT_ROOT',
            json.dumps(a[1:],ensure_ascii=False,separators=(',',':')),
            json.dumps(b[1:],ensure_ascii=False,separators=(',',':')))


# Manual assistant review of the displayed contexts. All indices are bound to
# the verified source file and the asserted group sizes below. Uncertain cases
# remain outside the clear set. These judgments never become training labels.
JUDGMENTS = {
 'bare_adj_to_noun': {
  'clear':[2,3,4,5,9,10,11,15,16,17,19,20,22,23,25,32,33,34,35,36,37,38,39,40,42,43,44,47,50,52,54,56,58,59,60,62,64,65,66,68,69,71,72,73,75,78,80,86,87,88,89,90,91,94,97,101,102,103,105,106,111,113,116,117,119,129,130,131,132,142,144],
  'suspect':[31,49,53,63,70,76,77,83],
  'reason_clear':'Bağlam bir niteliği ifade ediyor; aynı kökün eksiz ADJ adayı mevcutken NOUN seçilmiş. Bu, bu okuma altında seçici hatasıdır.',
  'reason_uncertain':'Kalıplaşmış/adverbial kullanım, ad tamlaması, özel ad parçası, malzeme adı, adlaşma veya kök türü ile sözdizimsel görev ayrımı kesinleştirilmedi. Gerçek hata toplamına katılmadı.',
 },
 'acc_to_poss3': {
  'clear':[6,17,18,24,25,28,30,33,35,37,41,47,48,49,51,52,53,54,55,62,65,68,69,72,73,76,77,78,79,82,88,92,94,99,100,102,105,117,122,123,125,135,137,138],
  'uncertain':[26,61,89,91,115],
  'reason_clear':'Belirli nesne okumasında CASE_ACC destekleniyor; seçilen yalnız POSS_3_SING yolu bu nesne işaretlemesini karşılamıyor. Başka bağlamlarda geçişli fiil tek başına ACC gerektirmez.',
  'reason_suspect':'Tamlayan/tamlama veya sahiplik bağlamı POSS_3_SING okumasını destekliyor; kaynak CASE_ACC etiketi şüpheli. Bu kayıt doğrudan seçici hatası veya insan onaylı kazanım sayılmadı.',
  'reason_uncertain':'Kalıplaşma, alıntı metindeki eksilti veya ayrı yazılmış ek/parça nedeniyle tam çözümleme bu kayıtla kesinleştirilmedi.',
 },
 'bare_noun_to_adj': {
  'clear':[4,6,7,9,11,15,16,17,18,19,20,21,24,25,27,28,29,30,31,32,33,34,35,39,40,47,48,50,51,52,53,54,59,61,62,63,67,68,69,70,72,73,75,77,79,80],
  'suspect':[0,1,5,12,13,23,36,37,38,41,42,44,45,46,65,66,71,74],
  'reason_clear':'Bağlamdaki nesne, kişi, madde veya ad tamlamasının ad öğesi NOUN okumasını destekliyor; ADJ seçimi bu okumayı karşılamıyor.',
  'reason_suspect':'Bağlam sıfat okumasını destekliyor veya kaynak başka bir kök/işlevi karıştırıyor. Kaynak NOUN etiketi bağımsız doğru kabul edilmedi.',
  'reason_uncertain':'Adlaşma, isimden niteleme, kalıp ifade veya etiketleme geleneği ayrımı çözülmedi; kesin hata sayılmadı.',
 },
}

SPECIFIC_REASONS = {
 ('bare_adj_to_noun',31):'5–9 yaş arası: yaş burada ömür/yaş miktarı adı; ıslak anlamındaki ADJ okuması değil.',
 ('bare_adj_to_noun',49):'İkinci sevgili, Süleyman Bey: sevgili kişi adı olarak kullanılıyor. NOUN seçimini açık hata saymak doğru değil.',
 ('bare_adj_to_noun',53):'Bir güzel gördüm: kişi bildiren adlaşmış kullanım. Eksiz ADJ referansı şüpheli; nominalleştirme geleneği ayrıca incelenebilir.',
 ('bare_adj_to_noun',63):'Yok yapıyorum aslında: söylem yanıtı/eksilti; kaynak ADJ de seçilen NOUN da temiz referans kabul edilmedi.',
 ('bare_adj_to_noun',70):'Benden iki yaş büyük: yaş ölçü adı; NOUN okuması destekleniyor.',
 ('bare_adj_to_noun',76):'ODTÜ Elektronik Bölümü: bilim/öğrenim alanı adı. Sıfat etiketi şüpheli; kurum adının özel ad sınırı ayrıca değerlendirilmedi.',
 ('bare_adj_to_noun',77):'Elektrik–Elektronik Mühendisliği: alan adı olarak kullanılan elektronik; kaynak ADJ güvenilir altın etiket sayılmadı.',
 ('bare_adj_to_noun',83):'Yaş 35 olayı: yaş/ömür kavramı; ıslak anlamındaki sıfat değil.',
 ('acc_to_poss3',15):'Bir değerler sistemi oluşturmuş: nesne olmasına rağmen tamlama başındaki -i iyelik işlevinde. Geçişli fiil var diye otomatik ACC seçilmez.',
 ('acc_to_poss3',108):'Polis kaskı giydi: belirtisiz nesne olan tamlamada kaskı iyelikli tamlama başıdır; nesne görevi tek başına CASE_ACC kanıtı değildir.',
 ('acc_to_poss3',113):'Göz alıcı: kaynak alıç ağacı kökünü seçiyor. Hem alıç+ACC hem alıç+POSS bu bağlam için şüpheli; doğru alternatifin kapsamı burada ölçülmedi.',
 ('acc_to_poss3',116):'Dini tören: kaynak din+ACC ile modelin din+POSS yolları sıfat/nispet okumasını karşılamıyor. Model kazancı sayılmadı; doğru aday kapsamı ayrıca doğrulanmadı.',
 ('bare_noun_to_adj',12):'Noumanın kalıp oynaması: kalmak fiilinin zarf-fiili bekleniyor; kalıp isim/sıfat ayrımını gerçek hedef gibi eğitmek yanlış olur. Doğru aday kapsamı incelenmedi.',
}


def main():
    receipt = read(RUN/'receipt.json')
    for name,expected in receipt['outputs_sha256'].items():
        assert digest(RUN/name)==expected, name
    import sys
    sys.path.insert(0,str(ROOT))
    from stable_p21 import verify_lock
    lock = verify_lock()
    rows = list(records(RUN/'best_epoch4/dev-proposals.jsonl.gz'))
    old = {(r['id'],r['unit']):r for r in records(ROOT/'results_architecture_p21/dev-aligned-units.jsonl.gz')}
    edited = {(r['id'],r['unit']):r for r in records(RUN/'edited_epoch4/dev-proposals.jsonl.gz')}
    errors = [r for r in rows if r['source_label_resolved'] and r['reachable'] and not r['correct']]
    groups = defaultdict(list)
    for r in errors:
        groups[signature(r)].append(r)
    ranking = sorted(groups,key=lambda s:-len(groups[s]))
    assert [len(groups[s]) for s in ranking[:3]] == [145,139,81]
    names = ['bare_adj_to_noun','acc_to_poss3','bare_noun_to_adj']
    reviewed,summary = [],{}
    for name,sig in zip(names,ranking[:3],strict=True):
        group = groups[sig]; rules=JUDGMENTS[name]
        clear=set(rules['clear']); suspect=set(rules.get('suspect',[]))
        if name=='acc_to_poss3':
            suspect=set(range(len(group)))-clear-set(rules['uncertain'])
        assert not clear&suspect
        assert clear|suspect <= set(range(len(group)))
        selected=[]
        for i,r in enumerate(group):
            status='CLEAR_SELECTOR_ERROR_AGENT' if i in clear else 'SUSPECT_REFERENCE_AGENT' if i in suspect else 'AMBIGUOUS_OR_CONVENTION'
            reason=rules['reason_clear'] if i in clear else rules.get('reason_suspect','Kaynak etiketi bu bağlamdaki anlamla uyuşmayabilir; doğrudan seçici hatası sayılmadı.') if i in suspect else rules['reason_uncertain']
            uid=(r['id'],r['unit']); p21=old[uid]; patched=edited[uid]
            assert p21['gold_key']==r['gold_key']==patched['gold_key']
            row={'group':name,'review_index':i,'id':r['id'],'unit':r['unit'],
                 'document':r['document'],'raw':r['raw'],'text':r['text'],
                 'source_key_unchanged':r['gold_key'],'epoch4_key':r['decision']['path']['key'],
                 'P21_key':p21['decision']['path']['key'],'P21_matches_source':p21['correct'],
                 'edited_key':patched['decision']['path']['key'],'edited_matches_source':patched['correct'],
                 'reference_candidate_reachable_in_saved_record':r['reachable'],
                 'in_micro_scope':r['p162_in_scope'],'review_status':status,
                 'reason':SPECIFIC_REASONS.get((name,i),reason),
                 'review_authority':'ASSISTANT_CONTEXT_REVIEW_NOT_INDEPENDENT_HUMAN_GOLD',
                 'eligible_for_training':False,'label_mutated':False}
            reviewed.append(row); selected.append(row)
        clean=[r for r in selected if r['review_status']=='CLEAR_SELECTOR_ERROR_AGENT']
        summary[name]={'raw_count':len(group),'counts':dict(Counter(r['review_status'] for r in selected)),
            'clear_documents':len({r['document'] for r in clean}),
            'clear_sentences':len({r['id'] for r in clean}),
            'clear_unique_texts':len({r['text'] for r in clean}),
            'clear_roots':len({json.loads(r['source_key_unchanged'])[0] for r in clean}),
            'clear_already_correct_in_P21':sum(r['P21_matches_source'] for r in clean),
            'clear_fixed_by_24_weight_edit':sum(r['edited_matches_source'] for r in clean)}
    assert len(rows)==23119 and len(errors)==2153 and len(reviewed)==365
    source_files=[RUN/'receipt.json',RUN/'best_epoch4/dev-proposals.jsonl.gz',
                  RUN/'edited_epoch4/dev-proposals.jsonl.gz',ROOT/'results_architecture_p21/dev-aligned-units.jsonl.gz']
    report={'kind':'EXISTING_RECORD_REVIEW_NO_NEW_EXPERIMENT','scope':'REUSED_DEV_SOURCE_REFERENCE_AGREEMENT',
        'run':str(RUN),'base_arm':'UNEDITED_EPOCH4','runtime_units':len(rows),
        'reachable_reference_mismatches':len(errors),
        'unknown_reference_excluded':sum(not r['source_label_resolved'] for r in rows),
        'unreachable_reference_excluded':sum(r['source_label_resolved'] and not r['reachable'] for r in rows),
        'ranking_definition':'Exact pair of root POS, full ordered affix chain and final POS, plus same/different-root flag; root text is pooled across occurrences.',
        'top_groups':[{'signature':list(s),'count':len(groups[s]),'documents':len({r['document'] for r in groups[s]})} for s in ranking[:20]],
        'reviewed_groups':summary,'reviewed_records':len(reviewed),
        'focus':'Same root, empty affix chain: contextual adjective reading replaced by noun reading',
        'ranking_limit':'Largest clear set in the three reviewed leading exact confusion groups. No claim that every remaining error or linguistic grouping has been adjudicated.',
        'human_gold':False,'source_labels_changed':False,'forward_passes':0,'training_steps':0,
        'new_BASLAT_created':False,'P21_locked_files_verified':len(lock['files_sha256']),
        'P165_output_hashes_verified':len(receipt['outputs_sha256']),
        'sources_sha256':{p.relative_to(ROOT).as_posix():digest(p) for p in source_files},
        'review_script_sha256':digest(Path(__file__))}
    save('cases.json',reviewed)
    save('summary.json',report)
    focus=[r for r in reviewed if r['group']=='bare_adj_to_noun' and r['review_status']=='CLEAR_SELECTOR_ERROR_AGENT']
    save('focus-cases.json',focus)
    # These are diagnostic queues only, not relabelled or trainable data.
    save('baseline-error-candidates.json',[r for r in focus if not r['P21_matches_source']])
    save('micro-regression-guards.json',[r for r in focus if r['P21_matches_source']])
    pairs=[]
    for root,first,second in [('güzel',15,53),('sevgili',132,49)]:
        a=next(r for r in reviewed if r['group']=='bare_adj_to_noun' and r['review_index']==first)
        b=next(r for r in reviewed if r['group']=='bare_adj_to_noun' and r['review_index']==second)
        assert json.loads(a['source_key_unchanged'])[0]==json.loads(b['source_key_unchanged'])[0]==root
        pairs.append({'root':root,'adjective_context':a,'noun_counterexample':b,
                      'purpose':'Review guard: do not always choose ADJ for this root; not training gold.'})
    save('counterexamples.json',pairs)
    print(json.dumps({'groups':summary,'reviewed':len(reviewed),'P21_verified':len(lock['files_sha256'])},ensure_ascii=False))


if __name__=='__main__':
    main()
