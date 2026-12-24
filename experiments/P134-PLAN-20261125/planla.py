"""Plan only. CPU tokenizer, hashes and factorial descriptors; no model/native execution."""
import os, sys, json, hashlib, itertools, collections, html
from pathlib import Path
from datetime import datetime, timezone, timedelta
from tokenizers import Tokenizer
BASE=Path(__file__).resolve().parent
ROOT=Path(r'C:/TurkTokenizer')
EXP=Path(r'V:\TurkTokenizer\Deneyler')
R1=EXP/'P133-R1-20261125'; REVIEW=EXP/'P133-HATA-INCELEMESI-20261125'
for key in ('TEMP','TMP','TMPDIR'): os.environ[key]=str(BASE/'tmp')
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def rows(p): return [json.loads(s) for s in Path(p).read_text(encoding='utf-8-sig').splitlines() if s.strip()]
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''): h.update(b)
 return h.hexdigest()
def write(name,x): (BASE/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def verify(pins):
 bad=[p for p,h in pins.items() if not Path(p).is_file() or sha(p)!=h]
 assert not bad, ('SOURCE_DRIFT',bad)
def now(): return datetime.now(timezone(timedelta(hours=3))).isoformat()
assert not (BASE/'protocol.json').exists(), 'Do not overwrite a sealed plan.'
pins=read(REVIEW/'kaynak-makbuzu.json')['files_sha256'].copy();verify(pins)
for p in sorted(REVIEW.iterdir()):
 if p.is_file(): pins[str(p)]=sha(p)
for p in [ROOT/'AGENTS.md',ROOT/'README-STABLE.md',ROOT/'DEVAM-NOKTASI-P133.md',EXP/'AGENTS.md',R1/'data/sentinels.json',R1/'scripts/readout.py']:
 if p.is_file(): pins[str(p)]=sha(p)
lockpath=ROOT/'releases/p21-stable/lock.json'
assert sha(lockpath)=='99ebf5ca4de9cadbabf7e19ca9d0c74a8eed6f9e2091ffbeec96e958d808abda'
lock=read(lockpath);p21pins={str(ROOT/p):h for p,h in lock['files_sha256'].items()};verify(p21pins)
assert len(p21pins)==166 and lock['vocabulary_size']==345127
assert read(R1/'results/technical.json')['calls']==1600
write('kaynak-makbuzu.json',{'at':now(),'files_sha256':pins,'p21_files_sha256':p21pins,'historical_valid_P133_calls':1600,'historical_total_P133_calls':1681})
oldprotocol=read(R1/'protocol.json');results=rows(R1/'results/all-288-questions.jsonl');refs=rows(R1/'data/reference/main.jsonl');sentinel_ids=read(R1/'data/sentinels.json')
assert len(results)==288 and len(refs)==288 and len(sentinel_ids)==16
errors=[r['id'] for r in results if r['predictions']['SF']!=r['target']]
assert errors==['new_assessment:F018:absent:A:subject','new_assessment:F018:absent:B:subject','assessment:F029:absent:A:subject','assessment:F029:absent:B:subject']
owner_losses=[r['id'] for r in results if r['category']=='owner_present' and r['predictions']['T']!=r['target']]
s_control=[r['id'] for r in results if r['cohort']=='controls' and r['predictions']['S']!=r['target']]
assert len(owner_losses)==9 and s_control==['assessment:F028:present:A:owner']
selection={'status':'PLAN_ID_LIST_ONLY_NOT_WORKING_DATASET','regression_ids':[r['id'] for r in refs],'sentinel_ids':sentinel_ids,
 'watchlists':{'four_SF_errors':errors,'nine_T_owner_present_losses':owner_losses,'S_control_loss':s_control,
 'routing_not_unique':[r['id'] for r in results if r['routing']['routing_state']!='UNIQUE'],
 'all_owner_present':[r['id'] for r in refs if r['category']=='owner_present'],
 'all_owner_absent':[r['id'] for r in refs if r['category']=='owner_absent']}}
write('secim-listesi.json',selection)
mid={'SF':'Sahibin kimliği açıkça belirtilmiyorsa Belirtilmedi seç.',
 'K':'Yalnız sahiplik sorusunda, sorulan olayın açık sahibi belirtilmemişse Belirtilmedi seç.',
 'U':'Sahibin kimliği açıkça belirtilmiyorsa Belirtilmedi seç. Verilen bilgileri dikkate al.'}
heads={k:'Yalnız verilen bağlama göre cevapla. '+v+' Yanıt olarak yalnız seçenek harfini ver.' for k,v in mid.items()}
T=Tokenizer.from_file(str(EXP/'hf-runtime-v1/Qwen3-0.6B-Base/tokenizer.json'))
def encode(s): return T.encode(s,add_special_tokens=False).ids
headlens={a:len(encode(h)) for a,h in heads.items()}
assert headlens=={'SF':43,'K':54,'U':54}
assert [encode(s) for s in [' A',' B',' C',' D']]==[[362],[425],[356],[422]]
stats={a:[] for a in heads};length_delta=collections.Counter();example_checks=[]
for name in ('main.jsonl','sentinel.jsonl'):
 for row in rows(R1/'data/inputs'/name):
  p=row['prompts']['SF'];head,body=p.split('\n',1)
  assert head==heads['SF'] and encode(p)==row['ids']['SF']
  prompts={a:h+'\n'+body for a,h in heads.items()};lens={a:len(encode(v)) for a,v in prompts.items()}
  assert lens['K']==lens['U'] and max(lens.values())<=512
  assert all(v.split('\n',1)[1]==body for v in prompts.values())
  for a,n in lens.items():stats[a].append(n)
  length_delta[lens['K']-lens['SF']]+=1
  if row['id'] in errors:example_checks.append({'id':row['id'],'original_SF_prompt_sha256':hashlib.sha256(p.encode()).hexdigest(),'full_prompt_token_lengths':lens,'body_identical_between_arms':True,'query_role':row['query']['requested_role'],'selected_event':row['routing']['selected_event_id'],'field_line':row['field_line'],'no_prediction_made':True})
assert len(example_checks)==4 and len(stats['SF'])==304
cpu_tokens={'instruction_tokens':headlens,'existing_rows':304,'main':288,'sentinel':16,'existing_SF_cached_ids_equal':True,'arm_body_equal':True,'K_U_full_length_equal_all_rows':True,'K_minus_SF_tokens':dict(length_delta),'full_prompt_lengths':{a:{'min':min(ns),'max':max(ns),'count':len(ns)} for a,ns in stats.items()},'four_error_examples':example_checks,'new_diagnostic_prompts_generated':0,'model_loaded':False,'native_executed':False}
write('YONERGE-TOKEN-KONTROL.json',cpu_tokens)
actors=['ressam','yazar'];objects=['resim','tahta'];presence=['present','absent'];orders=['VSO','SVO'];roles=['subject','owner'];options=['ressam','yazar','memur','Belirtilmedi']
rotations=[options[k:]+options[:k] for k in range(4)]
lattice=list(itertools.product(actors,objects,presence,orders,roles,range(4)))
assert len(lattice)==128 and len(set(lattice))==128
categories=collections.Counter();letters=collections.Counter();counts_by_cell=collections.Counter()
for actor,obj,own,order,role,rot in lattice:
 answer=actor if role=='subject' else 'memur' if own=='present' else 'Belirtilmedi';cat='subject' if role=='subject' else 'owner_'+own
 categories[cat]+=1;letters[rotations[rot].index(answer)]+=1;counts_by_cell[(actor,obj,own)]+=1
assert dict(categories)=={'subject':64,'owner_present':32,'owner_absent':32}
assert set(letters.values())=={32} and set(counts_by_cell.values())=={16}
for actor,obj,own,order,role in itertools.product(actors,objects,presence,orders,roles):
 answer=actor if role=='subject' else 'memur' if own=='present' else 'Belirtilmedi'
 assert sorted(r.index(answer) for r in rotations)==[0,1,2,3]
inflected={'resim':{'absent':'resmi','present':'resmini'},'tahta':{'absent':'tahtayı','present':'tahtasını'}}
semantic_cells=[]
for actor,obj,own in itertools.product(actors,objects,presence):
 noun=inflected[obj][own];phrase='memurun '+noun if own=='present' else noun
 semantic_cells.append({'actor':actor,'object':obj,'owner_presence':own,'VSO_example':f'Sildi {actor} {phrase}.','SVO_example':f'{actor.capitalize()} sildi {phrase}.','subject_question':phrase[0].upper()+phrase[1:]+' kim sildi?','owner_question':f'{actor.capitalize()} kimin {inflected[obj]["present"]} sildi?','subject_expected':actor,'owner_expected':'memur' if own=='present' else 'Belirtilmedi','planned_rows':16})
write('tasarim-hucreleri.json',{'status':'EIGHT_PLAN_CELLS_NOT_RUNNABLE_DATASET','semantic_cells':semantic_cells,'option_rotations':rotations})
reg_counts=dict(collections.Counter(r['category'] for r in refs))
assert reg_counts=={'owner_present':72,'subject':144,'owner_absent':72}
assert collections.Counter(r['cohort'] for r in refs)=={'controls':128,'stress':160}
runtime=oldprotocol['runtime'].copy()
runtime.update({'planned_call_order':'16 DEV sentinel IDs x SF,K,U; ordered 288 regression IDs x SF,K,U; diagnostic actor,object,presence,word_order,role,rotation x SF,K,U; same sentinel block.',
 'checks':'48 start/end pairs exact logits/probabilities/answers/ties/shapes. All 288 SF main outputs must exactly match P133-R1 SF; 16 SF sentinels also compared with R1. Stop and preserve on technical deviation; no automatic retry.',
 'overflow':'All 1,248 main and 48 distinct sentinel prompts <=512 before model loading. K/U full token counts equal per question. No truncation, dropping, widening or output-dependent revision.',
 'readout':'Original spaced labels [ A, B, C, D], IDs [362,425,356,422]; last active token, first maximum, record ties. Assert manifests, tokenizer and registered readout buffer separately.'})
protocol={
 'id':'P134-SF-ROLE-SCOPE-LEXICAL-CONTRAST-PLAN','date':'2026-11-25','status':'PLAN_ONLY',
 'objective':'Separate short role-scope instruction and actor/object/overt-owner-presence contrasts, using frozen SF and the same existing N weights.',
 'authorization_current':{'plan':True,'working_dataset':False,'runner':False,'native_execution':False,'model_inference':False,'training':False},
 'model':oldprotocol['model'],'frozen':oldprotocol['frozen'],
 'arms':{a:{'instruction':heads[a],'standalone_instruction_tokens':headlens[a],'body':'Exact SF body; replace ONLY the first instruction line.',
 'purpose':{'SF':'Unchanged P133-R1 SF reference.','K':'Single predeclared short role-conditioned absence candidate.','U':'Length/position control retaining unscoped absence plus generic task reminder; not semantically inert.'}[a]} for a in heads},
 'instruction_control':{'K_U_same_length':True,'delta_to_SF':11,'selection':'Tokenizer length only; no model output.',
 'interpretation':'K-SF total operational change; U-SF this reminder/length change; K-U equal-length contrast, not pure semantic causality.'},
 'factorial':{'actor':actors,'object':objects,'overt_owner':presence,'verb':'sil / sildi','word_order_blocks':orders,'question_role':roles,'constant_overt_owner':'memur / memurun','inflection':inflected,
 'full_context_distractors':['[C1] Öğrencinin kitabını doktor okudu.','[C2] Doktorun bardağını öğrenci aldı.'],
 'target_source_id':'C3, reference metadata only; NEVER pass as computed route.',
 'raw_contexts':16,'semantic_cells':8,'semantic_questions':32,'option_rotations':rotations,'diagnostic_rows':128,'diagnostic_categories':dict(categories),
 'row_order':['actor:ressam,yazar','object:resim,tahta','owner:present,absent','word_order:VSO,SVO','role:subject,owner','rotation:0,1,2,3'],
 'matching':'Change one actor/object/presence factor; keep remaining factors, word order, role and option rotation fixed. Every arm sees every cell.',
 'confounds':'Token/morphology/length/span changes accompany lexical swaps; presence changes genitive, object inflection and subject question. Controlled text contrasts, not pure latent semantics. Two orders and four rotations are blocks, not independent families.',
 'permutations':'Four cyclic rotations are balancing blocks; no all-24 search or new C-ID axis. Old A/B counterparts remain in regression.'},
 'regression':{'source':str(R1),'selection':'All 288 unchanged P133 rows; ordered IDs in secim-listesi.json.','stress':160,'controls':128,'families':36,'categories':reg_counts,
 'archive_N':'Secondary archived comparison on 288 only; no new N input arm or diagnostic N reference claim.',
 'D':'Frozen deterministic diagnostic, keep correct/wrong/abstain; no answer injection or choice masks.'},
 'field_contract':oldprotocol['field_contract'],'crop_contract':oldprotocol['crop_contract'],
 'input_separation':'Frozen P132 query/route/field on full public context before reference or option mapping. Original candidate sets, C IDs and local offsets preserved. P133 valid_source gates cropping. Unknown is not absence; never force generator C3.',
 'metrics':{'instruction_pairs':['K-SF','U-SF','K-U'],
 'per_row':['correctness','predicted text/letter','all four logits/probabilities','gold-minus-Belirtilmedi margin for subject/owner-present','gold-minus-best-wrong margin','length/body/source/mask/position hashes','query/route/field/fallback','ties'],
 'slices':['diagnostic and regression separately','stress and controls','subject with owner present/absent','owner-present and owner-absent','each actor x object x owner x role cell','both word orders','each rotation','four SF errors, nine T owner losses, S control loss, ambiguous routes'],
 'factor_edges':'Within each arm and matched other factors: fixed/broken/unchanged for yazar-ressam, tahta-resim, owner-present minus owner-absent. Compare answer texts; owner gold changes across presence.',
 'lexical_interaction':'In subject/owner-absent: [accuracy(yazar,resim)-accuracy(ressam,resim)]-[accuracy(yazar,tahta)-accuracy(ressam,tahta)], balanced over orders/rotations. Repeat for owner-present subjects. Show each arm and K-SF/K-U change of these gaps.',
 'absence_interaction':'For each actor/object/role, arm gain in owner-absent minus arm gain in owner-present; disclose cell counts and exact pairs.',
 'regression_uncertainty':{'method':'paired family bootstrap; all family rows together; cohort x original-source strata; descriptive seen-family variability only','replicates':10000,'seed':13420261125,'interval':'2.5/97.5 percentiles; no population-generalization claim'},
 'diagnostic_uncertainty':'No IID binomial interval/p-value over 128 repeats. Show 8 cells, 2 word-order blocks, all 32 semantic questions.'},
 'decision':{'technical':'All source/format/readout/sentinel/archive checks pass; preserve partial artifacts on failure, no automatic rerun.',
 'candidate_to_further_regression':'K fixes >=1 of four old SF errors, breaks none of 284 SF-correct regression rows, and introduces no SF-to-K loss on either new diagnostic owner category. Also disclose diagnostic subject losses; no pooled hidden tradeoff.',
 'scope_evidence':'Support for role-scope hypothesis only if K beats U in predeclared 32 subject/owner-absent diagnostic rows, with exact cells/old-four behavior disclosed. Equal/better U does not isolate scope.',
 'limits':'Next-step signal, not production acceptance, 90% quota or proof. Do not switch to U or tune K after outputs. No automatic next experiment.',
 'later':'Freeze one candidate, separately requested full 768 P132 regression, then overlap-audited unseen families. Training is separate.'},
 'runtime':runtime,
 'planned_budget':{'diagnostic_main_calls':384,'regression_main_calls':864,'main_calls':1248,'sentinel_calls':96,'sentinel_pairs':48,'total_model_calls':1344,'training_steps':0,'new_checkpoints':0,'automatic_repeats':0,
 'native_preparation':'Not executed/authorized now. Later first reuse verified frozen caches; enumerate missing lookups before native execution. No P21 changes.'},
 'future_preparation_checks':[
 '128 balanced factorial rows; paired edges, role/presence/letter balance; no gold or generator metadata in rendering.',
 '288 public/reference/source/choice records unchanged; exact ID order, 16 fixed DEV sentinels and watchlists.',
 'Frozen P132 parser/router/field and P133-R1 SF body; derive new evidence from native candidates, not gold fields.',
 'Canonical keys/G0 ambiguity retained; SOURCE_FIELD, EXPLICIT_ABSENCE, ANALYSIS_UNKNOWN distinct; invalid source/route retains full context and row.',
 'Only first line differs; body hashes equal; K/U full token counts equal; all prompts <=512 before model load.',
 'Label IDs [362,425,356,422], actual buffer, active-EOS mask, right padding/last-active readout checked by CPU fixtures; existing contracts carried forward.',
 'Measure full context/question/target clause/complete prompt overlap with P129/P131 train-DEV/P132/P133. Flag duplicates; do not count independent; exact input repeats must agree.',
 'Preparation cannot infer or train; no train command. Mutable preflight output excluded from immutable input hashes.',
 'Freeze source/data/instruction/code/readout/shape/runtime identities before later explicit inference; new run directory.'
 ],
 'limitations':['Known-error-derived agent synthetic diagnostic, not independent evaluation/human gold; closed TEST untouched.',
 'Four SF failures are two families; 128 repeats are not independent semantic examples.',
 'One owner, verb, fixed C3 and two lexical pairs cannot establish broad role reasoning/internal mechanism.',
 'Equal-length U controls body position/padding; generic reminder has semantics and token identities differ.',
 'Inspected N training had no ressam-resim-sil; base-model pretraining coverage is unknown.'],
 'executed_now':{'source_hash_check':True,'CPU_tokenizer_only':True,'working_dataset_generated':False,'runner_prepared':False,'new_model_calls':0,'new_native_calls':0,'training_steps':0,'new_checkpoints':0}
}
assert 128*3==384 and 288*3==864 and (128+288)*3+16*3*2==1344
protocol['crop_contract']=json.loads(json.dumps(oldprotocol['crop_contract']))
protocol['crop_contract']['keep']=[v for v in protocol['crop_contract']['keep'] if v!='old_instruction']+['arm_instruction_fixed_by_protocol; SF uses old instruction exactly']
write('protocol.json',protocol)
sections=[]
def add(title,text): sections.append((title,text.strip()))
add('1. Karar ve sınır', '''Bu klasör yalnız P134 planı, sekiz tasarım hücresi, eski soru kimlikleri ve CPU kontrollerini içerir. Çalışan 128 soruluk veri seti, eşleyici paketi veya BASLAT.cmd hazırlanmadı. Yeni model/native çağrısı, eğitim adımı ve checkpoint: 0.
P21, 345.127 ID, A1/A2/A3, sözlük/ekler/BPE, P132 eşleyici, SF gövdesi ve mevcut N ağırlıkları sabittir. İleride aynı N modeli üç girdi koşulunda okunacak; üç ayrı model eğitilmeyecek.''')
add('2. Dayanak ve hipotez', '''P133-R1 SF: 284/288; sahip-var 72/72, sahip-yok 72/72, özne 140/144. Kalan dört hata iki ailenin A/B karşıtıdır. Hepsinde “Resmi kim sildi?” sorusuna ressam yerine Belirtilmedi gelir; doğru olay/özne ve VAR alanı girdidedir. Aynı ailelerdeki diğer 12 soru doğrudur.
İncelenen N eğitiminde ressam–resim–sil birleşimi yoktur; temel modelin önceki eğitimi hakkında bu sonuç çıkarılamaz. Hipotez, rol kapsamı ile sözcük birleşiminin etkileşimidir; iç mekanizma kanıtlanmış değildir. Eski uzun yönergenin sahip-yok kayıpları nedeniyle tek kısa aday seçildi. Sonuç gördükten sonra yönerge araması yapılmayacak.''')
add('3. Üç koşul: yalnız ilk satır değişir', '\n\n'.join(a+' — '+heads[a]+'\nTek başına yönerge: '+str(headlens[a])+' token.' for a in heads)+'''

SF donmuş referanstır. K kısa rol/olay kapsamı adayıdır. U, SF'nin kapsamlandırılmamış yokluk cümlesini koruyan ve “Verilen bilgileri dikkate al.” eklenmiş uzunluk kontrolüdür.
K−SF toplam uygulama farkını; U−SF bu ekleme/uzunluk farkını; K−U aynı uzunluktaki iki yönergenin farkını ölçer. U anlamsız plasebo değildir; yalnız uzunluk eşitliğiyle saf anlam nedenselliği iddia edilmeyecek. Seçim yalnız tokenizer uzunluğuna dayanır; model çıktısı kullanılmadı.
Ham olay, olay kanıtı, rol/olay izi, alan satırı, açık sahip yokluğu, soru ve şıklar üç kolda aynıdır. Her soruya aynı K satırı uygulanır; doğru role bakarak dışarıdan yönerge seçilmez.''')
add('4. Karşıt tasarım: 128 tanı kaydı', '''ressam/yazar × resim/tahta × sahip-var/yok = 8 anlamsal hücre.
Her hücre: 2 sözcük dizilişi × 2 soru rolü × 4 şık döndürmesi = 16 kayıt.
Toplam: 16 kaynak bağlam, 32 anlamsal soru, 128 şıklı tanı kaydı. Özne 64 (sahip-var 32, sahip-yok 32); sahip-var sorusu 32; sahip-yok sorusu 32.
Fiil sildi; açık sahip memur/memurun. Dizilişler “Sildi {özne} {nesne öbeği}.” ve “{Özne} sildi {nesne öbeği}.” Resim: resmi / memurun resmini. Tahta: tahtayı / memurun tahtasını.
Özne soruları “Resmi kim sildi?” / “Memurun resmini kim sildi?” ve tahta karşıtlarıdır. Sahip sorusu var/yokta aynı: “Ressam kimin resmini sildi?” ve kişi/nesne karşıtları. Beklenen özne ressam/yazar; açık sahip varsa memur, yoksa Belirtilmedi.
Sabit şık kümesi [ressam, yazar, memur, Belirtilmedi], dört sola döndürme. Her anlamsal soru bloğunda doğru cevap A/B/C/D'de birer kez bulunur. 24 permütasyon taraması veya yeni C-kimliği ekseni yoktur.
Diziliş ve döndürmeler bağımsız aile değildir. Sözcük değişimi token, aralık, uzunluk ve morfolojiyi; sahiplik karşıtı tamlayan, nesne çekimi ve özne sorusunu değiştirir. Bunlar kontrollü metin karşıtları olarak raporlanır.''')
add('5. Olay–alan sınırı ve açık yokluk', '''Tam kamu girdisi:
[C1] Öğrencinin kitabını doktor okudu.
[C2] Doktorun bardağını öğrenci aldı.
[C3] Matrisin hedef cümlesi.
İlk iki olay sabittir. Ayrı fiil/nesneler bu küçük tanıda eşleme belirsizliğini azaltır; zor olay eşlemesi başarımı iddiası yoktur.
Donmuş P132 çözücü üç olay üzerinden önce soru/olay/alanı hesaplar. Üretecin C3 bilgisi eşleyiciye verilmez. P133 valid_source sağlanırsa SF görünümü hesaplanan olayı tutar; ham C kimliği ve yerel karakter aralıkları korunur. Kaynak veya eşleşme doğrulanamazsa eski tam-bağlam geri dönüşü korunur; örnek atılmaz, olay zorlanmaz.
Özne VAR iken aynı olayın sahibi açıkça belirtilmemiş olabilir. Sahip-yok kanıtı özne sorusunda da silinmez. EXPLICIT_ABSENCE, ANALYSIS_UNKNOWN ve çoklu G0 kimliği birbirine çevrilmez. D yalnız tanıdır; cevabı modele yazılmaz, şıklar maskelenmez. Henüz yeni native kanıt çıkarılmadı.''')
add('6. Regresyon ve gelecek çalışma bütçesi', '''Eski 288 soru aynen korunur: 160 stres + 128 kontrol, 36 aile; sahip-var 72, sahip-yok 72, özne 144. Kimlik/sıra secim-listesi.json içindedir. Yeni 128 ile eski 288 ayrı raporlanır; tek bir bağımsız başarı yüzdesi üretilmez.
Özel izleme: dört SF hatası, T'nin dokuz sahip-var kaybı, S'nin assessment:F028:present:A:owner kaybı, tüm sahip-yok örnekleri ve belirsiz eşleşmeler. Arşiv N sonuçları yalnız eski 288'de ikincil karşılaştırmadır; yeni N girdi kolu yoktur.
İleride çalıştırılırsa: 128×3=384 tanı + 288×3=864 regresyon = 1.248 ana çağrı. Başta/sonda aynı 16 DEV sorusu ×3 = 96 sentinel çağrısı (48 çift). Kesin toplam 1.344. Eğitim, yeni checkpoint ve otomatik tekrar 0. Şimdi yapılan model çağrısı 0.''')
add('7. Dolgu ve son seçenek okuması', '''P133-R1 sözleşmesi: [1,512], sağ dolgu, pad 151643, gerçek aktif token maskesi (aktif EOS korunur), position_ids=(mask.cumsum−1).clamp_min(0), son aktif konum. BF16 taban/FP32 N LoRA, eval/inference_mode, SDPA, TF32 kapalı, CPU 4/inter-op 2. Paket sürümleri protocol.json içindedir.
Etiketler baştaki boşlukla “ A”, “ B”, “ C”, “ D”; ID [362,425,356,422]. İlk geçersiz P133 denemesindeki [32,33,34,35] hatasına karşı tokenizer/manifeste ek olarak gerçek readout buffer ayrı doğrulanır.
Sıra: başlangıç sentinelleri; önce 288 regresyon; sonra aktör, nesne, sahiplik, diziliş, rol, döndürme sırasında 128 tanı; bitiş sentinelleri. Her kayıtta SF,K,U. SF'nin 288 arşiv çıktısı ve 48 başlangıç/bitiş çifti cevap/logit/olasılık/şekil bakımından tam eşit olmalı. SF sentinelleri eski arşivle de karşılaştırılır.
1.248 ana ve 48 farklı sentinel promptu model yüklenmeden ≤512 olmalı; her eşlenmiş K/U girdisinin uzunluğu aynı olmalı. Kesme, satır atma veya genişletme yoktur. Teknik sapmada kısmi kayıt korunur; başarı iddiası veya otomatik tekrar yapılmaz.''')
add('8. Ayrı ölçümler ve karar', '''K−SF, U−SF, K−U için düzelen/bozulan/değişmeyen kimlikler, cevap metni/harfi, dört logit/olasılık ve doğru-cevap marjları raporlanır. Özne/sahip-var için Belirtilmedi'ye karşı marj ayrıca izlenir; olasılık kalibre güven sayılmaz.
Her kol içinde tek-faktör eşleri: yazar−ressam, tahta−resim, sahip-var−yok. Diğer faktörler, rol, diziliş ve döndürme sabitlenir. Sahip sorusunun var/yok karşıtı doğru cevabı değiştirir; aynı harfte kalmak tek başına başarı değildir.
Özne/sahip-yok sözlüksel etkileşimi: [yazar-resim doğruluğu − ressam-resim doğruluğu] − [yazar-tahta doğruluğu − ressam-tahta doğruluğu]. Sahip-var özne diliminde de hesaplanır. Bu farkların K−SF/K−U değişimi yönerge×sözcük birleşimini ölçer. Ayrıca her kişi/nesne/rol için yönerge kazancının sahip-yok ile sahip-var arasındaki farkı çıkarılır. Hücre sayıları, dizilişler ve döndürmeler görünür kalır.
Regresyonda eşli aile bootstrap (10.000, seed 13420261125; stres/kontrol × eski/yeni kaynak tabakaları) yalnız görülmüş aile değişkenliğidir. Tanının 128 tekrarına bağımsız Bernoulli güven aralığı/p-değeri uygulanmaz.
Geniş regresyona adaylık sinyali: teknik kontroller geçer; K eski dört hatadan en az birini düzeltir; SF'nin doğru bildiği 284 regresyon sorusunu bozmaz; yeni tanıda iki sahip kategorisinde SF'ye göre yeni hata üretmez. Yeni özne kayıpları da açıkça gösterilir. Bu üretime kabul veya %90 kotası değildir.
Kapsam hipotezine destek için ayrıca K, önceden belirlenen 32 özne/sahip-yok tanı kaydında U'dan iyi olmalıdır; hücreler ve eski dört sonuç birlikte sunulur. U eşit/iyiyse düzelme rol kapsamına mal edilmez. U otomatik aday olmaz; çıktıdan sonra metin seçilmez.''')
add('9. Sonraki hazırlık ve yol haritası', '''İstenirse ayrı klasörde veri/çalıştırma paketi hazırlanır. Kanıtlar donmuş adaylardan türetilir; doğrulanmış önbellek kullanılır, eksik native sorgular önceden listelenir. Bu planda native çalıştırılmadı. Gerçek yeni 128 promptun eşleme/aralık/uzunluk kontrolü henüz yapılmış sayılmaz.
Hazırlıkta kamu girdi–referans ayrımı, sekiz hücre dengesi, tek-faktör eşleri, harfler, rol/olay/alan, belirsiz kaynak geri dönüşü, başlık dışı gövde eşitliği, readout/maske/arşiv sözleşmeleri doğrulanır. READY girdileri değişmez olmalı; çalışma sırasında yazılan preflight sonucu değişmez girdi hash'i olarak kilitlenmemeli.
P129/P131 eğitim-DEV/P132/P133 ile bağlam/soru/hedef cümle/prompt örtüşmesi ölçülür. Örtüşenler etiketlenir; bağımsız başarı sayılmaz. Buradaki örnekler bilinen hatadan türetilmiş ajan taslağıdır; kapalı TEST açılmaz.
Paket kontrolünden sonra ayrıca istenirse yalnız 1.344 çağrılık pilot çalıştırılır. Yararlı aday dondurulursa ayrı aşamada P132'nin 768 görülmüş sorusunda regresyon; ardından tasarımda kullanılmamış, örtüşmesi denetlenmiş yeni ailelerde bağımsız doğrulama gelir. Bunlar bu bütçede değildir ve otomatik başlamaz. Eğitim ayrı istek/protokol konusudur.''')
add('10. Bu planın gerçekleşmiş kontrolleri', f'''P21 kilidindeki {len(p21pins)} dosya ve {len(pins)} dış kaynak pini başta/sonda doğrulanır. P133-R1 geçerli çağrı sayısı 1.600; ilk geçersiz deneme dahil tarihsel P133 sayısı 1.681 olarak kalır.
CPU tokenizer ile mevcut 288 ana +16 sentinel SF girdisinin arşiv tokenları, üç başlıkta gövde eşitliği, K/U tam girdi uzunluğu ve 512 sınırı denetlendi. Başlıklar SF=43, K=U=54 token; mevcut örneklerde K/U, SF'den 11 token uzun. Yeni matrisin henüz üretilmemiş promptları kontrol edilmiş sayılmaz.
128 faktör/rol/diziliş/rotasyon tanımı, 64/32/32 kategori dengesi, A/B/C/D başına 32 doğru harf, 416 ana soru ve 1.344 gelecek çağrı aritmetiği doğrulandı. Çalışan veri seti/model çalıştırıcısı yoktur.''')
title='P134 — SF referanslı kısa rol-kapsam ve sözcük karşıtları pilot planı'
text=title+'\n25 Kasım 2026 · YALNIZ PLAN\n\n'+'\n\n'.join(t+'\n'+s for t,s in sections)+'\n\nSekiz tasarım hücresi (her biri 16 planlı kayıt):\n'
for c in semantic_cells:text+=f"{c['actor']} × {c['object']} × {c['owner_presence']}: {c['VSO_example']} / {c['SVO_example']} | özne={c['subject_expected']}, sahip={c['owner_expected']}\n"
(BASE/'DENEY-PLANI.txt').write_text(text,encoding='utf-8')
cards=''.join('<section><h2>'+html.escape(t)+'</h2>'+''.join('<p>'+html.escape(p).replace('\n','<br>')+'</p>' for p in s.split('\n\n'))+'</section>' for t,s in sections)
table='<table><tr><th>Özne</th><th>Nesne</th><th>Sahip</th><th>VSO / SVO</th><th>Beklenen özne / sahip</th></tr>'+''.join('<tr><td>'+html.escape(c['actor'])+'</td><td>'+html.escape(c['object'])+'</td><td>'+('var' if c['owner_presence']=='present' else 'yok')+'</td><td>'+html.escape(c['VSO_example'])+'<br>'+html.escape(c['SVO_example'])+'</td><td>'+html.escape(c['subject_expected']+' / '+c['owner_expected'])+'</td></tr>' for c in semantic_cells)+'</table>'
page='<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title><style>body{font:16px/1.65 system-ui,sans-serif;color:#182b3b;background:#f2f5f7;margin:0}main{max-width:1120px;margin:30px auto;padding:26px;background:white;border-radius:12px}h1{font-size:28px;line-height:1.3}h2{font-size:21px;margin-top:32px;border-bottom:1px solid #ccd7df}table{border-collapse:collapse;width:100%;font-size:14px}td,th{border:1px solid #ccd7df;padding:9px;text-align:left;vertical-align:top}th{background:#e8eff4}.badge{padding:14px;background:#e8f5ed;border-left:5px solid #32845b}@media print{body{background:white}main{margin:0;padding:0}tr{break-inside:avoid}}</style><main><h1>'+html.escape(title)+'</h1><p class="badge">25 Kasım 2026 · Yalnız plan · SF/K/U · 128 tanı + 288 regresyon · Şimdi model/native/eğitim: 0</p>'+cards+'<h2>Sekiz tasarım hücresi</h2>'+table+'<p>Kaynaklar: P133-R1 sonuçları ve P133-HATA-INCELEMESI-20261125. Tam protokol: protocol.json.</p></main></html>'
(BASE/'DENEY-PLANI.html').write_text(page,encoding='utf-8')
(BASE/'DURUM.txt').write_text('PLAN_ONLY\nP134 planı; çalışma veri seti/runner yok. Model/native=0; eğitim=0; checkpoint=0.\nP21 ve eski kaynaklar değişmedi. Sonraki aşama yalnız talep edilirse veri/kod hazırlığıdır.\n',encoding='utf-8')
verify(pins);verify(p21pins)
assert read(R1/'results/technical.json')['calls']==1600
assert not {'torch','transformers','peft'} & set(sys.modules)
checks={'status':'PASS','at':now(),'source_pins_before_after':len(pins),'P21_files_before_after':len(p21pins),'source_drift':[],
 'instruction_tokens':headlens,'existing_prompt_CPU_rows':304,'existing_prompt_lengths':cpu_tokens['full_prompt_lengths'],
 'diagnostic_descriptors':128,'semantic_cells':8,'semantic_question_blocks':32,'planned_categories':dict(categories),'correct_letters_each':32,
 'regression_ids':288,'sentinel_ids':16,'planned_main_questions':416,'planned_model_calls':1344,
 'new_model_calls':0,'new_native_calls':0,'training_steps':0,'new_checkpoints':0,'working_dataset_generated':False,'runner_prepared':False,
 'future_new_prompt_checks':'NOT_RUN_NOT_GENERATED','no_model_modules_imported':True}
write('PLAN-KONTROL.json',checks)
files={p.name:sha(p) for p in sorted(BASE.iterdir()) if p.is_file() and p.name!='plan-makbuzu.json'}
write('plan-makbuzu.json',{'status':'PLAN_COMPLETE','at':now(),'files_sha256':files,'source_pin_count':len(pins),'P21_file_count':len(p21pins),'new_model_calls':0,'new_native_calls':0,'training_steps':0,'new_checkpoints':0})
print(json.dumps(checks,ensure_ascii=False))

