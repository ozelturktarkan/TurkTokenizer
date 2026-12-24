import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p74_support import *
from p60_support import corpus,reference_rows
p=verify_protocol();old=verify_old()
build=read(BASE/"data/build.json")
b=read(BASE/"results/basics-v1.json");pilot=read(BASE/"results/pilot-v1.json");r=read(BASE/"results/regression-v1.json")
assert b["status"]==pilot["status"]==r["status"]=="PASS"
assert b["surface_ids"]==345127 and b["lookup_ids"]==342815 and b["bpe_cases"]==69729 and b["unicode_scalars"]==1112064
assert b["boundary_cases"]==377 and b["path_cases"]==8
assert r["documents"]==2084 and r["candidate_calls"]==67594 and r["all_outputs_exact"]
assert r["memory"]["calls"]["rank_vectors"]==193977
assert r["counters"]["boundary_units"]==67594 and r["memory"]["calls"]["boundary"]==2084
assert r["memory"]["calls"]["encode_path"]==r["counters"]["encode_path"]>0
assert r["memory"]["calls"]["bpe"]>0 and r["memory"]["calls"]["decode"]>=2084*2
assert r["memory"]["calls"]["rank_encodable"]>=193977
assert sha(BASE/"bin/a23_codec_v1.exe")==read(BASE/"binary-v1.json")["sha256"]
assert sha(SOURCE/"models/s06e-r4bpe/bpe.json")==build["bpe_sha256"]
for n,h in p["frequency_files_sha256"].items():assert sha(P73/"data"/n)==h
assert sha(Path("C:/Windows/System32/ucrtbase.dll"))==p["ucrt_sha256"]
assert sha(Path(sys.base_prefix)/"python311.dll")==p["python_math_sha256"]
inherited=["wire.rs","math.rs","tables.rs","ranking.rs","gate.rs","gate_model.rs","unicode.rs","unicode14_data.rs","features.rs","numeric.rs"]
for n in inherited:assert (BASE/"src"/n).read_bytes()==(P73/"src"/n).read_bytes(),n
rows=[json.loads(line) for line in (BASE/"results/regression-v1.jsonl").read_text(encoding="utf8").splitlines()]
docs=corpus();reference=reference_rows();assert [x["id"] for x in rows]==[d["id"] for d in docs]
for row in rows:
 e=reference[row["id"]]
 assert row["result_sha256"]==e["result_sha256"] and row["candidate_scores_sha256"]==e["candidate_scores_sha256"]
 assert row["occurrences"]==e["occurrences"] and row["ids_equal"] and row["utf8_equal"]
assert sum(x["occurrences"] for x in rows)==67594
assert rows[-1]["native_calls"]==r["memory"]["calls"]
assert [q["documents"] for q in r["checkpoints"]]==[*range(100,2001,100),2084]
m=r["memory"];end=m["final"];peak=max(x["memory"]["final"]["peak_rss_bytes"] for x in (b,pilot,r))/2**20
summary=dict(stage="P74",status="A23_CODEC_BOUNDARY_COMPONENT_EQUIVALENCE_PASS",full_tokenizer_under_10_mib_achieved=False,
 regression_documents=2084,candidate_calls=67594,native_candidate_vectors=193977,score_values_compared=193977*3,native_calls=m["calls"],
 a2_feature_values_compared=r["counters"]["a2_feature_values"],a2_logits_compared=r["counters"]["a2_logits"],
 surface_ids=345127,morph_lookup_ids=342815,bpe_cases=b["bpe_cases"],unicode_scalars=b["unicode_scalars"],orthographic_edge_cases=b["boundary_cases"],
 full_regression_boundary_units=r["counters"]["boundary_units"],native_morph_path_encodes=r["counters"]["encode_path"],
 native_loaded_rss_mib=m["loaded"]["rss_bytes"]/2**20,native_final_rss_mib=end["rss_bytes"]/2**20,
 native_regression_peak_rss_mib=end["peak_rss_bytes"]/2**20,native_final_private_mib=end["private_bytes"]/2**20,
 native_all_phases_peak_rss_mib=peak,native_component_all_phases_under_10_mib=peak<10,
 latest_full_tokenizer_p70_final_rss_mib=read(P70/"summary.json")["long_stream_final_rss_mib"],
 codec_table_bytes=sum((BASE/"data"/n).stat().st_size for n in ("lookup.bin","surfaces.bin")),
 shared_frequency_table_bytes=sum((P73/"data"/n).stat().st_size for n in ("words.bin","paths.bin")),a3_weights_bytes=4194304,
 scope=m["scope"],outside_native=["Frozen A1 candidate generation","P19 raw planning/segmentation/protected spans","Physical-path preference JSON serialization","Python result assembly and input/text type/error adapter","Python reference verifier"],
 inherited_modules_unchanged=inherited,a1_contract_id=p["a1_contract_id"],a2_model_sha256=p["a2_model_sha256"],a3_manifest_sha256=p["a3_manifest_sha256"],
 protected_files=old,model_changed=False,closed_test_used=False,new_accuracy_claim=False,stable_selection_changed=False,
 no_working_set_trim=True,production_loader=False,speed_benchmark_performed=False,all_experiment_files_on_v=True)
write(BASE/"summary.json",summary)
report=f"""# P74 — Yerel codec ve ortografik sınır kararı

**A3/A2 ile aynı Rust sürecine eklenen codec ve ortografik sınır katmanı eşitlik kontrollerini geçti. Tam tokenizer için <10 MiB hedefi hâlâ açık.**

P73'ün doğrulanmış 10 Rust modülü bayt düzeyinde korunur. Yeni katman sabit morfoloji ID araması, ID yüzeyleri, kodlanabilirlik, BPE, morfolojik yol kodlama, bayt çözme ve P20 ortografik sınır kararını yürütür. A1 adayları, model katsayıları/eşiği, ID'ler, sözlük ve BPE kuralları değişmedi.

## Doğrulama

- **345.127 ID yüzeyi** ve **342.815 kök/ek arama kaydı**, hem dışa aktarılan dosyalar yeniden okunarak hem Rust okuyucusuyla kaynakla karşılaştırıldı.
- **69.729 BPE girdisi**: bütün 65.536 bayt çifti, 256 tek bayt, 2.304 sabit BPE parçası; 255/256/257 ve diğer parça sınırları; tekrarlı örüntüler ve sabit tohumlu rastgele ham baytlar. ID dizileri ve geri çözülen baytlar eşit. En uzun temel girdi 16.384 bayt.
- **1.112.064 Unicode skalerinin** isalpha/isalnum/isspace ve casefold sonuçları Python Unicode 14.0.0 ile eşit.
- **377 sınır senaryosu**: Unicode boşlukları, noktalama, birleşik gruplar, kısaltmalar ve açık ABBREVIATION birimi.
- Eksik kök/ek, yanlış morfolojik geri dönüş, boş yol ve ayrı LAYOUT parçalarının BPE sınırları denetlendi. Native çözücü rezerv/taşan ID'leri reddediyor. Python giriş köprüsündeki int/bool ayrımı, yineleyicinin iki kez tüketilmesi ve geçersiz UTF-8 hataları da korundu.
- **2.084 mevcut geliştirme/regresyon metni / 67.594 aday çağrısı** geçti. **193.977 adayın 581.931 puanı**, A3 kararları, A2'nin {summary['a2_feature_values_compared']:,} ara özelliği ve {summary['a2_logits_compared']:,} logiti bit düzeyinde aynı.
- Tam koşuda **{summary['native_calls']['rank_encodable']:,} aday kodlanabilirlik kontrolü**, **67.594 ortografik sınır kararı**, **{summary['native_morph_path_encodes']:,} morfolojik yol kodlaması** ve **{summary['native_calls']['bpe']:,} BPE kodlaması** Rust tarafından yürütüldü. Native çıktı tam akışta kullanıldı.
- Tam sonuç nesneleri, bütün aday/puan/karar izleri, token ID'leri ve UTF-8 geri dönüşleri eski P59 referansıyla eşleşti.
- Kapalı TEST açılmadı; mevcut regresyonda eşitlik, yeni bağımsız doğruluk ölçümü değildir.

## Bellek

| Ölçüm | MiB |
|---|---:|
| Birleşik native sürecin yükleme RSS'i | {summary['native_loaded_rss_mib']:.3f} |
| Tam regresyon sonunda native RSS | {summary['native_final_rss_mib']:.3f} |
| Tam regresyon native tepe RSS | {summary['native_regression_peak_rss_mib']:.3f} |
| Son native özel bellek | {summary['native_final_private_mib']:.3f} |
| Bütün P74 test süreçlerinde en yüksek tepe RSS | {peak:.3f} |
| Son tam tokenizer ölçümü — P70 uzun akış sonu | {summary['latest_full_tokenizer_p70_final_rss_mib']:.3f} |

Bütün **4 MiB A3 ağırlıkları**, özgün A2 katsayıları, frekans dosyası erişimi, BPE kuralları, codec ve P20 sınır hesapları aynı native süreçte. Yeni codec dosyaları **{summary['codec_table_bytes']/2**20:.3f} MiB disk alanı** kullanır. P73'ün {summary['shared_frequency_table_bytes']/2**20:.3f} MiB frekans dosyaları ve P71 ağırlıkları salt okunur paylaşılır; kopyalanmadı.

Codec/frekans indeksleri ve kayıtları küçük dosya okumalarıyla alınır; tablolar bütünüyle RAM'e veya mmap'e yüklenmez. Codec sorgu önbelleği eklenmedi. Çalışma kümesi zorla boşaltılmadı. OS dosya önbelleği süreç RSS'ine dahil değildir; toplam makine RAM'i kıyası yapılmıyor. Bunlar sonlu test ölçümleridir; her büyüklükte girdi için bellek üst sınırı değildir.

## Kalan işler ve ölçüm kapsamı

**Bu native bileşen ölçümü tam tokenizer belleği değildir.** Python hâlâ A1 aday üretimini, P19 ham metin planını/korunmuş aralıkları, fiziksel yol tercihinin JSON serileştirilmesini ve sonuç nesnesinin birleştirilmesini yürütür. Metin/tip hata köprüsü ve özgün referans doğrulayıcı da Python tarafında.

P74 doğrulama köprüsü üretim yükleyicisi değildir. entries yalnız uzunluğu gereken akış için temsil edilir; bütün Python codec kayıt/Mapping API'sinin yerine geçen genel bir paket iddiası yoktur. Deney protokolünde çerçeve/batch sınırları bulunur. Kararlı yükleyici/seçim değişmedi. Tam Python+native sistem için <10 MiB veya hız kazancı iddiası yoktur; bu koşu hız kıyası değildir.

Tam hedef için kalan A1 ve P19 ham plan katmanlarının aynı davranışla bağımsız yürütülmesi gerekiyor. Bir sonraki yeni deney kalan bu bileşenlere odaklanmalı; başarılı A3/A2/codec hesaplarını yeniden tasarlamamalı.

## Koruma ve yeniden üretim

protocol-v1.json kaynak/veri/test dosyalarını, model/sözleşme kimliklerini, Rust derleyicisini ve komutunu sabitler. binary-v1.json yürütücünün özetini tutar. build.json dışa aktarım ve Unicode tablosu kökenini içerir. Kaynak katmanların hash'leri ve eski makbuzlar kapanışta tekrar doğrulandı.

P70/P71/P72/P73, P69'un 42 kaydı ve C: üzerindeki 323 korunan kaynak/artifact değişmedi. Bütün yeni deney, veri, derleme, sonuç ve geçici dosyalar V: üzerinde. C: tarafında yalnız küçük devam işaretçisi bulunur.
"""
with (BASE/"P74-NATIVE-CODEC-RAPORU.md").open("x",encoding="utf8") as f:f.write(report)
note=f"""# P74 devam noktası — tamamlandı

A3/A2 ile aynı Rust sürecine kodlanabilirlik, ID araması/yüzeyleri, BPE/morfoloji kodlama, bayt çözme ve P20 ortografik sınır kararı eklendi.
345127 ID,342815 morfoloji lookup,69729 BPE örneği,1112064 Unicode skaler,377 sınır örneği geçti.
2084 metin/67594 aday çağrısı; bütün sonuç/aday/puan/karar/ID/UTF8 izleri P59'a eşit.
Native son RSS {summary['native_final_rss_mib']:.6f} MiB; regresyon tepe {summary['native_regression_peak_rss_mib']:.6f}; bütün testler tepe maksimumu {peak:.6f}.
P73'ün 10 modülü değişmedi. Özgün 4 MiB A3 ağırlıkları bu süreçte.
Tam tokenizer hedefi hâlâ açık; son tam motor P70 91,05078125 MiB son/102,5390625 MiB tepe.
Python'da kalan: A1 aday üretimi,P19 ham plan/korunmuş aralıklar,tercih JSON serileştirmesi,sonuç birleştirme ve tip/metin köprüsü; ayrıca referans doğrulayıcı.
P74 üretim yükleyicisi değildir; hız kıyası yok. Bitmiş testleri yeniden çalıştırma.
Yeni deneyleri V:/TurkTokenizer/Deneyler altında kalan A1/P19 katmanlarına ayır. ID/model/sözlük/BPE/sınır sözleşmeleri ve eski makbuzlar korunacak.
"""
with (BASE/"DEVAM-NOKTASI-P74.md").open("x",encoding="utf8") as f:f.write(note)
assert not list(BASE.rglob("__pycache__"))
assert not any((BASE/"tmp").iterdir())
paths=sorted(q for q in BASE.rglob("*") if q.is_file() and q.name!="release-receipt.json")
write(BASE/"release-receipt.json",dict(stage="P74",files_sha256={q.relative_to(BASE).as_posix():sha(q) for q in paths},
 prior_receipts=p["prior_receipts"],full_tokenizer_target_achieved=False))
print(json.dumps(summary,ensure_ascii=False,indent=2))
