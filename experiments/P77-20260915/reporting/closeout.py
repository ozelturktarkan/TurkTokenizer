import sys,json
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p77_support import *
from p60_support import corpus,reference_rows
p=verify_protocol();old=verify_old();build=read(BASE/"data/build.json")
b=read(BASE/"results/basics-v1.json");pilot=read(BASE/"results/pilot-v1.json");r=read(BASE/"results/regression-v1.json");warm=read(BASE/"results/warm-stress-v1.json")
profile=read(BASE/"results/development-profile.json")
assert profile["script_sha256"]==sha(BASE/"reporting/profile_verifier.py")
assert all(x["status"]=="PASS" for x in [b,pilot,r,warm,profile])
bc=b["counts"]
assert bc["initial_all_lexemes"]==118668 and bc["initial_synthetic"]==352 and bc["class_matrix"]==2040
assert bc["surface_cross_product"]==477520 and bc["active_rows"]==742 and bc["active_row_mids"]==752
assert bc["licensed_and_control_steps"]==318 and bc["viable_next_classes"]==477 and bc["phonetic_controls"]==4112 and bc["prefix_controls"]==31080
assert set(bc["rule_traces"])=={"udR0001","uyR0001","hdR0001","zaR0001","PRONOMINAL_PLURAL_STEM","diR0001","unR0004","uzR0001"}
assert build["compound_ids"]==1580 and build["license_pairs"]==159 and build["compiled_flags"]==3
assert len(pilot["cases"])==12 and warm["cycles"]==3 and warm["stress_plan_calls"]==69 and len(warm["rows"])==69
wr=read(BASE/"warm-stress-run-v1.json")
assert wr["script_sha256"]==sha(BASE/"scripts/warm_stress.py")
assert wr["protocol_sha256"]==sha(BASE/"protocol-v1.json") and wr["binary_sha256"]==sha(BASE/"bin/a1_surface_v1.exe")
for name,h in wr["input_sources_sha256"].items():assert sha(BASE/name)==h
assert r["documents"]==2084 and r["candidate_calls"]==67594 and r["all_outputs_exact"]
calls=r["memory"]["calls"];ctr=r["counters"]
assert calls["rank_vectors"]==193977 and calls["rank_encodable"]==202952
assert calls["plan"]==calls["boundary"]==2084 and calls["encode_path"]==50574 and calls["bpe"]==95772 and calls["decode"]==4168
assert ctr["a2_feature_values"]==3263952 and ctr["a2_logits"]==61584
for result in [pilot,r,warm]:
 count=result["counters"];native=result["memory"]["calls"]
 assert native["lex_seeds"]==count["a1_seed_queries"]>0
 assert count["raw_analysis_checks"]>=count["a1_seed_queries"]
 assert native["initial"]==count["initial_states"]>0
 assert native["surface_steps"]==count["surface_steps"]==count["prefix_true"]+count["prefix_false"]>0
 assert count["replay_surface_steps"]>0 and count["raw_visited_nodes"]>0 and count["next_class_lists"]>0
for result in [b,pilot,r,warm,profile]:
 assert result["memory"]["returncode"]==0 and result["memory"]["stderr"]==""
 cs=result["memory"]["cache_stats"]
 assert cs["entries"]<=128 and cs["retained_bytes"]<=65536 and cs["peak_retained_bytes"]<=65536
rows=[json.loads(line) for line in (BASE/"results/regression-v1.jsonl").read_text(encoding="utf8").splitlines()]
expected=reference_rows();docs=corpus()
assert [d["id"] for d in docs]==[row["id"] for row in rows]
for row in rows:
 e=expected[row["id"]]
 assert row["result_sha256"]==e["result_sha256"] and row["candidate_scores_sha256"]==e["candidate_scores_sha256"] and row["occurrences"]==e["occurrences"]
 assert row["ids_equal"] and row["utf8_equal"]
assert rows[-1]["native_calls"]==calls and sum(q["occurrences"] for q in rows)==67594
assert [q["documents"] for q in r["checkpoints"]]==[*range(100,2001,100),2084]
assert sha(BASE/"bin/a1_surface_v1.exe")==read(BASE/"binary-v1.json")["sha256"]
for name,h in build["source_sha256"].items():assert sha(SOURCE/name)==h
for name in p["inherited_modules_unchanged"]:assert (BASE/"src"/name).read_bytes()==(P76/"src-v2"/name).read_bytes()
assert sha(Path("C:/Windows/System32/ucrtbase.dll"))==p["ucrt_sha256"]
assert sha(Path(sys.base_prefix)/"python311.dll")==p["python_math_sha256"]
next_map=read(BASE/"reporting/next-a1-slice-complete.json")
for name,h in next_map["sources_sha256"].items():assert sha(SOURCE/name)==h
assert sha(P75/"data/a1-remaining-inventory.json")==next_map["prior_inventory_sha256"]
mem=r["memory"];end=mem["final"];peak=max(x["memory"]["final"]["peak_rss_bytes"] for x in [b,pilot,r,warm,profile])/2**20
summary=dict(stage="P77",selected_revision="v1",status="A1_SURFACE_HELPERS_AND_INTEGRATED_EQUIVALENCE_PASS",full_tokenizer_under_10_mib_achieved=False,
 helper_test_counts=bc,regression_documents=2084,candidate_calls=67594,native_candidate_vectors=193977,score_values_compared=581931,
 a2_feature_values_compared=3263952,a2_logits_compared=61584,native_calls=calls,regression_counters=ctr,
 native_loaded_rss_mib=mem["loaded"]["rss_bytes"]/2**20,native_final_rss_mib=end["rss_bytes"]/2**20,
 native_regression_peak_rss_mib=end["peak_rss_bytes"]/2**20,native_final_private_mib=end["private_bytes"]/2**20,
 native_all_phases_peak_rss_mib=peak,native_component_all_phases_under_10_mib=peak<10,
 warm_stress_cycles=3,warm_stress_plan_calls=69,warm_stress_peak_rss_mib=warm["memory"]["final"]["peak_rss_bytes"]/2**20,
 new_surface_disk_bytes=build["native_data_bytes"],shared_lexicon_disk_bytes=read(P76/"data/build.json")["native_image_bytes"],a3_weights_bytes=4194304,
 latest_full_tokenizer_p70_final_rss_mib=read(P70/"summary.json")["long_stream_final_rss_mib"],
 inherited_modules_unchanged=p["inherited_modules_unchanged"],a1_contract_id=p["a1_contract_id"],a2_model_sha256=p["a2_model_sha256"],a3_manifest_sha256=p["a3_manifest_sha256"],
 protected_files=old,scope=p["scope"],
 outside_native=["A1 full Node storage and morphotactic transitions/context/check_record rules","DFS and early input handling","Candidate projection and typed replay loops","JSON preferences/name provenance objects, result assembly and production API","Python reference verifier"],
 no_working_set_trim=True,closed_test_used=False,new_accuracy_claim=False,model_changed=False,stable_selection_changed=False,
 production_loader=False,speed_benchmark_performed=False,all_experiment_files_on_v=True)
write(BASE/"summary.json",summary)
report=f"""# P77 — A1 başlangıç ve yüzey kuralları

**Başlangıç durumu, sıralı ek sınıfları, kök/yüzey dönüşümü ve önek uygunluğu Rust sürecine taşındı. Tam tokenizer için 10 MiB altı hedefi hâlâ açık.**

P77, P76'nın native sözlük/A3/A2/codec/ham metin bileşenlerine dört A1 yardımcı zincirini ekler: _initial, _classes, _changed_stem ve _prefix_ok. Bütün etkili üst sınıf uygulamalarının sırası korunur. Native seed_variants artık önek istisnalarında da kullanılır. Türkçe fonetik/circumflex, son ünlü ve dört yönlü ünlü uyumu yardımcıları da Rust'tadır.

## Davranış eşitliği

- Bütün **118.668 tam sözlük değeri** için başlangıç Node'u ve ek sınıf sırası eşit. Ek 352 sentetik başlangıç/özellik önceliği ve 2.040 sınıf birleşimi geçti.
- Donmuş **742 etkin kayıt / 752 kayıt-morfem çifti**, 127 kök/özellik seçeneği ve beş durum biçimiyle **477.520 yüzey kontrolü** geçti. Çapraz çarpım yardımcı fonksiyon dallarını sınar; her birleşimin dilbilgisel bir yol olduğu iddia edilmez.
- 159 mevcut tam sözcüksel izin ve olumsuz kontrollerle **318 adım**, kabul edilen 477 sonraki sınıf listesi eşit. Yeni izin eklenmedi.
- **31.080 önek kontrolü**, **4.112 fonetik/Unicode bağlamı** eşit. Ses düşmesi, daralma, küçültme kökleri, ben/sen, o/bu/şu, de/ye, yumuşama ve ikizleşmenin sekiz iz türü sınandı.
- **12 pilot**, ardından mevcut **2.084 geliştirme/regresyon metni / 67.594 aday çağrısı** geçti. Bütün tam sonuç/aday/puan/karar özetleri P59 referansıyla eşleşti; token ID'leri ve UTF-8 geri dönüşü aynı.
- **193.977 adayın 581.931 puanı**, **3.263.952 A2 ara özelliği**, **61.584 logit** eşit.
- Gerçek A1 arama/replay yolunda **{ctr['surface_steps']:,} native yüzey adımı**, **{ctr['initial_states']:,} başlangıç**, **{ctr['next_class_lists']:,} sonraki sınıf listesi** kullanıldı.
- Ek olarak **{ctr['raw_analysis_checks']:,} tam ham analiz**, bağımsız özgün Python/P66 çağrısıyla karşılaştırıldı. **{ctr['raw_visited_nodes']:,} ziyaret edilen durum**, arama tamamlanma bayrakları ve **{ctr['raw_budget_stops']:,} bütçe durması** dahil tüm ham sonuç eşitti.
- Aynı native süreçte birleştirilmiş 12 pilot çalıştırıldıktan sonra **3 tur / 69 yoğun metin planı** geçti. Ham plan, segmentasyon, korunmuş aralıklar ve ortografik sınırlar eşit.

Bunlar mevcut regresyonun davranış eşitliği kontrolleridir. Kapalı TEST açılmadı; yeni bağımsız morfoloji doğruluğu ölçümü veya daha yüksek doğruluk iddiası yok.

## Bellek

| Ölçüm | MiB |
|---|---:|
| Native süreç yükleme RSS | {summary['native_loaded_rss_mib']:.3f} |
| Tam regresyon sonunda native RSS | {summary['native_final_rss_mib']:.3f} |
| Tam regresyon native tepe RSS | {summary['native_regression_peak_rss_mib']:.3f} |
| Son native özel bellek | {summary['native_final_private_mib']:.3f} |
| Bütün P77 kontrollerindeki en yüksek native tepe RSS | {peak:.3f} |
| Birleşik yoğun plan kontrolü tepe RSS | {summary['warm_stress_peak_rss_mib']:.3f} |
| Son tam tokenizer ölçümü — P70 uzun akış sonu | {summary['latest_full_tokenizer_p70_final_rss_mib']:.3f} |

Özgün A3'ün bütün **4 MiB ağırlıkları**, önceki bileşenler ve P77 kuralları aynı native sürece dahildir. P76'nın {summary['shared_lexicon_disk_bytes']:,} bayt sözlük dosyaları salt okunur paylaşılır; kopyalanmaz. Yeni 1.580 birleşik kök ID'si, 159 izin ve bayrak dosyaları toplam **{build['native_data_bytes']:,} bayttır**. Ofsetler ve tablolardaki değerler gerektiğinde dosyadan okunur.

Çalışma kümesi zorla boşaltılmadı. İşletim sisteminin dosya önbelleği süreç RSS'ine dahil değildir. Ölçümler bu sonlu girdilerde gözlenmiştir; sınırsız metin için sabit bellek garantisi değildir. Hız karşılaştırması yapılmadı. Ayrı doğrulama süreçlerinin birlikte çalışması nedeniyle süreler performans kıyası olarak kullanılmamalıdır. Tek mevcut metindeki cProfile kaydı yalnız doğrulama maliyetinin incelenmesidir; o sürecin tepe belleği de bütün P77 kontrolleri üst sınırına dahildir.

**Rust sürecinin ölçümü, toplam tokenizer belleği değildir.** Tam Node nesneleri, geçiş/bağlam kuralları, DFS, projeksiyon, typed replay döngüsü, bazı JSON/sonuç nesneleri ve üretim yükleyicisi Python'a bağlıdır. Python ve doğrulama sürecinin belleği yukarıdaki native RSS'e dahil değildir. 228,734 MiB'den 10 MiB altına inen tam motor sonucu henüz yoktur; son tam motor P70 ölçümüdür.

## Bağlantı ve kalan iş

Doğrulama köprüsü özgün DFS/replay fonksiyonlarının özel AST kopyalarını kullanır. Native başlangıç ve yüzey çıktıları gerçek aramada kullanılır. Sınıf/kayıt/morfem sırası ve yığına ekleme sırası korunur. Her durum için en fazla 32 saf geçiş seçeneği önceden hesaplanıp tek native sorguda işlenir; uygun önekler için sonraki sınıflar birlikte döner. Kaynak kod, kurallar, bütçeler ve modeller değişmez. Tam ham analiz karşılaştırması bu çağrı gruplamasının arama sonucunu/ziyaret sayısını değiştirmediğini de sınar.

Geliştirme sırasında replay AST eşleştirmesi, aynı değişken adlarını kullanan son durum döngüsünü de yakalıyordu. Eşleştirme yalnız kök dönüşümü içeren döngüyle sınırlandı; protokol dondurulmadan önce bağlantının kurulup geri alınması doğrulandı. Donmuş V1 temel/pilot/tam regresyon/yoğun plan kontrolleri başarılıdır.

P76'nın main dışındaki **{len(p['inherited_modules_unchanged'])} modülü** bayt düzeyinde korunur. Yeni Rust yüzey modülü ve ana protokol girişi eklenir. Seçili P21 yükleyicisi, model katsayıları, 345.127 ID, aday kapsamı ve sabit kilitler korunmuştur.

Sonraki adım, geçiş/bağlam/son durum denetim zincirlerinin aynı davranışla taşınmasıdır. **{next_map['next_method_bodies']} yöntem gövdesi / {next_map['next_source_lines']} kaynak satırı** reporting/next-a1-slice-complete.json içinde haritalandı. Bu harita uygulama değildir. Ardından DFS, aday projeksiyonu/replay ve bağımsız üretim API'si tamamlanıp tam süreç ölçülmelidir.

## Kanıtlar

protocol-v1.json kaynak/test/veri/derleyici/model kimliklerini, binary-v1.json yürütücüyü sabitler. results dizini tüm sonuçları ve 2.084 satırlık karşılaştırma izini tutar. release-receipt.json kapanış dosyalarını sabitler.

Eski makbuzlar ve **C üzerindeki 323 korunan dosya** doğrulandı; P70 44, P71 15, P72 29, P73 36, P74 42, P75 52, P76 91 ve P69 42 dosya değişmedi. Yeni deney/derleme/veri/geçici/sonuç dosyaları V diskindedir; C'ye yalnız küçük devam notu yazılır. Bitmiş P77 koşularını yeniden çalıştırma.
"""
with (BASE/"P77-NATIVE-YUZEY-RAPORU.md").open("x",encoding="utf8") as f:f.write(report)
note=f"""# P77 — tamamlandı

V1 başlangıç/sınıf/kök dönüşümü/önek uygunluğu ve fonetik yardımcıları Rust'ta.
118668 tam Lexeme başlangıcı,352 sentetik başlangıç,2040 sınıf,477520 yüzey,31080 önek,318 izin/kontrol adımı,4112 fonetik kontrol geçti.
12 pilot,2084 mevcut regresyon metni/67594 aday çağrısı tam sonuç/aday/puan/karar/ID/UTF8 eşitliği geçti.
193977 aday vektörü/581931 skor,3263952 A2 ara özelliği/61584 logit aynı.
{ctr['surface_steps']} native yüzey adımı;{ctr['raw_analysis_checks']} tam ham analiz/{ctr['raw_visited_nodes']} ziyaret durumu/{ctr['raw_budget_stops']} bütçe durması özgün referansla eşit.
Native son RSS {summary['native_final_rss_mib']:.6f};regresyon tepe {summary['native_regression_peak_rss_mib']:.6f};bütün kontroller tepe {peak:.6f} MiB.
Birleşik 69 yoğun ham plan geçti. P76 sözlük dosyaları paylaşılır; yeni surface verisi {build['native_data_bytes']} bayt.
Tam motor hedefi açık. Son tam motor P70 91.05078125/102.5390625 MiB son/tepe.
Python'da tam Node/geçiş/bağlam/check_record/DFS/projeksiyon/replay döngüsü/JSON sonuç/üretim API kalır.
Sonraki kaynak haritası reporting/next-a1-slice-complete.json; geçiş/bağlam/son kontroller sonra DFS/projeksiyon/replay.
P77 özel AST köprüsü her adımı ve bütün ham analizleri karşılaştırır; üretim loaderı değildir.
Kaynak/ID/model/aday kapsamı/ham sınırlar/P21 seçimi sabit. Kapalı TEST/yeni bağımsız doğruluk/hız iddiası yok.
Tüm deneyler V diskinde. Protokol, binary, sonuçlar ve makbuz korunmalı. Koşular bitti, tekrar çalıştırma.
"""
with (BASE/"DEVAM-NOKTASI-P77.md").open("x",encoding="utf8") as f:f.write(note)
assert not list(BASE.rglob("__pycache__")) and not any((BASE/"tmp").iterdir())
paths=sorted(q for q in BASE.rglob("*") if q.is_file() and q.name!="release-receipt.json")
write(BASE/"release-receipt.json",dict(stage="P77",files_sha256={q.relative_to(BASE).as_posix():sha(q) for q in paths},
 prior_receipts=p["prior_receipts"],full_tokenizer_target_achieved=False))
print(json.dumps(summary,ensure_ascii=False,indent=2))