import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p75_support import *
from p60_support import corpus,reference_rows
p=verify_protocol();old=verify_old();build=read(BASE/"data/build.json")
b=read(BASE/"results/basics-v1.json");pilot=read(BASE/"results/pilot-v1.json");r=read(BASE/"results/regression-v1.json")
warm=read(BASE/"results/warm-stress-v1.json");supplement=read(BASE/"supplement-warm-stress-v1.json")
assert b["status"]==pilot["status"]==r["status"]==warm["status"]=="PASS"
assert warm["cycles"]==3 and warm["stress_plan_calls"]==69 and len(warm["rows"])==69
assert sha(BASE/"reporting/warm_stress.py")==supplement["script_sha256"]
assert sha(BASE/"protocol-v1.json")==supplement["protocol_sha256"]
assert sha(BASE/"bin/a23_plan_v1.exe")==supplement["binary_sha256"]
for n,h in supplement["input_sources_sha256"].items():assert sha(BASE/n)==h

assert b["properties"]["scalars"]==1112064
assert b["case_counts"]==dict(exhaustive_and_edges=64785,unicode_contexts=27654,seeded_random=20000,custom_abbreviations=9,direct_protected=6,stress=23)
assert b["memory"]["calls"]["plan"]==112462 and b["memory"]["calls"]["segmentation"]==112471
assert len(b["invalid_inputs"])==7 and len(pilot["cases"])==12
assert r["documents"]==2084 and r["candidate_calls"]==67594 and r["all_outputs_exact"]
assert r["memory"]["calls"]["rank_vectors"]==193977 and r["memory"]["calls"]["rank_encodable"]==202952
assert r["counters"]["boundary_units"]==67594
assert r["memory"]["calls"]["boundary"]==r["memory"]["calls"]["plan"]==r["counters"]["plans"]==2084
assert r["memory"]["calls"]["encode_path"]==r["counters"]["encode_path"]==50574
assert r["memory"]["calls"]["bpe"]==95772 and r["memory"]["calls"]["decode"]==4168
assert r["counters"]["a2_feature_values"]==3263952 and r["counters"]["a2_logits"]==61584
assert sha(BASE/"bin/a23_plan_v1.exe")==read(BASE/"binary-v1.json")["sha256"]
assert sha(Path("C:/Windows/System32/ucrtbase.dll"))==p["ucrt_sha256"]
assert sha(Path(sys.base_prefix)/"python311.dll")==p["python_math_sha256"]
for n,h in build["sources_sha256"].items():assert sha(SOURCE/n)==h
for n in p["inherited_modules_unchanged"]:assert (BASE/"src"/n).read_bytes()==(P74/"src"/n).read_bytes(),n
inventory=read(BASE/"data/a1-remaining-inventory.json")
for n,h in inventory["source_sha256"].items():assert sha(SOURCE/n)==h
rows=[json.loads(line) for line in (BASE/"results/regression-v1.jsonl").read_text(encoding="utf8").splitlines()]
docs=corpus();expected=reference_rows()
assert [x["id"] for x in rows]==[d["id"] for d in docs]
for row in rows:
 e=expected[row["id"]]
 assert row["result_sha256"]==e["result_sha256"] and row["candidate_scores_sha256"]==e["candidate_scores_sha256"]
 assert row["occurrences"]==e["occurrences"] and row["ids_equal"] and row["utf8_equal"]
assert sum(x["occurrences"] for x in rows)==67594 and rows[-1]["native_calls"]==r["memory"]["calls"]
assert [q["documents"] for q in r["checkpoints"]]==[*range(100,2001,100),2084]
m=r["memory"];end=m["final"];peak=max(x["memory"]["final"]["peak_rss_bytes"] for x in (b,pilot,r,warm))/2**20
summary=dict(stage="P75",status="A23_CODEC_RAW_PLAN_COMPONENT_EQUIVALENCE_PASS",full_tokenizer_under_10_mib_achieved=False,
 regression_documents=2084,candidate_calls=67594,native_candidate_vectors=193977,score_values_compared=581931,native_calls=m["calls"],
 a2_feature_values_compared=3263952,a2_logits_compared=61584,unicode_scalars=1112064,
 raw_plan_cases=112462,raw_segmentation_cases=112471,direct_protected_cases=6,invalid_input_cases=7,case_counts=b["case_counts"],
 warm_stress_cycles=3,warm_stress_plan_calls=69,warm_stress_peak_rss_mib=warm["memory"]["final"]["peak_rss_bytes"]/2**20,
 full_regression_plan_units=r["counters"]["plan_units"],full_regression_plan_group_words=r["counters"]["plan_words"],
 full_regression_protected_regions=r["counters"]["protected_regions"],full_regression_boundary_units=67594,
 stress_max_characters=max(x["characters"] for x in b["stress"]),stress_max_utf8_bytes=max(x["utf8_bytes"] for x in b["stress"]),
 native_loaded_rss_mib=m["loaded"]["rss_bytes"]/2**20,native_final_rss_mib=end["rss_bytes"]/2**20,
 native_regression_peak_rss_mib=end["peak_rss_bytes"]/2**20,native_final_private_mib=end["private_bytes"]/2**20,
 native_all_phases_peak_rss_mib=peak,native_component_all_phases_under_10_mib=peak<10,
 latest_full_tokenizer_p70_final_rss_mib=read(P70/"summary.json")["long_stream_final_rss_mib"],a3_weights_bytes=4194304,
 scope=m["scope"],outside_native=["Frozen A1 candidate generation","Physical-path preference JSON serialization","Python result object assembly and input/text type adapter","Python reference verifier"],
 inherited_modules_unchanged=p["inherited_modules_unchanged"],
 boundary_implementation="P20 semantics streamed directly from valid P19 units without duplicate unit vector/BTreeMap; old P74 general boundary module remains unchanged.",
 a1_inventory=dict(classes=inventory["classes"],method_bodies=inventory["method_bodies"],method_body_lines=inventory["method_body_lines"],source_files=len(inventory["source_sha256"])),
 a1_contract_id=p["a1_contract_id"],a2_model_sha256=p["a2_model_sha256"],a3_manifest_sha256=p["a3_manifest_sha256"],
 protected_files=old,model_changed=False,closed_test_used=False,new_accuracy_claim=False,stable_selection_changed=False,
 no_working_set_trim=True,production_loader=False,speed_benchmark_performed=False,all_experiment_files_on_v=True)
write(BASE/"summary.json",summary)
report=f"""# P75 — Yerel ham metin planı ve korunmuş aralıklar

**P19 ham planı Rust'ta yürütülerek bütün karşılaştırmalar geçti. Tam tokenizer için <10 MiB hedefi hâlâ açık.**

A3/A2, codec ve P20 sınır hesabına P19 ham metin planı, korunmuş aralıklar ve varsayılan segmentasyon eklendi. Kod blokları, satır içi kod, URL, uzun boşluksuz diziler, e-posta, sayı/sıra sayısı, kesme, büyük harfli birleşik sözcükler, noktalama ve Unicode boşlukları aynı kurallarla ele alınıyor.

P74'ün main dışındaki {len(p['inherited_modules_unchanged'])} Rust modülü bayt düzeyinde korunur. A1, model katsayıları/eşiği, ID, sözlük, BPE ve ham sınır sözleşmeleri değişmedi.

## Eşitlik kontrolleri

- **1.112.064 Unicode skaleri:** sözcük karakteri, regex w/d üyeliği, isdigit/islower/isupper ve URL öneki için Unicode duyarsız harf eşleşmeleri. Python 3.11 / Unicode 14.0.0 ile eşit.
- **112.462 ham plan:** 64.785 kısa dizi/uç durum, 27.654 Unicode özellik sınırı bağlamı, 20.000 sabit tohumlu rastgele girdi ve 23 uzun/yoğun plan. Korunmuş aralıklar, birim türleri, ham karakter ofsetleri, grup/indeksler, grup sözcükleri ve P20 kararları eşit.
- **112.471 doğrudan segmentasyon kontrolü**: yukarıdakilere ek olarak 9 özel kısaltma kümesi girdisi. P19'un varsayılan kısaltma kümesi değişmedi.
- 6 ayrı korunmuş aralık kontrolü ve 7 geçersiz girdi/tip/Unicode hata kontrolü geçti. Uzunlukları farklı ters tırnaklarda aramanın bir dizinin içinden başlaması, eş konumdaki aralıkların neden sıralaması ve bitişik bölgelerin birleştirilmemesi korundu.
- En uzun stres girdisi {summary['stress_max_characters']:,} karakter; en büyük UTF-8 stres girdisi {summary['stress_max_utf8_bytes']:,} bayt. Yoğun sözcük/noktalama, uzun kod bloğu ve uzun boşluksuz diziler dahil.
- **12 gerçek pilot metni** geçti.
- Ek birleşik bellek kontrolü: model/codec tek bir birleştirilmiş pilot metninde çalıştıktan sonra 23 yoğun plan aynı native süreçte **3 tur / 69 kez** işlendi. Hem birleşik metnin tam sonucu hem plan/sınır/segmentasyon değerleri referansa eşit; bu ek koşunun tepe RSS'i **{summary['warm_stress_peak_rss_mib']:.3f} MiB**. Ek protokol, gerekçe ve girdiler supplement-warm-stress-v1.json içinde sabit. Bu kontrol, A3/A2 kodu da çalışmışken yoğun planların oluşturduğu belleği gözlemek için eklendi.
- **2.084 mevcut geliştirme/regresyon metni / 67.594 aday çağrısı** geçti. Native plandaki **{summary['full_regression_plan_units']:,} birim**, **{summary['full_regression_plan_group_words']:,} grup sözcüğü** ve **{summary['full_regression_protected_regions']:,} korunmuş bölge** kaynakla eşit.
- Native plan, yalnız karşılaştırılan yan çıktı değil, sonraki aday üretimi/puanlama/kodlamanın kullandığı plan oldu.
- **193.977 adayın 581.931 puanı**, bütün A3 kararları, **3.263.952 A2 ara özelliği** ve **61.584 logit** bit düzeyinde aynı. Tam sonuç/aday/puan/karar izleri, token ID'leri ve UTF-8 geri dönüşleri eski P59 referansıyla eşleşti.
- Kapalı TEST açılmadı. Bu, mevcut regresyonda davranış eşitliğidir; yeni bağımsız morfolojik doğruluk ölçümü değildir.

## Bellek

| Ölçüm | MiB |
|---|---:|
| Birleşik native süreç yükleme RSS | {summary['native_loaded_rss_mib']:.3f} |
| Tam regresyon sonunda native RSS | {summary['native_final_rss_mib']:.3f} |
| Tam regresyon native tepe RSS | {summary['native_regression_peak_rss_mib']:.3f} |
| Son native özel bellek | {summary['native_final_private_mib']:.3f} |
| Bütün P75 test süreçlerinde en yüksek tepe RSS | {peak:.3f} |
| Son tam tokenizer ölçümü — P70 uzun akış sonu | {summary['latest_full_tokenizer_p70_final_rss_mib']:.3f} |

Bütün **4 MiB A3 ağırlıkları**, A2 katsayıları, frekans/codec dosya erişimi, BPE, P19 ham planı ve P20 sınır hesabı aynı native süreçte. Büyük tablolar P71/P73/P74'ten salt okunur paylaşılır; yeniden kopyalanmadı.

P19 grup sözcükleri native bellekte ikinci bir metin kopyası olarak tutulmaz; ham karakter konumları üzerinden yazılır. Geçerli P19 planlarının morfoloji birimleri tek boşluksuz grupta yer aldığından, P20 çıktısı bu sözleşmeye özel yoldan sıralı üretilir. İkinci bir birim vektörü ve BTreeMap kurulmaz. Eski genel P74 boundary modülü korunur; yeni çıkış yolunun eşitliği tüm plan testlerinde ayrıca doğrulandı.

Çalışma kümesi zorla boşaltılmadı; OS dosya önbelleği RSS'e dahil değildir. Ölçümler sonlu test gözlemleridir, her büyüklükte girdi için bellek üst sınırı değildir. Toplam makine RAM'i veya hız kazancı ölçülmedi.

## Kalan kapsam

**Bu ölçüm tam tokenizer belleği değildir.** Python'da A1 aday üretimi, fiziksel yol tercihinin JSON serileştirilmesi, sonuç nesneleri ve giriş/tip/metin köprüsü kalıyor. Doğrulayıcı ayrıca özgün Python referansını çalıştırıyor. Native P19 planı Python Context/Unit nesnelerine aktarılıyor; sonuç nesnesi hâlâ Python'da birleştiriliyor.

P75 bir doğrulama köprüsüdür; üretim yükleyicisi değildir. İkili protokolün çerçeve/batch sınırları bulunur. Kararlı seçili sürüm değiştirilmedi. Tam Python+native sistem için <10 MiB iddiası yoktur.

Bir sonraki büyük iş A1'in aynı davranışla bağımsız yürütülmesidir. Hazırlanan a1-remaining-inventory.json, {inventory['classes']} sınıf / {inventory['method_bodies']} metot gövdesi / {inventory['method_body_lines']} gövde satırını ve kaynak özetlerini listeler. Bu salt okunur kaynak haritasıdır; yardımcı fonksiyonlar ve veri okuma katmanları ayrıca ele alınmalı. A1 kuralları veya kapsamı genişletilmeyecek.

## Koruma ve yeniden üretim

protocol-v1.json kaynak/veri/test dosyalarını, paylaşılan tablo özetlerini, derleyiciyi, model/sözleşme kimliklerini sabitler. binary-v1.json yürütücüyü; build.json Unicode tablosu ve ham metin kaynağı kökenini kaydeder. Kaynaklar ve makbuzlar kapanışta doğrulandı.

P70 44, P71 15, P72 29, P73 36, P74 42, P69 42 ve C: üzerindeki 323 korunan kaynak/artifact dosyası değişmedi. Yeni kaynak/veri/derleme/geçici/sonuç dosyaları V: üzerinde. C: tarafında yalnız küçük devam notu bulunur. Bitmiş temel/pilot/regresyon koşularını tekrar çalıştırma.
"""
with (BASE/"P75-NATIVE-HAM-PLAN-RAPORU.md").open("x",encoding="utf8") as f:f.write(report)
note=f"""# P75 — tamamlandı

P19 ham plan/korunmuş aralıklar/varsayılan segmentasyon aynı Rust sürecine eklendi.
112462 ham plan,112471 doğrudan segmentasyon,1112064 Unicode skaler,12 pilot,2084 tam regresyon metni geçti.
67594 aday çağrısı; bütün sonuç/aday/puan/karar/ID/UTF8 izleri P59'a eşit.
Native son RSS {summary['native_final_rss_mib']:.6f} MiB; regresyon tepe {summary['native_regression_peak_rss_mib']:.6f}; bütün testlerin tepe maksimumu {peak:.6f}.
Özgün 4 MiB A3 ağırlıkları dahil. P74 modülleri main dışında değişmedi; P20 çıktısı P19 planından ek kopyalar olmadan sıralı yazılır.
Tam tokenizer hedefi açık; son tam motor P70 91,05078125 MiB son/102,5390625 MiB tepe.
Python'da kalan: A1 aday üretimi,tercih JSON'u,sonuç nesnesi/tip/metin köprüsü ve referans doğrulayıcı.
A1 kaynak haritası data/a1-remaining-inventory.json içinde. Sonraki yeni deney A1'i davranışını değiştirmeden bağımsız yürütmeye odaklanmalı.
Üretim yükleyicisi/hız kazancı/yeni doğruluk iddiası yok. Modeller/ID/sözlük/BPE/kurallar/P21/P67 seçimi sabit; kapalı TEST açılmadı.
Koşular tamamlandı. Eski ve yeni makbuzlar korunacak; bitmiş testleri tekrar çalıştırma. Yeni deneyler V:/TurkTokenizer/Deneyler altında.
"""
with (BASE/"DEVAM-NOKTASI-P75.md").open("x",encoding="utf8") as f:f.write(note)
assert not list(BASE.rglob("__pycache__")) and not any((BASE/"tmp").iterdir())
paths=sorted(q for q in BASE.rglob("*") if q.is_file() and q.name!="release-receipt.json")
write(BASE/"release-receipt.json",dict(stage="P75",files_sha256={q.relative_to(BASE).as_posix():sha(q) for q in paths},
 prior_receipts=p["prior_receipts"],full_tokenizer_target_achieved=False))
print(json.dumps(summary,ensure_ascii=False,indent=2))
