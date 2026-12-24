import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p76_support_v2 import *
from p60_support import corpus,reference_rows
p=verify_protocol();old=verify_old();build=read(BASE/"data/build.json")
b=read(BASE/"results/basics-v2.json");pilot=read(BASE/"results/pilot-v2.json");r=read(BASE/"results/regression-v2.json");warm=read(BASE/"results/warm-stress-v2.json")
assert all(x["status"]=="PASS" for x in [b,pilot,r,warm])
assert sum(build["tables"].values())==421195
for name,count in build["tables"].items():assert b["counts"][name]==count
assert b["counts"]["variants_all_lexemes"]==118668 and b["counts"]["variants_synthetic"]==928
assert b["counts"]["all_seed_keys"]==70148 and b["counts"]["all_quoted_stems"]==63929 and b["counts"]["random_seeds"]==5000
assert b["memory"]["calls"]["lex_lookup"]==421195+48+313
assert b["memory"]["calls"]["lex_variants"]==118668+928
assert b["counts"]["cache_extra_lookups"]==313
v1=read(BASE/"protocol-v1.json")
for name,h in v1["files_sha256"].items():assert sha(BASE/name)==h
for name,h in v1["shared_files_sha256"].items():assert sha(BASE.parent/name)==h
vb=read(BASE/"results/basics-v1.json");vp=read(BASE/"results/pilot-v1.json")
assert vb["status"]==vp["status"]=="PASS" and vb["seed_trace_sha256"]==b["seed_trace_sha256"]
stop=read(BASE/"results/regression-stop-v1.json")
assert stop["action"]=="INTENTIONAL_STOP_FOR_BOUNDED_READ_CACHE"
partial=[json.loads(line) for line in (BASE/"results/regression-v1.jsonl").read_text(encoding="utf8").splitlines()]
assert len(partial)==50 and sum(q["occurrences"] for q in partial)==4808
partial_reference=reference_rows()
for row in partial:
 e=partial_reference[row["id"]]
 assert row["result_sha256"]==e["result_sha256"] and row["candidate_scores_sha256"]==e["candidate_scores_sha256"] and row["ids_equal"] and row["utf8_equal"]
assert read(BASE/"results/regression-failure-v1.json")["status"]=="FAIL"
for result in [b,pilot,r,warm]:
 cs=result["memory"]["cache_stats"]
 assert cs["entries"]<=128 and cs["retained_bytes"]<=65536 and cs["peak_retained_bytes"]<=65536
assert b["cache_after"]["evictions"]>b["cache_before"]["evictions"] and b["cache_after"]["oversize_skips"]>=2

assert len(pilot["cases"])==12 and warm["cycles"]==3 and warm["stress_plan_calls"]==69
wr=read(BASE/"warm-stress-run-v2.json")
assert wr["script_sha256"]==sha(BASE/"scripts/warm_stress_v2.py")
assert wr["protocol_sha256"]==sha(BASE/"protocol-v2.json") and wr["binary_sha256"]==sha(BASE/"bin/a1_lexicon_v2.exe")
for name,h in wr["input_sources_sha256"].items():assert sha(BASE/name)==h
assert len(warm["rows"])==69 and warm["counters"]["a1_seed_queries"]>0

assert r["documents"]==2084 and r["candidate_calls"]==67594 and r["all_outputs_exact"]
calls=r["memory"]["calls"];ctr=r["counters"]
assert calls["rank_vectors"]==193977 and calls["rank_encodable"]==202952
assert calls["plan"]==calls["boundary"]==2084 and calls["encode_path"]==50574 and calls["bpe"]==95772 and calls["decode"]==4168
assert ctr["a2_feature_values"]==3263952 and ctr["a2_logits"]==61584
assert calls["lex_seeds"]==ctr["a1_seed_queries"]>0 and ctr["a1_seed_entries"]>=ctr["a1_allowed_entries"]>0 and calls["lex_lookup"]>0
rows=[json.loads(line) for line in (BASE/"results/regression-v2.jsonl").read_text(encoding="utf8").splitlines()]
expected=reference_rows();docs=corpus()
assert [d["id"] for d in docs]==[row["id"] for row in rows]
for row in rows:
 e=expected[row["id"]]
 assert row["result_sha256"]==e["result_sha256"] and row["candidate_scores_sha256"]==e["candidate_scores_sha256"] and row["occurrences"]==e["occurrences"]
 assert row["ids_equal"] and row["utf8_equal"]
assert rows[-1]["native_calls"]==calls and sum(q["occurrences"] for q in rows)==67594
assert [q["documents"] for q in r["checkpoints"]]==[*range(100,2001,100),2084]
assert sha(BASE/"bin/a1_lexicon_v2.exe")==read(BASE/"binary-v2.json")["sha256"]
for name,h in build["sources_sha256"].items():assert sha(SOURCE/name)==h
for name in p["inherited_modules_unchanged"]:assert (BASE/"src-v2"/name).read_bytes()==(P75/"src"/name).read_bytes()
assert sha(Path("C:/Windows/System32/ucrtbase.dll"))==p["ucrt_sha256"]
assert sha(Path(sys.base_prefix)/"python311.dll")==p["python_math_sha256"]
next_map=read(BASE/"reporting/next-a1-slice.json")
for name,h in next_map["sources_sha256"].items():assert sha(SOURCE/name)==h
assert sha(P75/"data/a1-remaining-inventory.json")==next_map["prior_inventory_sha256"]
mem=r["memory"];end=mem["final"];peak=max([x["memory"]["final"]["peak_rss_bytes"] for x in [b,pilot,r,warm,vb,vp]]+[stop["peak_rss_bytes"]])/2**20
seed_cases=sum(b["counts"][k] for k in ["all_seed_keys","all_quoted_stems","edge_seeds","random_seeds"])
summary=dict(stage="P76",selected_revision="v2",v1_status="INTENTIONALLY_STOPPED_FOR_BOUNDED_READ_CACHE",v1_partial_documents=50,v1_partial_candidate_calls=4808,cache_max_entries=128,cache_limit_bytes=65536,cache_stats=r["memory"]["cache_stats"],status="A1_LEXICAL_LAYER_AND_INTEGRATED_COMPONENT_EQUIVALENCE_PASS",full_tokenizer_under_10_mib_achieved=False,
 lexical_records_compared=421195,missing_lookup_cases=48,distinct_full_lexemes=118668,seed_variant_cases=119596,seed_selection_cases=seed_cases,
 seed_cases=b["counts"],seed_entries_compared=b["seed_entries"],seed_admission_flags_compared=b["seed_entries"],
 regression_documents=2084,candidate_calls=67594,native_candidate_vectors=193977,score_values_compared=581931,
 a2_feature_values_compared=3263952,a2_logits_compared=61584,native_calls=calls,regression_counters=ctr,
 native_loaded_rss_mib=mem["loaded"]["rss_bytes"]/2**20,native_final_rss_mib=end["rss_bytes"]/2**20,
 native_regression_peak_rss_mib=end["peak_rss_bytes"]/2**20,native_final_private_mib=end["private_bytes"]/2**20,
 native_all_phases_peak_rss_mib=peak,native_component_all_phases_under_10_mib=peak<10,
 warm_stress_cycles=3,warm_stress_plan_calls=69,warm_stress_peak_rss_mib=warm["memory"]["final"]["peak_rss_bytes"]/2**20,
 lexical_disk_bytes=build["native_image_bytes"],a3_weights_bytes=4194304,
 latest_full_tokenizer_p70_final_rss_mib=read(P70/"summary.json")["long_stream_final_rss_mib"],
 inherited_modules_unchanged=p["inherited_modules_unchanged"],a1_contract_id=p["a1_contract_id"],a2_model_sha256=p["a2_model_sha256"],a3_manifest_sha256=p["a3_manifest_sha256"],
 protected_files=old,scope=p["scope"],
 outside_native=["A1 normalization/early input checks, morphotactic state and transition/context rules, DFS traversal, candidate projection and typed replay",
 "Name provenance JSON object parsing in verification adapter; physical-path preference JSON serialization",
 "Result objects/type/text adapter and production loader", "Python reference verifier"],
 note="Native seed_variants is exhaustively checked; inference reads the frozen precomputed seed index. Python Map/Sequence iteration remains reference-backed in this verification adapter.",
 no_working_set_trim=True,closed_test_used=False,new_accuracy_claim=False,model_changed=False,stable_selection_changed=False,
 production_loader=False,speed_benchmark_performed=False,all_experiment_files_on_v=True)
write(BASE/"summary.json",summary)
report=f"""# P76 — A1 sözlük katmanı ve kök seçimi

**A1 sözlük okuma, kök bulma/sıralama ve ad okuması kabulü aynı native Rust sürecine eklendi. Tam tokenizer için <10 MiB hedefi hâlâ açık.**

Tamamlanan sürüm **V2**. V1 temel kontrolleri, 12 pilot ve 50 metin /4.808 aday çağrısı eşitti; yoğun tekrarlanan disk okumaları görülünce koşu bilinçli durduruldu. V1 kaynak/protokol/binary/sonuç dosyaları aynen korunur. regression-failure-v1.json, bu amaçlı süreç durdurmasının EOF sonucudur; tespit edilmiş bir eşitlik farkı değildir. Durdurma gerekçesi regression-stop-v1.json içindedir.

V2, en fazla **128 kayıt /64 KiB ayrılmış kapasite** tutan FIFO okuma önbelleği ekler. Hem bulunan payload hem yok sonuçları saklanır. Veri sabit olduğundan kayıt çıkarma hesaplanan değeri değiştirmez. Bütün temel kontroller bu değişiklik nedeniyle V2 içinde tekrarlandı; V1/V2 kök izleri de eşit. Önbellek isabetleri, kayıt çıkarma, yeniden sorgu ve kapasiteyi aşan anahtarın saklanmadan okunması için 313 ek sorgu geçti.

P21'in sabit verilerinden türetilmiş P70 imajı tek seferlik aktarımda kullanıldı. Native yürütücü artık bütün Lexeme alanlarını, by_stem, seed_index, replay_lexemes, name_readings ve bağlı kök kayıtlarını doğrudan salt okunur dosyalardan okuyabiliyor. SQLite/pickle yalnız doğrulanmış eski imajın aktarımında kullanıldı; native yürütücü bunlara bağlı değil.

Kök araması Unicode karakter sınırlarındaki önekleri tarar, aynı ID'nin son değerini korur, sonuçları azalan kök uzunluğu/artan ID sırasıyla sıralar. Bağlı kökler özgün sözlük sırasıyla eklenir. Büyük harf, PROPN ve kesme konumu için grammar_p11._entry_allowed aynı şekilde yürütülür. Bu kontroller adayları değiştiren yeni kurallar değildir; mevcut fonksiyonun birebir taşımasıdır.

## Doğrulama

- **421.195 kayıt**: 118.647 giriş, 63.929 by_stem, 70.148 seed_index, 118.668 replay_lexemes, 49.782 name_readings, 21 bağlı kök anahtarı. Bütün alanlar, türler, liste sıraları ve ad okuması sözlük alan sırası eşit. Ek **48 eksik/özel anahtar** kontrolü geçti.
- **118.668 farklı tam Lexeme değeri** için seed_variants kümeleri eşit. Yalnız ID ile tekilleştirme yapılmadı. Ek **928 sentetik dal birleşimi**; ses düşmesi, yumuşama, ikizleşme, de/ye, ben/sen, o/bu/şu, küçültme kökleri ve Unicode bağlamları geçti.
- **{seed_cases:,} kök seçimi**: bütün 70.148 seed_index anahtarı, bütün 63.929 gövdenin büyük harf/kesme bağlamı, {b['counts']['edge_seeds']:,} uç durum ve 5.000 sabit tohumlu rastgele bağlam. Toplam **{b['seed_entries']:,} kayıt** için sıra ve kabul bayrağı eşit.
- **12 pilot** ve **2.084 mevcut geliştirme/regresyon metni / 67.594 aday çağrısı** geçti. Yeni native sözlük verileri ve kabul edilmiş kökler gerçek A1 DFS/projeksiyon/replay yoluna verildi. Yalnız yan çıktı karşılaştırması yapılmadı.
- Tam regresyonda **{ctr['a1_seed_queries']:,} kök sorgusu**, **{ctr['a1_seed_entries']:,} giriş kökü**, **{ctr['a1_allowed_entries']:,} kabul edilmiş kök** ve **{calls['lex_lookup']:,} sözlük sorgusu** native yürüdü. Önbellekler nedeniyle kök sorgu sayısı toplam aday çağrısıyla aynı olmak zorunda değildir.
- Bütün aday/puan/karar/tam sonuç özetleri P59 referansıyla eşleşti. **193.977 adayın 581.931 puanı**, **3.263.952 A2 ara özelliği**, **61.584 logit**, token ID'leri ve UTF-8 geri dönüşü aynı.
- Aynı süreçte A1 sözlük/A3/A2/codec 12 pilotun birleştirilmiş metninde çalıştırıldı; ardından 23 yoğun ham plan **3 tur / 69 kez** aynı süreçte işlendi. Tam sonuç, ham plan, segmentasyon, korunmuş aralıklar ve sınırlar eşit.
- P75'in main dışındaki **{len(p['inherited_modules_unchanged'])} Rust modülü** bayt düzeyinde korundu. Bitmiş P75 testleri yeniden çalıştırılmadı; yeni birleşik P76 yolu ölçüldü.
- Kapalı TEST kullanılmadı. Bunlar mevcut regresyonda davranış eşitliği kontrolleridir; yeni bağımsız morfoloji doğruluğu ölçümü değildir.

## Bellek ve disk

| Ölçüm | MiB |
|---|---:|
| Birleşik native süreç yükleme RSS | {summary['native_loaded_rss_mib']:.3f} |
| Tam regresyon sonunda native RSS | {summary['native_final_rss_mib']:.3f} |
| Tam regresyon native tepe RSS | {summary['native_regression_peak_rss_mib']:.3f} |
| Son native özel bellek | {summary['native_final_private_mib']:.3f} |
| Bütün P76 süreçlerinin en yüksek tepe RSS'i | {peak:.3f} |
| Birleşik yoğun plan kontrolü tepe RSS | {summary['warm_stress_peak_rss_mib']:.3f} |
| P76 sözlük dosyalarının disk alanı | {build['native_image_bytes']/2**20:.3f} |
| Son tam tokenizer ölçümü — P70 uzun akış sonu RSS | {summary['latest_full_tokenizer_p70_final_rss_mib']:.3f} |

A3'ün bütün **4 MiB ağırlıkları**, A2, frekans/codec dosyaları, BPE, ham plan/P20 ve yeni sözlük katmanı aynı native süreçtedir. Büyük sözlük RAM'e alınmaz; küçük ikili aramalar ve gerektiği kadar kayıt okunur. Tekrarlanan tablo yanıtları sınırlı V2 önbelleğine girebilir. Ofset dizisi de dosyadadır. Kaynak model/katsayılar/ID/kurallar/kapsam değişmedi.

Tam regresyonda önbellek **{summary['cache_stats']['hits']:,} isabet**, **{summary['cache_stats']['misses']:,} dosya sorgusu**, **{summary['cache_stats']['evictions']:,} kayıt çıkarma** yaptı. Tepe saklanan kapasite **{summary['cache_stats']['peak_retained_bytes']:,} bayt**. 64 KiB sınırı vektör yapılarını, anahtar ve payload kapasitelerini sayar; allocator yönetim yükü ve geçici çıktı kopyaları ayrıca gerçek RSS ölçümüne girer. Bu sayılar işlem istatistiğidir; kontrollü bir hız karşılaştırması değildir.

Çalışma kümesi zorla boşaltılmadı. İşletim sisteminin dosya önbelleği süreç RSS'ine dahil değildir; toplam makine RAM tasarrufu iddia edilmez. Bunlar sonlu girdilerde gözlenen ölçümlerdir, her büyüklükte metin için bellek üst sınırı değildir. Önceki native süreçle küçük farklar tek başına kesin maliyet/kazanç ölçümü değildir. Hız karşılaştırması yapılmadı.

## Kalan kapsam ve sonraki adım

**Bu ölçüm tam tokenizer belleği değildir.** A1 normalleştirme/erken girdi denetimi, morfotaktik başlangıç durumu/sınıflar/geçişler/bağlamlar, DFS, aday projeksiyonu ve typed replay hâlâ Python çalışma zamanına bağlıdır. Bazı fonksiyonlar P66 Cython derlemesinden geçer; bunlar Python nesnelerini kullanır ve bağımsız Rust süreç belleğinin dışındadır. Tercih JSON'u, ad kaynak bilgisinin JSON'dan sonuç nesnesine çevrilmesi, çıktı nesneleri ve doğrulayıcı da Python'da kalır.

Native seed_variants fonksiyonu bütün kayıtlarda ayrıca doğrulandı; kök seçiminde dondurulmuş seed_index kullanılır; kalan Python önek kuralları hâlâ Python seed_variants yardımcısını çağırır. Python Map/Sequence iterasyonları doğrulama köprüsünde referansa bağlıdır; bağımsız genel üretim API'si değildir. Seçili kararlı yükleyici değiştirilmedi. Toplam Python+native sistemin <10 MiB olduğu söylenemez.

Sonraki ayrı deney, aynı sözlük biçimini paylaşarak A1 başlangıç durumu, izin verilen sınıflar, yüzey/kök dönüşümleri ve önek uygunluğu gibi saf kuralları taşıyabilir; daha sonra geçiş/bağlam/DFS/projeksiyon/replay tamamlanmalıdır. Kaynak zinciri ve sonraki parça için karşılaştırma planı reporting/next-a1-slice.json içinde; bu bir kaynak haritasıdır, yeni kural uygulaması değildir. Sözlük/ID/aday kapsamı değiştirilmemeli. Tam hedef ancak bütün bu yol Python alt süreç desteği olmadan çalıştırılıp ölçülünce kapanabilir.

## Makbuzlar

protocol-v2.json runtime/test/veri kaynaklarını, derleyiciyi ve model kimliklerini; binary-v2.json yürütücüyü sabitler. data/build.json aktarılan her tablonun kökeni/özetini kaydeder. Bütün sonuçlar results dizinindedir. Kapanışta eski makbuzlar, protokol, bütün 2.084 sonuç satırı ve kaynak özetleri doğrulandı.

P70 44, P71 15, P72 29, P73 36, P74 42, P75 52, P69 42 ve C: 323 korunan dosya değişmedi. Yeni deney/veri/derleme/geçici/sonuç dosyaları V: üzerindedir. C: tarafında yalnız küçük devam notu vardır. Bitmiş P76 koşularını yeniden çalıştırma.
"""
with (BASE/"P76-NATIVE-SOZLUK-RAPORU.md").open("x",encoding="utf8") as f:f.write(report)
note=f"""# P76 — tamamlandı

Seçilen revizyon V2. V1 temel/pilot/50 metin/4808 aday eşitti; tekrarlanan disk okumaları nedeniyle amaçlı durduruldu, kanıtları korundu.
V2 en fazla 128 kayıt/64 KiB ayrılmış kapasite tutan FIFO tam değer/yok sonucu okuma önbelleği kullanır.
A1 sözlük erişimi, önekten kök bulma/tekilleştirme/sıralama, bağlı kök sırası ve grammar_p11 ad kabulü native yürütücüde.
421195 kayıt,118668 tam Lexeme+928 sentetik varyant,{seed_cases} kök seçimi geçti.
12 pilot,2084 metin/67594 aday çağrısı tam sonuç/aday/puan/karar/ID/UTF8 eşitliği geçti.
Native son RSS {summary['native_final_rss_mib']:.6f};regresyon tepe {summary['native_regression_peak_rss_mib']:.6f};bütün süreçler tepe {peak:.6f} MiB.
Sözlük dosyaları {build['native_image_bytes']} bayt V: üzerinde; indeksler dahil küçük dosya okumaları, tam RAM tablosu yok.
Özgün4MiB ağırlıklar dahil. P75 main dışındaki18modül aynı. Native seed_variants ayrıca sınandı; runtime sabit seed_index okur.
Tam hedef açık; son tam motor P70 91.05078125/102.5390625MiB son/tepe.
Python'da A1 normalleştirme/erken kontroller,durum/geçiş/bağlam/DFS/projeksiyon/replay,JSONtercih/ad kaynak nesnesi,sonuç/tip/metin köprüsü/doğrulayıcı kalır.
Sonraki deney bu A1 kurallarını aynı davranışla taşımalı. Kaynakkapsam/ID/model/ham sınırlar/P21 seçimi sabit.
KapalıTEST açılmadı,yeni doğruluk/hız/üretim yükleyicisi iddiası yok. Koşular bitti; tekrar çalıştırma.
"""
with (BASE/"DEVAM-NOKTASI-P76.md").open("x",encoding="utf8") as f:f.write(note)
assert not list(BASE.rglob("__pycache__")) and not any((BASE/"tmp").iterdir())
paths=sorted(q for q in BASE.rglob("*") if q.is_file() and q.name!="release-receipt.json")
write(BASE/"release-receipt.json",dict(stage="P76",files_sha256={q.relative_to(BASE).as_posix():sha(q) for q in paths},
 prior_receipts=p["prior_receipts"],full_tokenizer_target_achieved=False))
print(json.dumps(summary,ensure_ascii=False,indent=2))