"""Nine-case review and suffix-null audit. Cached data and pure CPU only."""
import os,sys,json,re,hashlib,collections,itertools,html,importlib.util
from pathlib import Path
B=Path(__file__).resolve().parent;EXP=B.parent;RUN=EXP/'P134-20261125';PREV=EXP/'P134-KONTROL-20261125'
ROOT=Path(r'C:/TurkTokenizer')
sys.path.insert(0,str(RUN/'scripts'))
from common import read,rows,sha,digest,verify_external,verify_ready,now
from matcher import context_view,parse_question,route
from role_views import render_role_views
for k in ('TEMP','TMP','TMPDIR'):os.environ[k]=str(B/'tmp')
def save(name,v):(B/name).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def nulls(obj,path='$',counts=None):
 if counts is None:counts=collections.Counter()
 if obj is None:counts[path]+=1
 elif isinstance(obj,dict):
  for k,v in obj.items():nulls(v,path+'.'+k,counts)
 elif isinstance(obj,list):
  for v in obj:nulls(v,path+'[]',counts)
 return counts
verify_ready();external=verify_external();pins=read(PREV/'kaynak-makbuzu.json')['files_sha256'].copy()
for p,h in pins.items():assert sha(Path(p))==h,p
sourcepaths=[ROOT/'registry/s05-v0.3.1.json',ROOT/'upstream/base/registry/v0.3.0.json',ROOT/'upstream/base/src/r5/engine.py',ROOT/'upstream/base/src/r5/conditions.py',ROOT/'DEVAM-NOKTASI-P134-SONUC.md',EXP/'P81-20260916/src/rule_data.rs',EXP/'P81-20260916/src/rule_context.rs',EXP/'P81-20260916/src/rules.rs',EXP/'P81-20260916/data/setup.json',EXP/'P128-20260924/src/binding.rs',EXP/'P128-20260924/src/main.rs',EXP/'P119-20260923/src/main.rs',EXP/'P131-20261125/data/train.jsonl']
sourcepaths += [ROOT/'grammar_p9.py',ROOT/'grammar_p21.py']
sourcepaths += [p for p in PREV.iterdir() if p.is_file()]
for p in sourcepaths:pins[str(p)]=sha(p)
p21={str(ROOT/p):h for p,h in read(ROOT/'releases/p21-stable/lock.json')['files_sha256'].items()}
save('kaynak-makbuzu.json',dict(at=now(),files_sha256=pins,P21_files_sha256=p21))
allrows=rows(RUN/'results/all-416-questions.jsonl');diag=[r for r in allrows if r['cohort']=='diagnostic'];assert len(diag)==128
inputs={r['id']:r for r in rows(RUN/'data/inputs/main.jsonl')};contexts={c['id']:c for c in rows(RUN/'data/public/context-evidence.jsonl')};arms=('SF','K','U')
index={(r['actor'],r['object'],r['owner_present'],r['order'],r['role'],r['rotation']):r for r in diag}
def correct(r,a):return r['predictions'][a]==r['target']
def brief(r):return dict(id=r['id'],source_clause=r['sentences'][2],question=r['question'],choices=r['choices'],gold=r['answer'],gold_letter=chr(65+r['target']),absence_letter=chr(65+r['choices'].index('Belirtilmedi')),answers={a:r['predicted_text'][a] for a in arms},margins={a:r['margins'][a]['gold_minus_absence'] for a in arms},field_line=r['field_line'],active_tokens=r['active_tokens'])
sf_errors=[r for r in diag if not correct(r,'SF')];extra=[r for r in diag if correct(r,'SF') and not correct(r,'K')]
assert len(sf_errors)==8 and len(extra)==1 and extra[0]['id']=='diag:C03:VSO:subject:R2'
focus=sf_errors+extra;cases=[]
for r in focus:
 key=(r['actor'],r['object'],r['owner_present'],r['order'],r['role'],r['rotation']);x=inputs[r['id']];c=contexts[r['context_id']];binding=c['bindings'][2]
 cv=context_view(c['sentences'],c['bindings']);assert cv==c['view'];q=parse_question(r['question'],x['query_candidates']);rt=route(q,cv)
 assert q==x['query'] and rt==x['routing'] and rt['selected_event_id']=='C3' and q['requested_role']=='SUBJECT'
 rendered=render_role_views(r['context'],r['question'],r['choices'],q,rt,cv);assert rendered['prompts']==x['prompts']
 assert x['computed_field']['state']=='SOURCE_FIELD' and x['computed_field']['value'].lower()=='ressam'
 assert x['D']['state']=='ANSWER' and x['D']['prediction']==r['target']
 assert binding['status']=='G0_CONSENSUS' and binding['candidate_generation_complete'] and binding['enumeration_complete']
 ans=binding['conditional_role_answer'];assert type(ans['subject']) is int and type(ans['predicate']) is int and type(ans['object']) is int
 assert ans['possessor'] is None and ans['possessed'] is None
 assert cv[2]['evidence']['owner'] is None and cv[2]['owner_state']=='NO_OVERT_OWNER'
 assert all('açık sahip belirtilmemiş' in p and 'durum=VAR' in p and not re.search(r'\b(?:null|None)\b',p) for p in x['prompts'].values())
 neighbors={}
 for name,axis,value in [('word_order',3,'SVO' if r['order']=='VSO' else 'VSO'),('actor',0,'yazar'),('owner_present',2,True),('object',1,'tahta' if r['object']=='resim' else 'resim'),('question_role',4,'owner')]:
  k=list(key);k[axis]=value;neighbors[name]=brief(index[tuple(k)])
 rotations=[]
 for k in range(4):
  kk=list(key);kk[5]=k;other=index[tuple(kk)];xx=inputs[other['id']]
  assert other['context_id']==r['context_id'] and xx['query']==x['query'] and xx['routing']==x['routing'] and xx['computed_field']==x['computed_field']
  for a in arms:
   assert xx['prompts'][a].split('\nA) ',1)[0]==x['prompts'][a].split('\nA) ',1)[0]
   assert len(xx['ids'][a])==len(x['ids'][a])
  rotations.append(brief(other))
 cases.append({**brief(r),'kind':'SF_ERROR' if not correct(r,'SF') else 'K_EXTRA_LOSS','verified_failure_stage':'MODEL_OPTION_PREFERENCE_WITH_CORRECT_SOURCE_FIELD','neighbors':neighbors,'rotation_block':rotations,'native_binding_sha256':digest(binding),'binding_null_paths':dict(nulls(binding)),'source_role_indices':ans,'source_generation_complete':True,'input_null_literal':False})
ressam=[r for r in diag if r['actor']=='ressam' and not r['owner_present'] and r['role']=='subject'];assert len(ressam)==16
matrix=[brief(r) for r in ressam]
order_counts={order:{a:sum(correct(r,a) for r in ressam if r['order']==order) for a in arms}|{'n':8} for order in ['VSO','SVO']}
rotation_counts={str(k):{a:sum(correct(r,a) for r in ressam if r['rotation']==k) for a in arms}|{'n':4} for k in range(4)}
order_pairs=[]
for obj,k in itertools.product(('resim','tahta'),range(4)):
 before=index['ressam',obj,False,'VSO','subject',k];after=index['ressam',obj,False,'SVO','subject',k]
 order_pairs.append(dict(object=obj,rotation=k,before=brief(before),after=brief(after),margin_delta={a:after['margins'][a]['gold_minus_absence']-before['margins'][a]['gold_minus_absence'] for a in arms},correctness_delta={a:int(correct(after,a))-int(correct(before,a)) for a in arms}))
assert order_counts['VSO']['SF']==3 and order_counts['SVO']['SF']==5
assert order_counts['VSO']['K']==2 and order_counts['SVO']['K']==5
# All prompt variants, including sentinels, are textual evidence plus ordinary integer token IDs.
all_input=list(inputs.values())+rows(RUN/'data/inputs/sentinel.jsonl');literal_null=0
for r in all_input:
 for a in arms:
  literal_null+=bool(re.search(r'\b(?:null|None)\b',r['prompts'][a]));assert all(type(i) is int for i in r['ids'][a])
assert literal_null==0 and len(all_input)*3==1296
registry=read(ROOT/'registry/s05-v0.3.1.json');records=registry['records'];byid={r['id']:r for r in records};assert len(records)==len(byid)==852
old_registry=read(ROOT/'upstream/base/registry/v0.3.0.json')
assert sha(ROOT/'registry/s05-v0.3.1.json')==read(ROOT/'releases/p21-stable/lock.json')['files_sha256']['registry/s05-v0.3.1.json']
fields=[]
for path in [('surface',),('template',),('realization_pattern',),('composition','expansion'),('process','symbol'),('legacy',)]:
 matched=[]
 for r in records:
  value=r;exists=True
  for k in path:
   if not isinstance(value,dict) or k not in value:exists=False;break
   value=value[k]
  if exists and value is None:matched.append(r)
 fields.append(dict(field='.'.join(path),null_count=len(matched),generator_enabled=sum(r['generator_enabled'] for r in matched),record_kinds=dict(collections.Counter(r['record_kind'] for r in matched)),ids=[r['id'] for r in matched]))
assert all(not r['generator_enabled'] for r in records if r['surface'] is None)
assert all(r['record_kind']=='zero_morpheme' and r['surface']=='' and r['is_zero'] for r in records if r['generator_enabled'] and r['realization_pattern'] is None)
assert not any(r['input_pos'] is None or r['output_pos'] is None or r['id'] is None or r['morpheme_ids'] is None for r in records)
# Check native source's frozen row table against the registry for null-sensitive runtime fields.
rust=(EXP/'P81-20260916/src/rule_data.rs').read_text(encoding='utf-8');rustrows={re.search(r'Row\{id:"([^"]+)"',line)[1]:line for line in rust.splitlines() if line.startswith('Row{id:')}
assert len(rustrows)==876 and set(byid)<=set(rustrows)
extra_ids=set(rustrows)-set(byid)
expected_extra={"P9:fiE:"+r['id'] for r in records if r['morpheme_ids']==['V_INHERENT']}
expected_extra|={'P9:ylE:zero3sg','P9:clE:zero3pl','P9:ylE:zero3pl','P9:hlE:pron:im'}
expected_extra|={'P9:vtE:pron:'+s for s in ['nunla','nla','inle','imle']}
expected_extra|={'P21:isE:'+family+':'+byid[rid]['surface'] for family in ['manner','asif'] for rid in ['isE0011','isE0012','isE0013','isE0014']}
assert extra_ids==expected_extra and len(extra_ids)==24
assert all('surface:None' not in rustrows[rid] and 'pattern:None' not in rustrows[rid] for rid in extra_ids)
for r in records:
 line=rustrows[r['id']]
 for field,rustfield in [('surface','surface'),('realization_pattern','pattern')]:
  val=r[field];expected='None' if val is None else 'Some('+json.dumps(val,ensure_ascii=False)+')'
  assert rustfield+':'+expected+',' in line,(r['id'],field)
 assert 'enabled:'+str(r['generator_enabled']).lower()+',' in line
 assert 'kind:'+json.dumps(r['record_kind'])+',' in line
# Pure condition fixtures; no analyzer/native execution and no file modification.
spec=importlib.util.spec_from_file_location('suffix_conditions_audit',ROOT/'upstream/base/src/r5/conditions.py');conditions=importlib.util.module_from_spec(spec);spec.loader.exec_module(conditions)
ctx=dict(pos='NOUN',last_vowel='i',last_voiceless=False,last_segment='CONSONANT',requires_pronominal_n=False)
fixtures={
 'normal_accusative':conditions.check_record(byid['hlE0002'],ctx),
 'null_on_ordinary_suffix_rejected':conditions.check_record({**byid['hlE0002'],'realization_pattern':None},ctx),
 'licensed_zero_3sg':conditions.check_record(byid['ksE0000'],dict(pos='PREDICATE',zero_transition_license=['AGR_3_SING'])),
 'unlicensed_zero_rejected':conditions.check_record(byid['ksE0000'],dict(pos='PREDICATE'))}
assert fixtures['normal_accusative']['accepted'] and fixtures['licensed_zero_3sg']['accepted']
assert 'NO_REALIZATION' in fixtures['null_on_ordinary_suffix_rejected']['errors'] and not fixtures['unlicensed_zero_rejected']['accepted']
cache=read(RUN/'data/native-evidence.json');payloads={r['text']:r['payload'] for r in cache['records'] if r['kind']=='candidates'}
relevant=[]
for word,root,mids in [('Resmi','resim',['CASE_ACC']),('Tahtayı','tahta',['CASE_ACC']),('sildi','sil',['TAM_PAST','AGR_3_SING']),('ressam','ressam',[])]:
 paths=[]
 for p in payloads[word]['paths']:
  k=json.loads(p['key'])
  if k[0]==root and [e[0] for e in k[2]]==mids and k[1] in ('NOUN','VERB'):
   ids=p['registry_analysis']['record_ids'];assert all(i in byid for i in ids)
   paths.append(dict(key=p['key'],record_ids=ids,morpheme_ids=p['registry_analysis']['morpheme_ids'],features=p['registry_analysis']['features'],registry_records=[{k:byid[i][k] for k in ['id','record_kind','surface','realization_pattern','generator_enabled','morpheme_ids','composition']} for i in ids]))
 assert paths,word
 relevant.append(dict(word=word,search_complete=payloads[word]['search_complete'],paths=paths))
pending=[{k:r[k] for k in ['id','record_kind','generator_enabled','label_tr','composition']} for r in records if r['composition']['kind']=='ANALYSIS_PENDING']
used={i for w in relevant for p in w['paths'] for i in p['record_ids']};assert used=={'hlE0002','hlE0005','zmE0002','ksE0000'}
assert not used & {r['id'] for r in pending}
null_audit=dict(status='PASS_FOR_THIS_FAILURE_CHAIN_NOT_UNIVERSAL_DICTIONARY_CERTIFICATION',registry_path=str(ROOT/'registry/s05-v0.3.1.json'),records=852,enabled=728,old_registry_records=850,null_fields=fields,old_registry_null_paths=dict(nulls(old_registry)),enabled_null_pattern_ids=[r['id'] for r in records if r['generator_enabled'] and r['realization_pattern'] is None],critical_id_pos_morpheme_nulls=0,native_static_rows_matched=852,native_runtime_rows=876,native_extra_record_ids=sorted(extra_ids),native_extra_null_surface_or_pattern=0,pure_condition_fixtures=fixtures,relevant_cached_paths=relevant,pending_composition_entries=pending,pending_entries_used_in_relevant_paths=[],model_prompt_views_scanned=1296,null_literals_in_prompts=0,source_owner_null='expected absence: possessor/possessed null -> NO_OVERT_OWNER -> açık sahip belirtilmemiş; subject stays integer and VAR',conclusion='No evidence that dictionary null corruption caused these nine errors; correct morphology/role/source field reaches the model. Nullable metadata, licensed zero morph, explicit owner absence and unknown analysis are distinct.',scope_limit='Other registry entries are not linguistically certified by this audit. Five enabled ANALYSIS_PENDING metadata entries remain outside the inspected paths; no blanket replacement of nulls.')
save('NULL-DENETIMI.json',null_audit)
train=rows(EXP/'P131-20261125/data/train.jsonl');subjects=[r for r in train if r['role']=='subject'];train_ressam=[r for r in subjects if r['answer']=='ressam'];context_train={r['context_id']:r for r in train}
def lower(s):return s.replace('I','ı').replace('İ','i').lower()
rr_events=[]
for c in context_train.values():
 for ev in c['evidence']:
  if ev['subject'] and lower(ev['subject']['raw'])=='ressam':rr_events.append(ev)
assert not any(lower(e['object']['raw']) in ('resmi','resmini') for e in rr_events)
tahta_train=[r for r in train_ressam if lower(r['evidence'][r['target_event_reference_only']]['object']['raw']) in ('tahtayı','tahtasını')]
assert len(tahta_train)==4 and all(r['target']==0 for r in tahta_train)
training=dict(rows=512,unique_contexts=len(context_train),subject_rows=len(subjects),subject_gold_absence=sum(r['answer']=='Belirtilmedi' for r in subjects),ressam_subject_rows=len(train_ressam),ressam_subject_correct_letters=dict(collections.Counter(chr(65+r['target']) for r in train_ressam)),ressam_resim_events=0,ressam_tahta_subject_rows=[{k:r[k] for k in ['id','question','choices','answer','target','owner_present']} for r in tahta_train],SF_role_trace_seen=sum('Soru çözümlemesi:' in r['prompts']['N'] for r in train),interpretation='Global ressam labels balanced A/B/C/D (4 each); ressam-tahta subfamily always A. Local composition/position coverage and unseen SF format are hypotheses, not proven learned mechanism. Base pretraining unknown.')
report=dict(cases=cases,ressam_absent_subject_matrix=matrix,order_counts=order_counts,rotation_counts=rotation_counts,order_pairs=order_pairs,SF_error_output_letters=dict(collections.Counter(chr(65+r['predictions']['SF']) for r in sf_errors)),training=training,null_audit_file='NULL-DENETIMI.json',observed_failure_stage='Correct candidates/subject/route/VAR field, unstable model option preference.',order_confound=['word order','sentence-initial capitalization','raw source spans','G0 lexical identity count and tek/çoklu field text','active token length +2 in SVO','changed positions'],rotation_scope='Only four cyclic rotations. Cannot isolate correct-option letter from Belirtilmedi letter or distractor order. Input before option block, native binding, role and field identical within each block.',instruction_scope='K and U lengths equal and body identical. Their different logits/answer on extra loss rule out gross padding width alone; one reminder control is not pure semantic causality.',new_model_calls=0,new_native_calls=0,training_steps=0)
save('inceleme.json',report)
notes={
 'diag:C01:VSO:subject:R0':'Ressam A şıkkında ve Belirtilmedi D şıkkında olmasına rağmen üç kol da yanlış. Aynı şıklarla SVO karşıtı üçünde doğru. Dolayısıyla yalnız ilk şıkta bulunmak yeterli değil; diziliş/gösterim paketiyle etkileşim var.',
 'diag:C01:VSO:subject:R1':'Ressam D, Belirtilmedi C. SVO karşıtı da üç kolda yanlış; sıra değişimi bu paneli kurtarmıyor. Nesne tahta yapıldığında aynı VSO/R1 paneli yine üç kolda yanlış.',
 'diag:C01:VSO:subject:R2':'Ressam C, Belirtilmedi B. SVO karşıtı da yanlış. Tahta karşıtı SF/U için doğru, K için yanlış; K ek kaybının eşlenmiş resim komşusu bu kayıt.',
 'diag:C01:VSO:subject:R3':'Ressam B, Belirtilmedi A. SVO karşıtı da yanlış. Tahta karşıtı üç kolda doğru. Belirtilmedi farklı harfe taşınınca da seçiliyor; tek sabit cevap harfi hatası değil.',
 'diag:C01:SVO:subject:R1':'Özne cümle başında olduğu halde yanlış. Aynı cümlenin R0 paneli doğru; yalnız seçenek bloğu değişirken cevap değişiyor. Tahta/SVO/R1 karşıtı üç kolda doğru.',
 'diag:C01:SVO:subject:R2':'Cümle başındaki Ressam ve açık VAR satırına rağmen Belirtilmedi. Aynı cümle R0 ile doğru; tahta/SVO/R2 de doğru. K, doğru−yokluk marjını daha da düşürüyor.',
 'diag:C01:SVO:subject:R3':'Ressam B, Belirtilmedi A; cümle başı tek başına yeterli değil. Aynı SVO cümlesinin R0 paneli doğru; tahta/SVO/R3 üç kolda doğru.',
 'diag:C03:VSO:subject:R1':'Tahta olmasına rağmen üç kol da yanlış. SF marjı −0.625 ile karar sınırına yakın, K −4.875 ile yanlış cevabı güçlendiriyor. SVO karşıtı ve VSO R0/R3 doğru; salt resim belirsizliğiyle açıklanamaz.',
 'diag:C03:VSO:subject:R2':'K ek kaybı. SF/U doğru ressam derken K Belirtilmedi diyor. Gövde ve kaynak aynı, K/U token uzunlukları eşit. Marj SF +7.625 → K −3.625; U +7.875. SVO karşıtı üç kolda doğru. K metni bu panelde kararı tersine çeviriyor.'}
for c in cases:c['case_assessment']=notes[c['id']]
report['cases']=cases;save('inceleme.json',report)
lines=['P134 — SF sekiz hata ve K ek kaybı: tek tek inceleme','Yalnız mevcut çıktılar; yeni model/native çağrısı ve eğitim 0.','',
 'SONUÇ: İncelenen dokuz hatada morfoloji adayı, soru rolü, C3 olayı ve özne=ressam/VAR alanı doğru. Bozulma modelin seçenek tercihinde. Ek sözlüğündeki null verisinin bu zinciri bozduğunu gösteren bulgu yok. Bu, bütün sözlüğün eksiksiz olduğu iddiası değildir.','',
 'ŞIK DÜZENLERİ (A/B/C/D):','R0 ressam / yazar / memur / Belirtilmedi','R1 yazar / memur / Belirtilmedi / ressam','R2 memur / Belirtilmedi / ressam / yazar','R3 Belirtilmedi / ressam / yazar / memur','',
 'VSO: Sildi ressam resmi/tahtayı. SVO: Ressam sildi resmi/tahtayı.','Pozitif marj doğru ressam seçeneğini, negatif marj Belirtilmedi seçeneğini destekler. Logit farkı kalibre güven değildir.','']
for i,c in enumerate(cases,1):
 lines += [f"{i}. {c['id']} ({c['kind']})",c['source_clause'],c['question'],'Şıklar: '+' | '.join(chr(65+j)+') '+v for j,v in enumerate(c['choices'])),c['field_line'],'Beklenen: ressam; '+ ' / '.join(a+': '+c['answers'][a] for a in arms),'Doğru−Belirtilmedi marjı: '+' / '.join(a+': '+str(c['margins'][a]) for a in arms),notes[c['id']],'Yazar karşıtı: '+' / '.join(a+': '+c['neighbors']['actor']['answers'][a] for a in arms),'Sahip-var özne karşıtı: '+' / '.join(a+': '+c['neighbors']['owner_present']['answers'][a] for a in arms),'Aynı sahip-yok olayına sahip sorusu: '+' / '.join(a+': '+c['neighbors']['question_role']['answers'][a] for a in arms),'']
lines += ['ETKİLERİN AYRIMI','Şık karşıtlarında cümle, native bağlama, soru/olay/alan ve başlık dışındaki şık öncesi metin birebir aynı; yalnız seçenek bloğu değişiyor. Uzunluklar aynı. Kaynak null alanları da aynı. Dolayısıyla bu bloktaki cevap değişimini değişen bir sözlük/null kaydına bağlayamayız.','Dört döndürme tüm seçenekleri birlikte taşır. Ressamın harfi, Belirtilmedi harfi ve çeldirici sırası bağımsızlaştırılmadı; yalnız A/C/D harfine nedensellik yüklenmez. SF hatalarında Belirtilmedi A/B/C/D harflerinin hepsinde seçiliyor.','Ressam/sahip-yok özne 16 kaydında VSO doğruluğu SF/K/U=3/8,2/8,3/8; SVO=5/8,5/8,5/8. Tahta SVO karşıtlarının dördü de doğru; resim SVO yalnız R0 doğru.','Diziliş karşıtı saf sözcük sırası deneyi değildir: büyük harf, özne/eylem aralıkları, Ressam için ek PROPN adayı, G0_kök=tek/çoklu satırı, +2 aktif token ve konumlar birlikte değişir. G0 çokluğu otomatik hata değildir; daha iyi SVO tarafında çoklu yazıyor.','SF/K/U genişliği daima 512. K ve U birbirleriyle eş uzunlukta ve gövdeleri aynı. K ek kaybı yalnız toplam genişlikle açıklanamaz; yine de tek hatırlatma kontrolü saf anlam nedeni kanıtlamaz.','',
 'EĞİTİM VERİSİNDEN İPUÇLARI','N eğitiminde 256 özne etiketi var, Belirtilmedi olan özne etiketi 0. Ressam özne 16 kayıt: A/B/C/D dörder; genel harf dengesizliği yok.','Fakat ressam–resim birleşimi 256 eğitim bağlamındaki olaylarda yok. Ressam–tahta alt ailesinin dört özne kaydı da A hedefli. Sahip-yok iki kayıtta Sildi ressam tahtayı. metni ve A=ressam / D=Belirtilmedi düzeni var; B/C memur/yazar sırası tanı R0 ile ters.','N eğitimi üç olaylı eski N biçiminde; SF alan/rol izi eğitim girdilerinde yok. Yerel birleşim/pozisyon kapsamı ve yeni girdi biçimi genelleme zorluğu için aday açıklamalardır. Eğitim etiketi bozukluğu, tek harf alışkanlığı veya temel modelde hiç görülmediği kanıtlanmış değildir.','',
 'NEDEN DEĞERLENDİRMESİ','Doğrudan gözlem: açık özne var olmasına rağmen sahip yokluğu cevabı seçiliyor; şık/gösterim koşulları bunu değiştiriyor. Bu, yokluk bilgisinin yanlış role genellenmesine benzeyen model davranışıdır. İç dikkat veya tek bir öğrenilmiş kural bu kayıtlardan ölçülmedi.','K yönergesinin kısa rol koşulu sorunu çözmedi. Sadece yönerge cümlesi, sadece resim sözcüğü veya sadece şık harfi tek başına yeterli açıklama değil.','Sahip yokluğu bilgisini silmek veya null değerleri topluca doldurmak bu bulgudan çıkmaz. Doğru sahip-yok cevaplarını bozma riski olan yeni bir temsil değişikliği olur; bu incelemede böyle bir değişiklik yapılmadı.']
(B/'9-HATA.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
null_lines=['P134 — Ek sözlüğü null denetimi','Kapsam: P21 kilidindeki registry/s05-v0.3.1.json (852 kayıt); tarihsel upstream/base/registry/v0.3.0.json (850 kayıt).','',
 'Alan | null sayısı | etkin sayısı']+[f"{f['field']} | {f['null_count']} | {f['generator_enabled']}" for f in fields]+['',
 'surface/template null olan 28 kayıt: 22 kural, 5 yineleme işlemi, 1 eski kayıt. Hiçbiri yüzey eki üreticisi olarak etkin değil. Bu kayıtlarda eklenecek düz yüzey olmadığı için alan uygulanmıyor.','realization_pattern null olan 74 kaydın yalnız beşi etkin: bfE0000, ksE0000, ksE0036, zmE0000, zmE0044. Hepsi zero_morpheme; surface boş dize, is_zero true. Bunlar boş/bozuk ek değil, koşullu sıfır geçişler.','Sildi: sil + TAM_PAST + AGR_3_SING; önbellekte record_ids [zmE0002, ksE0000]. di yüzeyi ve DI şablonu dolu; ksE0000 yüzeye harf eklemeyen üçüncü tekil kişi. Özne ressamdan kaybolmuyor.','Resmi: resim + CASE_ACC; hlE0002, yüzey i, şablon I. Tahtayı: tahta + CASE_ACC; hlE0005, yüzey yı, şablon yI. Ressam: NOUN, ek dizisi boş; bir null ek kaydı değil. İlgili doğru yollar önbellekte mevcut ve tamamlanmış.','',
 'composition.expansion 821 null: 806 ATOMIC, 7 ANALYSIS_PENDING, 4 SYNCHRONIC_ATOMIC_CONVERB, 4 BOUNDARY_PROCESS_PLUS_SUFFIX. Bunların tümüne aynı anlam verilmez. Yedi bekleyen ayrıştırma metadatasının beşi etkin ek kayıtlarında (ffE0003..ffE0006, fiE0025); hiçbiri incelenen doğru yollarda kullanılmıyor. Bu inceleme onların dilbilimsel doğruluğunu onaylamaz.','process.symbol 18 null yalnız kural metadatasında; legacy 82 null eski kayda bağlantı bilgisinin bulunmadığı kayıtlardadır. Kimlik, morfem listesi, giriş/çıkış POS alanlarında null yok.','Native Rust ROWS tablosu 876 kayıttır: temel sözlüğün 852 satırında surface/pattern/enabled/kind alanları eşleşti; ek 24 kayıt kilitli grammar_p9.py ve grammar_p21.py sürüm uzantılarıdır. Bu 24 ek kayıtta surface/pattern null yoktur ve incelenen doğru yollar bunları kullanmaz. Rust ve Python koşul denetiminde normal ekin boş şablonu reddedilir; zero_morpheme özel olarak ayrılır ve lisans gerektirir. Saf CPU fikstürleri normal CASE_ACC, kasıtlı null kalıp reddi, lisanslı sıfır kişi ve lisanssız sıfır reddini doğruladı.','',
 'SÖZLÜK NULL İLE SAHİP YOKLUĞUNU KARIŞTIRMA','Native bağlamadaki possessor:null / possessed:null, bu G0 cümlesinde açık tamlayan bulunmamasıdır. Özne indeksi 0 veya 1 olarak doludur. evidence.owner:null NO_OVERT_OWNER durumuyla birlikte taşınır.','Metin üreticisi bu durumu “açık sahip belirtilmemiş” diye yazar. Özne sorusunda alan “özne=ressam/Ressam; durum=VAR” olarak kalır. Query reason:null ve fallback_reason:null başarılı çözüm/geri dönüş gerekmemesi metadatasıdır. Belirsizlik ayrı ANALYSIS_UNKNOWN durumudur; sahip yokluğu diye sunulmaz.','1.296 girdi görünümünde ham null/None sözcüğü yok; model yalnız token kimlikleri ve maske alır. JSON sözlüğü veya native null alanı model forward işlevine verilmez. Sahip yokluğu ANLAMI ise doğru olarak açık cümleyle iletilir; bu anlamın yanlış rol cevabına taşınması model davranışıdır.','',
 'SONUÇ','Bu dokuz hata için sözlük null bozulması saptanmadı. Aynı native bağlama/null imzası ve doğru alan korunurken şık sırası veya K metni cevabı değiştiriyor. Kaynak/role kadar hatalı değer kaybı yok; sonuç model seçeneğinde sapıyor.','Bu bütün sözlük için eksiksizlik sertifikası değildir. P21/null değerleri değiştirilmedi, native/model yeniden çalıştırılmadı.']
(B/'NULL-DENETIMI.txt').write_text('\n'.join(null_lines)+'\n',encoding='utf-8')
roadmap=['P134 sonrası çalışma yönü — yalnız öneri','1. SF referans kalsın; K ilerletilmesin. K ile 768 genişletmesi veya eğitim başlatılmadı.','2. P21 sözlüğündeki null alanlarını topluca doldurma. Metadatanın uygulanmaması, lisanslı sıfır morfem, açık sahip yokluğu ve analiz belirsizliği ayrı sözleşmelerdir.','3. Sonraki pilot istenirse şık etkisi için doğru cevabın yeri ile Belirtilmedi/çeldirici yerlerini bağımsızlaştır; dört döndürmeyi bağımsız örnek sayma.','4. Diziliş etkisini büyük harf, G0 tek/çoklu metni, karakter aralığı ve token konumundan ayır. Bu kayıtlar yalnız birlikte değişen gösterim paketini ölçtü. Yeni kontrol tasarımı daha sonra dondurulmalı; burada ek model çağrısı yok.','5. Eğitim ileride ayrıca istenirse yerel kişi–nesne–rol–yokluk ve şık kapsamını dengeleme hipotezini ayrı protokolde değerlendir. Bu dokuz görülmüş örneği bağımsız başarı sınavı sayma.','Kapalı TEST açılmadı; mevcut SF cevaplarına D cevabı otomatik yamanmadı.']
(B/'YOL-HARITASI.txt').write_text('\n'.join(roadmap)+'\n',encoding='utf-8')
def esc(s):return html.escape(str(s))
rot_table='<table><tr><th>Panel</th><th>A</th><th>B</th><th>C</th><th>D</th></tr>'+''.join('<tr><td>R'+str(k)+'</td>'+''.join('<td>'+esc(s)+'</td>' for s in index['ressam','resim',False,'VSO','subject',k]['choices'])+'</tr>' for k in range(4))+'</table>'
matrix_table='<table><tr><th>Kayıt</th><th>SF</th><th>K</th><th>U</th><th>SF/K/U doğru−yokluk marjı</th></tr>'+''.join('<tr><td>'+esc(c['id'])+'</td>'+''.join('<td>'+esc(c['answers'][a])+'</td>' for a in arms)+'<td>'+esc(' / '.join(str(c['margins'][a]) for a in arms))+'</td></tr>' for c in matrix)+'</table>'
cards=''
for i,c in enumerate(cases,1):
 cards+='<details open><summary>'+str(i)+'. '+esc(c['id'])+'</summary><p>'+esc(c['source_clause'])+'<br>'+esc(c['question'])+'</p><p>'+esc(' | '.join(chr(65+j)+') '+v for j,v in enumerate(c['choices'])))+'</p><p>'+esc(c['field_line'])+'</p><p>'+esc(' / '.join(a+': '+c['answers'][a]+' (marj '+str(c['margins'][a])+')' for a in arms))+'</p><p>'+esc(notes[c['id']])+'</p><table><tr><th>Tek faktör karşıtı</th><th>Kimlik</th><th>SF / K / U</th></tr>'+''.join('<tr><td>'+esc(k)+'</td><td>'+esc(v['id'])+'</td><td>'+esc(' / '.join(v['answers'][a] for a in arms))+'</td></tr>' for k,v in c['neighbors'].items())+'</table></details>'
null_table='<table><tr><th>Alan</th><th>null</th><th>Etkin kayıt</th></tr>'+''.join('<tr><td>'+esc(f['field'])+'</td><td>'+str(f['null_count'])+'</td><td>'+str(f['generator_enabled'])+'</td></tr>' for f in fields)+'</table>'
page='<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P134 — Dokuz hata ve null denetimi</title><style>body{font:16px/1.6 system-ui,sans-serif;background:#f3f6f8;color:#183043;margin:0}main{max-width:1180px;margin:24px auto;padding:28px;background:white}h1{line-height:1.3}h2{border-bottom:1px solid #cbd5df;padding-bottom:8px;margin-top:32px}table{border-collapse:collapse;width:100%;margin:18px 0;font-size:14px}th,td{border:1px solid #cbd5df;padding:8px;text-align:left;vertical-align:top}th{background:#edf2f6}details{padding:14px;border:1px solid #cbd5df;margin:12px 0}summary{font-weight:650;cursor:pointer}.lead{padding:16px;background:#eaf3ed}code{background:#eef2f5;padding:2px 4px}@media print{body{background:white}main{padding:0;margin:0}tr{break-inside:avoid}}</style><main><h1>P134 — SF’nin sekiz hatası, K’nin ek kaybı ve ek sözlüğü null denetimi</h1><p class="lead">Doğru morfoloji/rol/olay/özne alanı mevcut; sapma modelin seçenek tercihinde. Bu dokuz hata için sözlük null bozulmasına işaret eden bulgu yok. P21 sabit; yeni model/native çağrısı ve eğitim 0.</p><h2>Şık sırası ve cümle dizilişi</h2><p>Her kayıt için doğru cevap ressam. VSO: “Sildi ressam resmi/tahtayı.” SVO: “Ressam sildi resmi/tahtayı.” Pozitif marj ressam, negatif marj Belirtilmedi lehine.</p>'+rot_table+matrix_table+'<p>VSO doğruluğu SF/K/U=3/8,2/8,3/8; SVO=5/8,5/8,5/8. Döndürmelerde yalnız seçenek bloğu değişir. Dizilişte ise büyük harf, kaynak aralıkları, G0 tek/çoklu metni ve +2 token da değişir; saf sözcük sırası etkisi ayrıştırılmış değildir.</p><h2>Dokuz kayıt tek tek</h2>'+cards+'<h2>Ek sözlüğündeki null değerler</h2>'+null_table+''.join('<p>'+esc(s)+'</p>' for s in null_lines[3+len(fields)+1:])+'<h2>Eğitim kapsamı ve nedenin sınırı</h2><p>N eğitiminde 256 özne etiketinden hiçbiri Belirtilmedi değil. Ressam etiketleri genel olarak dengeli; fakat ressam–resim birleşimi yok, ressam–tahta alt ailesi yalnız A hedefli. SF rol/alan biçimi eğitimde yok. Bunlar yerel genelleme ve gösterim duyarlılığı için ipuçları; iç öğrenme mekanizması veya temel modelin eğitim kapsamı kanıtı değil.</p><h2>Yol haritası</h2>'+''.join('<p>'+esc(s)+'</p>' for s in roadmap[1:])+'<p>Ayrıntılı denetlenebilir kayıtlar: inceleme.json, NULL-DENETIMI.json, kaynak-makbuzu.json ve SON-KONTROL.json.</p></main></html>'
(B/'INCELEME.html').write_text(page,encoding='utf-8')
for p,h in pins.items():assert sha(Path(p))==h,p
for p,h in p21.items():assert sha(Path(p))==h,p
assert read(RUN/'STATUS.json')['model_predictions']==1344 and read(RUN/'results/technical.json')['calls']==1344
assert not {'torch','transformers','peft','model_adapter'} & set(sys.modules)
checks=dict(status='PASS',at=now(),source_files=len(pins),P21_files=166,SF_error_cases=8,K_extra_cases=1,total_cases=9,rotation_context_blocks=4,ressam_absent_subject_rows=16,cached_prompts_replayed=27,model_prompt_views_null_scanned=1296,model_prompt_literal_nulls=0,registry_records=852,historical_registry_records=850,native_static_rows_equal=852,native_total_rows=876,native_versioned_extra_rows=24,pure_condition_checks=4,model_calls_unchanged=1344,new_model_calls=0,new_native_calls=0,training_steps=0,new_checkpoints=0,all_source_hashes_unchanged=True)
save('SON-KONTROL.json',checks)
save('inceleme-makbuzu.json',dict(status='COMPLETE_READ_ONLY_REVIEW',at=now(),files_sha256={p.name:sha(p) for p in sorted(B.iterdir()) if p.is_file() and p.name!='inceleme-makbuzu.json'},new_model_calls=0,new_native_calls=0,training_steps=0))
print(json.dumps(checks,ensure_ascii=False))
