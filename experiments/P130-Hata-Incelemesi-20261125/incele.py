from pathlib import Path
import json, sqlite3, hashlib, math, collections, statistics
BASE=Path('V:/TurkTokenizer/Deneyler/P130-20261015')
OLD=BASE.parent/'P129-20260924'
SEEDS=[12911,12923,12937]
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
rows={r['id']:r for r in map(json.loads,(BASE/'data/eval.jsonl').read_text(encoding='utf8').splitlines())}
episodes={e['id']:e for e in read(OLD/'data/episodes.json')}
schema=read(BASE/'data/schema.json')['features']
runs={(a,s):{p['id']:p for p in read(BASE/f'results/eval-{a}-{s}.json')['predictions']} for a in ('plain','graph','scrambled') for s in SEEDS}
bad={p['id'] for (a,s),rr in runs.items() if a in ('plain','graph') for p in rr.values() if p['split']!='iid' and not p['correct']}
assert len(bad)==35
db=sqlite3.connect((OLD/'data/native-cache.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)
def normkey(k): return json.dumps(json.loads(k),ensure_ascii=False,separators=(',',':'))
def expected_key(root,role,owner):
    rp='VERB' if role=='predicate' else 'NOUN'
    events={'predicate':[['TAM_PAST','-'],['AGR_3_SING','-']],'subject':[],
            'owner':[['CASE_GEN','-']],'object':([['POSS_3_SING','-']] if owner else [])+[['CASE_ACC','-']]}[role]
    return json.dumps([root,rp,events,rp],ensure_ascii=False,separators=(',',':'))
def event_audit(e):
    a=json.loads(db.execute('SELECT payload FROM cache WHERE text=?',(e['text'],)).fetchone()[0])
    expected={'subject':e['word_identity'].index(e['subject']),'object':e['word_identity'].index(e['object']),
        'predicate':e['word_identity'].index(e['verb']),'possessor':e['word_identity'].index(e['owner']) if e['owner'] else None,
        'possessed':e['word_identity'].index(e['object']) if e['owner'] else None,'predicate_root':e['verb']}
    native=a['role_answer']
    role_match=all(native.get(k)==v for k,v in expected.items())
    edge=[]
    for d,h,r in [(expected['subject'],expected['predicate'],1),(expected['object'],expected['predicate'],2)]:
        edge.extend([[d,h,r],[h,d,r+3]])
    if e['owner']:
        d,h=expected['possessor'],expected['object'];edge.extend([[d,h,3],[h,d,6]])
    tokens=[]
    for i,t in enumerate(a['binding']['tokens']):
        role=next(k for k in ('subject','object','predicate') if expected[k]==i) if i!=expected['possessor'] else 'owner'
        root=e['verb'] if role=='predicate' else e[role]
        key=expected_key(root,role,e['owner'])
        cs=t['candidates']; found=[j for j,c in enumerate(cs) if normkey(c['key'])==key]
        weights=[math.exp(c['score']-max(x['score'] for x in cs)) for c in cs];weights=[w/sum(weights) for w in weights]
        rank=1+sum(c['score']>cs[found[0]]['score'] for c in cs) if found else None
        unk=[]
        for j,c in enumerate(cs):
            rt,rp,ev,fp=json.loads(c['key'])
            nn=['ROOTPOS:'+rp]+['MORPH:'+m for m,b in ev]+['FINALPOS:'+fp]
            if any(n not in schema for n in nn): unk.append({'candidate_index':j,'features':[n for n in nn if n not in schema],'weight':weights[j]})
        tokens.append(dict(index=i,raw=t['raw'],start=t['start'],end=t['end'],role=role,expected_key=key,
            present=bool(found),rank=rank,expected_weight=weights[found[0]] if found else 0,
            expected_has_unknown=any(j['candidate_index'] in found for j in unk),unknown_alternatives=unk,
            candidates=[dict(key=c['key'],score=c['score'],weight=w) for c,w in zip(cs,weights)]))
    return dict(text=e['text'],expected_roles=expected,native_roles=native,role_match=role_match,
        edges_match=sorted(edge)==sorted(a['edges']),expected_edges=edge,native_edges=a['edges'],status=a['status'],
        tokens=tokens,binding_candidate_source=a['binding']['candidate_source'])
report=[]
old_rows={r['id']:r for r in map(json.loads,(OLD/'data/eval.jsonl').read_text(encoding='utf8').splitlines())}
for ident in sorted(bad,key=lambda i:(i.split(':')[0],int(i.split(':')[1]),i.split(':')[2])):
    r=rows[ident]
    assert all(r[k]==old_rows[ident][k] for k in old_rows[ident])
    ep=episodes[ident.rsplit(':',1)[0]]
    question=r['prompt'].split('\nSoru: ')[1].split('\n')[0]
    target=[j for j,e in enumerate(ep['events']) if question.endswith(e['past']+'?')]
    assert len(target)==1
    ti=target[0];e=ep['events'][ti];answer=e[r['role']] or 'Belirtilmedi'
    assert answer==r['answer']==r['choices'][r['target']]
    ev=[event_audit(x) for x in ep['events']]
    all_edges=[]; keys=[];ss=[];ff=[];word_shift=0
    for aa in ev:
        all_edges.extend([[d+word_shift,h+word_shift,k] for d,h,k in aa['native_edges']])
        for t in aa['tokens']:
            keys.append([c['key'] for c in t['candidates']]);ss.append([c['score'] for c in t['candidates']])
            fs=[]
            for cc in t['candidates']:
                root,rp,events,fp=json.loads(cc['key'])
                fs.append([schema.get(n,0) for n in ['ROOTPOS:'+rp]+['MORPH:'+m for m,_ in events]+['FINALPOS:'+fp]])
            ff.append(fs)
        word_shift+=len(aa['tokens'])
    transfer=dict(p129_original_fields=True,edges=r['edges']==all_edges,candidate_keys=r['candidate_keys']==keys,
        candidate_scores=r['candidate_scores']==ss,candidate_features=r['candidate_features']==ff)
    assert all(transfer.values())
    outcomes={}
    for arm in ('plain','graph','scrambled'):
        outcomes[arm]=[dict(seed=s,prediction=r['choices'][runs[(arm,s)][ident]['prediction']],
            correct=runs[(arm,s)][ident]['correct'],top_probability=max(runs[(arm,s)][ident]['probabilities'])) for s in SEEDS]
    kind='sahiplik belirtilmemiş' if r['role']=='owner' and e['owner'] is None else 'açık sahiplik' if r['role']=='owner' else 'açık özne'
    report.append(dict(id=ident,context=ep['context'],question=question,choices=r['choices'],answer=answer,target_event=ti,
        category=kind,events=ev,transfer=transfer,outcomes=outcomes,structured_query_rule_correct=r['structured_query_rule_correct']))
db.close()
assert all(all(e['role_match'] and e['edges_match'] for e in x['events']) for x in report)


db=sqlite3.connect((OLD/'data/native-cache.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)
controls=[];used=set()
for rr in report:
    er=rows[rr['id']];ee=episodes[rr['id'].rsplit(':',1)[0]]['events'][rr['target_event']]
    pool=[]
    for ident,r in rows.items():
        if ident in bad or ident in used or r['split']!=er['split'] or r['role']!=er['role']:continue
        if not all(runs[(a,s)][ident]['correct'] for a in ('plain','graph') for s in SEEDS):continue
        ep=episodes[ident.rsplit(':',1)[0]]
        q=r['prompt'].split('\nSoru: ')[1].split('\n')[0]
        target=[j for j,e in enumerate(ep['events']) if q.endswith(e['past']+'?')]
        assert len(target)==1
        e=ep['events'][target[0]]
        if (e['owner'] is None)!=(ee['owner'] is None):continue
        priority=(e['object']!=ee['object'],e['verb']!=ee['verb'],hashlib.sha256(ident.encode()).hexdigest())
        pool.append((priority,ident,target[0],e))
    _,ident,ti,e=min(pool)
    used.add(ident);a=event_audit(e)
    controls.append(dict(id=ident,matched_error=rr['id'],context=episodes[ident.rsplit(':',1)[0]]['context'],
        question=rows[ident]['prompt'].split('\nSoru: ')[1].split('\n')[0],same_object=e['object']==ee['object'],
        target_event=ti,event=a,category=rr['category'],answer=rows[ident]['answer']))
db.close()

NOTES={"composition:75:subject":"Hedef cümlenin öznesi şair; yanlış cevap kadın, üçüncü cümlenin öznesi. Graph üç tohumda da son cümledeki kişiyi seçiyor; bütün hedef adayları ilk sırada. Soru ile doğru olayı eşleme öncelikli hipotez.","composition:78:owner":"Resmi öğretmen sildi cümlesinde sahip açıklanmıyor. İki model de üç tohumda ressam diyor; ressam başka cümlenin öznesi. Doğru yokluk bilgisini kullanma ve olaylar arası kişi aktarımı incelenmeli.","composition:79:owner":"Doktorun aldığı kalemin sahibi belirtilmiyor. Plain üçte üç doğru; graph iki tohumda diğer cümledeki tamlayan adamı seçiyor. Açık bir adaptör kaynaklı cevap gerilemesi; iç neden kayıttan ayrıştırılamıyor.","composition:83:owner":"Pencerenin sahibi ressam; işçi başka cümlede kitabı okuyan kişi. Plain iki, graph bir tohumda işçi diyor. Hedef aday/kenar doğru; olay eşleme hipotezi.","composition:128:owner":"Bardağın sahibi belirtilmiyor. Yanlış işçi cevabı başka cümlenin öznesinden geliyor. Graph bir ek doğru kararı bozuyor; hedef morfoloji ilk sırada.","composition:142:owner":"Mektubun sahibi belirtilmiyor; yanlış ressam cevabı önceki cümlenin öznesi. Hedef mektubu için ACC aday ağırlığı %0,195; POSS_3_SING baskın. Çatışma adayı var, fakat eşlenmiş doğru kontrolde de aynı zayıflık bulunuyor.","composition:172:owner":"Çantanın sahibi yazar; yanlış öğretmen cevabı üçüncü cümlenin tamlayanı. İki model de aynı tohumda yanılıyor. Hedef adaylar ilk sırada, sahiplik bağlantısı doğru.","composition:184:owner":"Yazının sahibi belirtilmiyor. Yanlış öğrenci cevabı dergiyi okuyan başka olayın öznesi. Graph değişiklik yaratmıyor; hedef analiz ve bağlantılar tutarlı.","composition:211:owner":"Dolabın sahibi belirtilmiyor; doktor başka cümlenin öznesi. İki model de üç tohumda doktor diyor. Dolabı ACC ağırlığı %2,933; bağlamdaki kitabı da ikinci sırada. Aynı tür zayıflık doğru kontrolde mevcut.","composition:274:owner":"Çantanın sahibi belirtilmiyor; doktor başka cümlenin öznesi. Graph bir tohumu düzeltip diğerini bozuyor. Hedef adayları ilk sırada. Başka cümlede Kadının kadın/kadı kök ayrımı var; iki adayın adaptör özellikleri aynı, kök kimliği bu kanala aktarılmıyor.","composition:331:owner":"Kalemin sahibi belirtilmiyor. Plain üçte üç doğru; graph tek tohumda başka cümlenin tamlayanı komşuyu seçiyor. Eksik sahipliğe kişi atama gerilemesi.","composition:363:owner":"Dolabın sahibi öğrenci; yanlış işçi cevabı üçüncü cümlenin öznesi. Graph tek hatayı düzeltiyor ve üçte üç doğruya ulaşıyor. Hedef aday ve bağlantılar zaten doğru.","composition:368:owner":"Dolabın sahibi belirtilmiyor; yanlış doktor cevabı başka cümlenin öznesi. Dolabı ACC ağırlığı %4,562; başka cümlede kitabı da ikinci sırada. İki model aynı tohumda yanılıyor; doğru kontrolde de benzer ağırlık var.","lexical:54:subject":"Romanı okuyan müdür cümlede açıkça yazılı. Plain üçte üç doğru; graph tek tohumda Belirtilmedi diyor. Hedef özne bağlantısı doğru; açık kanıtı kullanmama.","lexical:59:owner":"Kutunun sahibi belirtilmiyor. Plain üçte üç doğru; graph tek tohumda diğer cümlenin öznesi şoförü seçiyor. Hedef adaylar ilk sırada; yokluk/olay ayrımı sorunu.","lexical:85:owner":"Çizginin sahibi asker; GEN ve POSS+ACC adayları ile sahiplik kenarı doğru. Plain üçte üç doğru; graph tek tohumda Belirtilmedi diyor. Açık sahiplik kanıtını kullanmama.","lexical:110:subject":"Çizgiyi silen müdür açıkça yazılı. İki model farklı tohumlarda Belirtilmedi diyor; graph bir düzeltme ve bir bozulma yapıyor. Aday/kenar eksikliği yok.","lexical:125:owner":"Çizginin sahibi belirtilmiyor. İki model tek tohumda eylemi yapan asker kişisini sahip sayıyor. Aynı kişi diğer cümlede tamlayan; roller arası karıştırma hipotezi.","lexical:134:owner":"Romanın sahibi asker açıkça yazılı. Her iki model aynı iki tohumda Belirtilmedi diyor. Asker sonraki cümlede özne olarak da geçiyor; hedef bağlantısı ve adaylar doğru.","lexical:141:owner":"Romanın sahibi memur. Her iki model aynı tohumda Belirtilmedi diyor. Kişiler ikinci cümlede ters rollerde geçiyor; hedef sahibin morfoloji ve YÖNT kanıtı mevcut.","lexical:179:owner":"Şişenin sahibi memur. Plain bir, graph iki tohumda Belirtilmedi diyor. Memur ikinci cümlede özne; graph ek bir doğru kararı bozuyor, hedef sahiplik kenarı doğru.","lexical:180:owner":"Çizginin sahibi memur; her iki model üç tohumda Belirtilmedi diyor. Memur ikinci cümlede özne olarak geçiyor. Hedef GEN/POSS+ACC kanıtı yüksek ağırlıklı ve ilişki doğru; öncelikli kalıcı hata.","lexical:219:owner":"Romanın sahibi belirtilmiyor; yanlış asker cevabı hedef olayın öznesi. Romanı ACC ağırlığı %7,507; POSS_3_SING baskın. Graph bir düzeltme ve bir bozulma yapıyor. Doğru kontrolde ACC ağırlığı daha da düşük.","lexical:232:subject":"Kutuyu açan memur açıkça yazılı; başka cümlede memur tamlayan. Plain iki, graph bir tohumda Belirtilmedi diyor. Hedef özne kenarı ve adaylar doğru.","lexical:235:owner":"Kutunun sahibi memur; iki cümlede de memur tamlayan. Graph plain'in tek Belirtilmedi hatasını düzeltiyor. Hedef sahiplik bağlantısı değişmeden doğru.","lexical:252:subject":"Kutuyu açan memur; başka cümlede memur tamlayan. Graph plain'in tek Belirtilmedi hatasını düzeltiyor. Açık özne kanıtı mevcut.","lexical:255:owner":"Şişenin sahibi belirtilmiyor. İki model tek tohumda eylemi yapan askeri sahip olarak seçiyor. Hedef morfoloji ilk sırada; özne ile sahip rolünü ayırma sorunu.","lexical:289:owner":"Kutunun sahibi asker; asker sonraki cümlede özne. İki model aynı tohumda Belirtilmedi diyor. Doğru adaylar ilk sırada ve sahiplik kenarı doğru.","lexical:299:owner":"Romanın sahibi müdür açıkça yazılı. Plain üçte üç doğru; graph tek tohumda Belirtilmedi diyor. Hedef analiz/bağlantı doğru; adaptör gerilemesi.","lexical:329:subject":"Romanı okuyan müdür; müdür önceki cümlede tamlayan. Plain iki, graph bir tohumda Belirtilmedi diyor. Graph bir hatayı düzeltiyor; gerekli bağlantı zaten mevcut.","lexical:353:owner":"Romanın sahibi asker; kişiler ikinci cümlede ters rollerde. İki model aynı iki tohumda Belirtilmedi diyor. Hedef sahiplik kanıtı mevcut ve yüksek ağırlıklı.","lexical:370:owner":"Romanın sahibi asker; asker diğer cümlede de tamlayan. Graph plain'in iki Belirtilmedi hatasından birini düzeltiyor. Hedef aday/kenar sorunu bulunmadı.","lexical:396:subject":"Romanı okuyan müdür; müdür sonraki cümlede tamlayan. Graph plain'in tek Belirtilmedi hatasını düzeltiyor. Hedef özne bağlantısı doğru.","order:19:owner":"Kapının sahibi çocuk. Yüklem başta olan cümlede plain tek tohumda Belirtilmedi diyor; graph düzeltiyor. Gerekli morfoloji ve sahiplik kenarı mevcut.","order:319:owner":"Derginin sahibi öğrenci. Yüklem başta olan cümlede plain tek tohumda Belirtilmedi diyor; graph düzeltiyor. Aday eksikliği veya yanlış kenar yok."}

import html, sys
from html.parser import HTMLParser
OUT=BASE.parent/'P130-Hata-Incelemesi-20261125'
assert set(NOTES)=={r['id'] for r in report}
for r in report:
    r['review_note']=NOTES[r['id']]
    r['review_status']='AGENT_DRAFT_NOT_INDEPENDENT_HUMAN_GOLD'
    r['target_all_first']=all(t['rank']==1 for t in r['events'][r['target_event']]['tokens'])
    r['fixed_seeds']=[s for s in SEEDS if not runs[('plain',s)][r['id']]['correct'] and runs[('graph',s)][r['id']]['correct']]
    r['broken_seeds']=[s for s in SEEDS if runs[('plain',s)][r['id']]['correct'] and not runs[('graph',s)][r['id']]['correct']]
metrics=[]
for cat in ('sahiplik belirtilmemiş','açık sahiplik','açık özne'):
    rr=[r for r in report if r['category']==cat]
    metrics.append(dict(category=cat,questions=len(rr),plain_errors=sum(not p['correct'] for r in rr for p in r['outcomes']['plain']),
        graph_errors=sum(not p['correct'] for r in rr for p in r['outcomes']['graph'])))
counts=dict(questions=len(report),contexts=len(report),sentence_occurrences=sum(len(r['events']) for r in report),
    token_occurrences=sum(len(e['tokens']) for r in report for e in r['events']),
    missing_task_compatible_candidate=sum(not t['present'] for r in report for e in r['events'] for t in e['tokens']),
    incorrect_role_bundles=sum(not e['role_match'] for r in report for e in r['events']),
    incorrect_edge_bundles=sum(not e['edges_match'] for r in report for e in r['events']),
    target_expected_candidates_all_top=sum(r['target_all_first'] for r in report),
    target_expected_unknown_features=sum(t['expected_has_unknown'] for r in report for t in r['events'][r['target_event']]['tokens']),
    controls=len(controls),controls_with_nontop_target=sum(any(t['rank']!=1 for t in r['event']['tokens']) for r in controls),
    repaired_decisions=sum(len(r['fixed_seeds']) for r in report),broken_decisions=sum(len(r['broken_seeds']) for r in report))
assert counts['token_occurrences']==308 and counts['sentence_occurrences']==83
assert counts['missing_task_compatible_candidate']==counts['incorrect_role_bundles']==counts['incorrect_edge_bundles']==0
assert counts['repaired_decisions']==counts['broken_decisions']==13
assert [x['questions'] for x in metrics]==[13,15,7]
# Hash only consumed sources, against their existing sealed receipts where covered.
sources=[BASE/'release-receipt.json',BASE/'data/eval.jsonl',BASE/'data/schema.json',
    BASE/'scripts/adapter.py',BASE/'scripts/model.py',BASE/'scripts/prepare.py',
    OLD/'release-receipt.json',OLD/'data/episodes.json',OLD/'data/eval.jsonl',
    OLD/'data/native-cache.sqlite',OLD/'scripts/dataset.py']
sources += [BASE/f'results/eval-{a}-{s}.json' for a in ('plain','graph','scrambled') for s in SEEDS]
hashes={}
for p in sources:
    with p.open('rb') as f: hashes[str(p)]=hashlib.file_digest(f,'sha256').hexdigest()
for root in (BASE,OLD):
    receipt=read(root/'release-receipt.json')['files_sha256']
    for p in sources:
        if p.is_relative_to(root):
            rel=p.relative_to(root).as_posix()
            if rel in receipt: assert hashes[str(p)]==receipt[rel],str(p)
scope=[
'35 sorunun tüm bağlam, soru ve seçenekleri ajan tarafından okundu; görevle uyumlu referans analizler kayıtlı üretici etiketleriyle karşılaştırıldı. Bu insan gold veya bağımsız doğrulama değildir.',
'Seçim: IID dışındaki sorularda, üç tohumdan herhangi birinde plain veya graph yanlışsa dahil edildi. Aynı sorunun tohum tekrarları ayrı soru sayılmadı. Başarı oranı tahmini için seçilmiş bir örneklem değildir.',
'83 cümle ve 308 sözcük görünümünde göreve uygun yalın NOUN/VERB aday yolu arandı; alternatif geçerli analizlerin bütünü için tek doğru gold iddiası yoktur. Native kaynak P129 önbelleğindeki P119 adayları ve P128 koşullu G0 bağlantılarıdır; P21 yeniden çalıştırılmadı.',
'P130 aday anahtarı/skoru/özellikleri ve kenarları önbellekle; bütün özgün alanlar (BPE ID, word_ids, hedef ve prompt dahil) P129 verisiyle eşleştirildi. Ham metin-BPE hizalaması yeni tokenizer çalıştırılarak yeniden üretilmedi.',
'Kontroller plain ve graph üç tohumda da doğru olan, aynı split/rol/açık sahiplik durumu ve aynı hedef nesneyi taşıyan 35 ayrı sorudur. Eşleme nesne, fiil ve SHA-256(ID) sırasıyla deterministiktir. Bunlar betimsel pozitif kontrollerdir; nedensel deney değildir.',
'Native cache salt okunur/immutable açıldı. Eğitim, model çıkarımı, yeni native analiz, ağ erişimi ve kapalı TEST erişimi yapılmadı. Eski deney dosyaları değiştirilmedi.'
]
findings=[
'13 soruda sahip açıklanmıyor: plain 16, graph 21 kez kişi adı uyduruyor. 15 açık sahiplik sorusunda plain 19, graph 16 hata yapıyor. 7 açık özne sorusunda hata sayıları 9 ve 7.',
'308 sözcük görünümünde görevle uyumlu aday mevcut. 83 cümlenin özne/nesne/sahip bağlantıları ajan taslağıyla uyuşuyor. Bu 35 soruda eksik aday veya yanlış YÖNT kenarı gözlenmedi.',
'Hedef cümledeki bütün uygun adaylar 31/35 soruda ham skorda ilk sırada. Dört soruda mektubu/dolabı/romanı için CASE_ACC adayı POSS_3_SING adayının gerisinde: ağırlıklar %0,195, %2,933, %4,562 ve %7,507. Aynı dört zayıflık doğru kontrollerde de var; tek başına hata açıklaması değil.',
'13 structured_query_rule_correct=null kaydı, hedef cümlede açık sahip bulunmadığında referans betiğinin cevap üretmemesinden kaynaklanıyor. Bunları yanlış öğretmen cevabı diye saymak hatalı olur. Kalan 22 kayıt True. Hedef cümle üreticiden verilirse mevcut bağlantılar ve açık-sahip-yok durumu 35 referans cevapla uyumlu; bu doğal dil sorusunu çözen bir QA başarısı değildir.',
'P130 morfoloji kanalı aday özelliklerini ham skor softmaxıyla karıştırıyor; bu olasılıklar kalibre güven değil. İlişki kanalı yalnız sözcük uçları ve ilişki türünü alıyor. G0 aday bağlama anahtarı, açık yokluk durumu ve sorgu-olay eşlemesi ayrı alanlar olarak taşınmıyor. Bunun hataların nedeni olduğu henüz sınanmadı.',
'composition:274 bağlamındaki Kadının için kadın/kadı ayrımı hedef sorunun dışında. Her iki adayın ROOTPOS/MORPH/FINALPOS özellikleri aynı; kök kimliği adaptör özelliklerine girmediğinden bu ayrım tek başına morfoloji katkısını değiştirmez.',
'En güçlü yerelleştirme: gerekli yerel dilbilgisel kanıt mevcutken son cevap yanlış olabiliyor. Soru-olay eşleme, yokluk bilgisini kullanma, bilginin sunuluşu ve öğrenilmiş cevap davranışı aday açıklamalardır; kayıtlar iç nedensel mekanizmayı tek başına ayırmaz.'
]
roadmap=[
'Öncelik 1 — Geliştirme teşhisinde açık sahiplik, sahip belirtilmemesi ve açık özneyi ayrı tut. Her olayın tamlayan/özne rollerini başka cümlede değiştiren karşıt örnekler ve sıra değiştiren eşdeğer örnekler hazırla. Bunlar geliştirme örneği olarak kalsın; modelin yanlışlarına göre seçilmiş mevcut 35 soru bağımsız başarı testi olmasın.',
'Öncelik 2 — Sonraki kullanıcı yetkili pilotta doğru bağlantının kullanılışını sınayan tek değişiklik seç. En doğrudan aday, kaynak cümle/aralıklarına bağlı olay bazlı kanıt ve açık sahip belirtilmemiş durumudur. Bütün görünür bağlam aynı biçimde işlenmeli; üreticinin hedef cümlesi, soru rolü veya cevap seçeneği modele verilmemeli. Mevcut sunum ile yeni sunumu eşit bütçe ve bozulmuş bilgi kontrolüyle karşılaştır.',
'Öncelik 3 — Bu 35 soruda native ilişkiler zaten referansla uyumlu olduğundan native/gold ilişkileri aynı içeriği verir. Gold kolunu yalnız bu kümede tekrar etmek ayırt edici olmaz. Yeni teşhis verisinde gerçek analiz hataları bulunursa native/gold ayrımını yeniden öne al.',
'Öncelik 4 — Düşük ağırlıklı dört CASE_ACC örneğini ayrıca izle; A3 müdahalesini bu gözlemle tek başına gerekçelendirme. Gerekirse mevcut adaylarla sınırlı bağlamsal puanlama hipotezini ayrı deneyle sınayıp modele özgü A2 kalibrasyonu yap. P21 kilidi/ID/adayları sabit kalmalı.',
'Öncelik 5 — Bir pilot umut verirse göreve eşit hazırlanmış başlangıçlarla az-veri öğrenme eğrisi ve tasarımda kullanılmamış ayrı doğrulama yap. Yokluk sorularında gerileme, toplam doğruluk, ek token ve uçtan uca gecikme birlikte raporlansın. Bu rapor yeni eğitim veya pilot başlatmaz.'
]
artifact=dict(date='2026-11-25',status='COMPLETED_RECORD_AUDIT_AGENT_DRAFT',scope=scope,counts=counts,categories=metrics,
    findings=findings,roadmap=roadmap,seeds=SEEDS,source_sha256=hashes,cases=report,matched_correct_controls=controls)
def esc(x): return html.escape(str(x),quote=True)
def ul(xs): return '<ul>'+''.join('<li>'+esc(x)+'</li>' for x in xs)+'</ul>'
def outcell(r,arm):
    return '<br>'.join('<span class="'+('ok' if o['correct'] else 'bad')+'">'+str(o['seed'])+': '+esc(o['prediction'])+(' ✓' if o['correct'] else ' ✗')+'</span>' for o in r['outcomes'][arm])
def evidence(r):
    chunks=['<p><b>Ajan inceleme notu:</b> '+esc(r['review_note'])+'</p>']
    for j,e in enumerate(r['events']):
        chunks.append('<h4>'+('Hedef cümle' if j==r['target_event'] else 'Diğer cümle')+': '+esc(e['text'])+'</h4>')
        idx=e['expected_roles']
        txt=lambda k:'yok' if idx[k] is None else e['tokens'][idx[k]]['raw']
        chunks.append('<p>Özne: '+esc(txt('subject'))+' · Nesne: '+esc(txt('object'))+' · Yüklem: '+esc(txt('predicate'))+' · Açık sahip: '+esc(txt('possessor'))+'. Native bağlantılar ve aktarım: uyumlu.</p>')
        chunks.append('<table class="inner"><tr><th>Sözcük</th><th>Görevle uyumlu aday</th><th>Sıra / ağırlık</th><th>Tüm adaylar: ham skor ve ağırlık</th></tr>')
        for t in e['tokens']:
            cand='<br>'.join(esc(c['key'])+f" · {c['score']:.5f} · %{c['weight']*100:.4f}" for c in t['candidates'])
            chunks.append('<tr><td>'+esc(t['raw'])+'</td><td>'+esc(t['expected_key'])+'</td><td>'+str(t['rank'])+f" / %{t['expected_weight']*100:.4f}"+'</td><td>'+cand+'</td></tr>')
        chunks.append('</table>')
    chunks.append('<p>Scrambled kontrol tahminleri:</p>'+outcell(r,'scrambled'))
    return ''.join(chunks)
summary_table='<table><tr><th>Hata ailesi</th><th>Farklı soru</th><th>Plain yanlış karar</th><th>Graph yanlış karar</th></tr>'+''.join('<tr><td>'+esc(x['category'])+'</td><td>'+str(x['questions'])+'</td><td>'+str(x['plain_errors'])+'</td><td>'+str(x['graph_errors'])+'</td></tr>' for x in metrics)+'</table>'
table=[]
for i,r in enumerate(report,1):
    weak='Hedefte düşük ağırlık' if not r['target_all_first'] else 'Hedef adaylar ilk sırada'
    table.append('<tr data-case="'+esc(r['id'])+'" data-category="'+esc(r['category'])+'"><td>'+str(i)+'<br><code>'+esc(r['id'])+'</code></td><td><b>'+esc(r['question'])+'</b><p>'+esc(r['context'])+'</p><b>Referans: '+esc(r['answer'])+'</b></td><td>'+outcell(r,'plain')+'</td><td>'+outcell(r,'graph')+'</td><td><b>'+esc(r['category'])+'</b><p>'+esc(weak)+'</p><p>'+esc(r['review_note'])+'</p><details><summary>Adaylar ve bağlantı kanıtları</summary>'+evidence(r)+'</details></td></tr>')
controls_html=[]
for r in controls:
    weak=[t['raw']+f" %{100*t['expected_weight']:.3f}" for t in r['event']['tokens'] if t['rank']!=1]
    controls_html.append('<tr><td>'+esc(r['matched_error'])+'</td><td>'+esc(r['id'])+'</td><td>'+esc(r['context'])+'<br><b>'+esc(r['question'])+'</b><br>'+esc(r['answer'])+'</td><td>'+esc(', '.join(weak) if weak else 'Uygun adaylar ilk sırada')+'</td></tr>')
page='''<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>P130 | 35 sorunun hata incelemesi</title><style>
*{box-sizing:border-box}body{font:15px/1.55 system-ui,sans-serif;color:#182b3a;background:#f4f6f8;margin:0}main{max-width:1600px;margin:auto;padding:32px}h1{font-size:30px;line-height:1.2}h2{margin-top:36px}p{max-width:1150px}.lead{font-size:19px}.banner{padding:16px 20px;background:#e2eef4;border-left:4px solid #286583;border-radius:8px}.stats{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0}.stats div{background:white;border:1px solid #d2dce3;border-radius:8px;padding:14px 20px}.stats b{display:block;font-size:24px}table{width:100%;border-collapse:collapse;background:white;margin:16px 0}th,td{padding:11px;border:1px solid #d3dce4;text-align:left;vertical-align:top}th{background:#e5edf2}td p{margin:8px 0}code{font-size:12px;overflow-wrap:anywhere}.ok{color:#175b48}.bad{color:#a02536;font-weight:600}.scroll{overflow:auto}#cases{min-width:1100px}#cases td:nth-child(2){width:27%}#cases td:nth-child(5){width:36%}.inner{font-size:12px;min-width:650px;overflow-wrap:anywhere}details{margin-top:12px}summary{color:#165c80;cursor:pointer;font-weight:650}.filters{display:flex;gap:12px;flex-wrap:wrap;align-items:center}input,select{font:inherit;padding:10px;border:1px solid #a8bac8;border-radius:6px}input{min-width:280px}.muted{color:#506273}li{margin:8px 0}.small{font-size:13px}.inner td{max-width:400px}a{color:#165c80}@media print{main{padding:0}.filters{display:none}body{background:white}details{display:block}table{font-size:10px}tr{break-inside:avoid}}
</style><main>
<h1>P130 — 35 sorunun hata incelemesi</h1><p class="muted">25 Kasım 2026 · Mevcut kayıtlar · Ajan taslağı · Yeni eğitim yok</p>
<p class="lead">Gerekli adaylar ve yerel ilişkiler mevcut. Öncelik, soru ile olayı eşleme ve açık / belirtilmemiş sahiplik bilgisini cevapta kullanma.</p>
<div class="banner">Bu çalışma hata seçilmiş geliştirme kayıtlarını inceler. Bulgular gözlenen davranışı yerelleştirir; modelin iç nedenini veya genel Türkçe başarısını kanıtlamaz.</div>
<div class="stats"><div><b>35</b>Farklı hatalı soru</div><div><b>83</b>Cümle görünümü</div><div><b>308</b>Sözcük görünümü</div><div><b>35</b>Eşlenmiş doğru kontrol</div></div>
<h2>Hata dağılımı</h2>'''+summary_table+'''<p class="small">Yanlış kararlar üç tohumun toplamıdır. Plain 44 / graph 44; graph 13 düzeltme ve 13 bozulma yapmıştır. Tohum sırası: 12911, 12923, 12937.</p>
<h2>Kanıt ve sınırlar</h2>'''+ul(findings)+'''<h2>35 sorunun tek tek incelemesi</h2>
<div class="filters"><input id="q" aria-label="Tabloda ara" placeholder="Soru, sözcük veya ID ara"><select id="category" aria-label="Hata ailesi"><option value="">Bütün hata aileleri</option>sahiplik belirtilmemiş</option><option>açık sahiplik</option><option>açık özne</option></select><span id="n">35 / 35 soru</span></div>
<div class="scroll"><table id="cases"><thead><tr><th>No / ID</th><th>Bağlam, soru, referans</th><th>Plain</th><th>Graph</th><th>İnceleme ve kanıt</th></tr></thead><tbody>'''+''.join(table)+'''</tbody></table></div>
<h2>Yol haritası</h2>'''+ul(roadmap)+'''<h2>Eşlenmiş doğru kontroller</h2><p>Hepsi plain ve graph ile üç tohumda doğru. Hedef nesne, bölüm, soru rolü ve açık sahiplik durumu eşleşiyor. Dört düşük ağırlıklı aday örneği burada da bulunuyor.</p>
<details><summary>35 doğru kontrolü göster</summary><div class="scroll"><table><tr><th>Hatalı soru</th><th>Doğru kontrol</th><th>Bağlam ve soru</th><th>Hedef aday uyarısı</th></tr>'''+''.join(controls_html)+'''</table></div></details>
<h2>Yöntem ve tekrar üretim</h2>'''+ul(scope)+'''<p>Kaynak özetleri, ham adaylar, tohum tahminleri ve kontrol eşlemeleri <a href="hata-tablosu.json">hata-tablosu.json</a> dosyasında. Hesaplama betiği: <a href="incele.py">incele.py</a>. Kısa metin: <a href="inceleme-ozeti.txt">inceleme-ozeti.txt</a>. Kaynak kayıtları makbuzlarıyla eşleştirilmiştir.</p></main>
<script>
function apply(){const q=document.getElementById('q').value.toLocaleLowerCase('tr'),cat=document.getElementById('category').value;let n=0;document.querySelectorAll('#cases tbody tr[data-case]').forEach(r=>{const show=(!cat||r.dataset.category===cat)&&(!q||r.textContent.toLocaleLowerCase('tr').includes(q));r.hidden=!show;if(show)n++});document.getElementById('n').textContent=n+' / 35 soru'}
document.getElementById('q').addEventListener('input',apply);document.getElementById('category').addEventListener('change',apply);
</script></html>'''
class Checker(HTMLParser):
    def __init__(self):super().__init__();self.ids=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'data-case' in d:self.ids.append(d['data-case'])
check=Checker();check.feed(page)
assert len(check.ids)==35 and set(check.ids)==bad
text_report='P130 — 35 SORUNUN HATA İNCELEMESİ\n25 Kasım 2026 | Ajan taslağı | Mevcut kayıtlar\n\n'
text_report+='\n'.join(scope)+'\n\nBULGULAR\n'+'\n\n'.join(findings)+'\n\nYOL HARİTASI\n'+'\n\n'.join(roadmap)+'\n\nTEK TEK İNCELEME\n'
for i,r in enumerate(report,1):
    text_report+=f"\n{i:02}. {r['id']}\n{r['context']}\nSoru: {r['question']}\nReferans: {r['answer']}\n"
    for arm in ('plain','graph'):
        text_report+=arm+': '+' / '.join(str(x['seed'])+'='+x['prediction']+(' [doğru]' if x['correct'] else ' [yanlış]') for x in r['outcomes'][arm])+'\n'
    text_report+=r['review_note']+'\n'
if '--write' in sys.argv:
    OUT.mkdir(exist_ok=True)
    files={'hata-tablosu.html':page,'hata-tablosu.json':json.dumps(artifact,ensure_ascii=False,indent=2)+'\n','inceleme-ozeti.txt':text_report}
    for name,content in files.items():
        target=OUT/name
        with target.open('x',encoding='utf8') as f:f.write(content)
    outputs={}
    for p in [OUT/n for n in files]+[OUT/'incele.py']:
        with p.open('rb') as f:outputs[p.name]=hashlib.file_digest(f,'sha256').hexdigest()
    with (OUT/'inceleme-makbuzu.json').open('x',encoding='utf8') as f:
        json.dump(dict(date='2026-11-25',counts=counts,source_sha256=hashes,output_sha256=outputs),f,ensure_ascii=False,indent=2)
print(json.dumps(dict(status='PASS',mode='written' if '--write' in sys.argv else 'dry-run',
    output=str(OUT),counts=counts,source_files_verified=len(hashes),html_case_rows=len(check.ids),html_bytes=len(page.encode('utf8'))),ensure_ascii=False,indent=2))
