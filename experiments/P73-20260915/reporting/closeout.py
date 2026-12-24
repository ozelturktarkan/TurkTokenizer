import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p73_support import *
from p60_support import corpus,reference_rows
p=verify_protocol();old=verify_old();b=read(BASE/"results/basics-v1.json");pilot=read(BASE/"results/pilot-v1.json");r=read(BASE/"results/regression-v1.json")
assert b["status"]==pilot["status"]==r["status"]=="PASS"
assert b["table_records"]=={"words":64417,"paths":58250} and b["math_values"]==45054 and b["uppercase_cases"]==2224134
assert pilot["synthetic"]=={"rank_cases":212,"gate_branch_cases":48}
assert r["documents"]==2084 and r["candidate_calls"]==67594 and r["all_outputs_exact"]
assert r["memory"]["calls"]["rank_vectors"]==193977
build=read(BASE/"data/build.json")
assert build["model_sha256"]==p["a2_model_sha256"]
assert build["frequency_sha256"]==sha(SOURCE/"results_architecture_p21/full-frequencies.json")
assert sha(BASE/"bin/a23_v1.exe")==read(BASE/"binary-v1.json")["sha256"]
assert sha(Path("C:/Windows/System32/ucrtbase.dll"))==p["ucrt_sha256"]
assert sha(Path(sys.base_prefix)/"python311.dll")==p["python_math_sha256"]
for name in ("numeric.rs","unicode14_data.rs"):assert (BASE/"src"/name).read_bytes()==(P72/"src"/name).read_bytes()
assert (BASE/"src/features.rs").read_text(encoding="utf8")== (P72/"src/features.rs").read_text(encoding="utf8").replace("fn path(key:","pub fn path(key:")
assert (BASE/"src/unicode.rs").read_text(encoding="utf8").startswith((P72/"src/unicode.rs").read_text(encoding="utf8"))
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
summary=dict(stage="P73",status="A3_A2_COMPONENT_EQUIVALENCE_PASS",full_tokenizer_under_10_mib_achieved=False,
 regression_documents=2084,candidate_calls=67594,native_candidate_vectors=193977,score_values_compared=193977*3,
 native_calls=m["calls"],a2_feature_values_compared=r["counters"]["a2_feature_values"],a2_logits_compared=r["counters"]["a2_logits"],
 table_records=122667,math_values_checked=45054,uppercase_checks=2224134,synthetic_rank_cases=212,gate_branch_cases=48,
 native_loaded_rss_mib=m["loaded"]["rss_bytes"]/2**20,native_final_rss_mib=end["rss_bytes"]/2**20,
 native_regression_peak_rss_mib=end["peak_rss_bytes"]/2**20,native_final_private_mib=end["private_bytes"]/2**20,
 native_all_phases_peak_rss_mib=peak,native_component_all_phases_under_10_mib=peak<10,
 latest_full_tokenizer_p70_final_rss_mib=read(P70/"summary.json")["long_stream_final_rss_mib"],
 frequency_table_bytes=sum((BASE/"data"/(k+".bin")).stat().st_size for k in ("words","paths")),a3_weights_bytes=4194304,
 scope=m["scope"],outside_native=["Frozen A1 candidate generation","Python JSON serialization of physical-path preference data","Codec encodability queries","Raw input planning and boundaries","Token encoding/decoding","Python reference verifier"],
 a1_contract_id=p["a1_contract_id"],a2_model_sha256=p["a2_model_sha256"],a3_manifest_sha256=p["a3_manifest_sha256"],
 protected_files=old,model_changed=False,closed_test_used=False,new_accuracy_claim=False,stable_selection_changed=False,
 no_working_set_trim=True,production_loader=False,speed_benchmark_performed=False,all_experiment_files_on_v=True)
write(BASE/"summary.json",summary)
report=f"""# P73 — Yerel A3 karar ve A2 güven hesapları

**A3/A2 bileşeninin eşitlik kontrolleri geçti. Tam tokenizer için 10 MiB hedefi hâlâ açık.**

P72 özellik çıkarımı ve float32 puan toplama korunarak aynı Rust yürütücüsüne aday tekilleştirme/tercih sırası, seçim, olasılık, bağlam kanıtı, ad belirsizliği, A2 özellikleri, logit, risk ve kabul/red hesabı eklendi.

## Doğrulama

- **2.084 eski geliştirme/regresyon metni / 67.594 aday çağrısı** geçti.
- **193.977 adayın 581.931 toplam/yerel/bağlam puanı** ve tam A3 kararı birebir eşleşti.
- **{summary['a2_feature_values_compared']:,} A2 özellik değeri ve {summary['a2_logits_compared']:,} logit** float64 bitleriyle karşılaştırıldı. A2'nin kabul/red sonucu, nedeni, risk ve eşik değerleri de eşit.
- Native kararlar tam Python akışında kullanıldı. Sonuç nesneleri, tüm aday/puan/karar izleri, token ID'leri ve UTF-8 geri dönüşleri eski P59 referansına eşit.
- **122.667 frekans kaydı**: yeni ikili dosyaların özgün değer ve sıra denetimine ek olarak native okuyucuyla her anahtar sorgulandı.
- **45.054 exp/log/log1p sonucu**, **2.224.134 Unicode isupper kontrolü**, **212 seçim senaryosu** ve **48 A2 karar dalı** geçti.
- Kapalı TEST açılmadı. Bu sonuç mevcut geliştirme/regresyon verisinde davranış eşitliğidir; yeni bağımsız doğruluk ölçümü değildir.

## Bellek

| Ölçüm | MiB |
|---|---:|
| Native yükleme RSS | {summary['native_loaded_rss_mib']:.3f} |
| Native tam regresyon son RSS | {summary['native_final_rss_mib']:.3f} |
| Native tam regresyon tepe RSS | {summary['native_regression_peak_rss_mib']:.3f} |
| Native son özel bellek | {summary['native_final_private_mib']:.3f} |
| Bütün native test süreçlerinin en yüksek tepe RSS'i | {peak:.3f} |
| Son tam tokenizer ölçümü — P70 uzun akış sonu | {summary['latest_full_tokenizer_p70_final_rss_mib']:.3f} |

Native süreç bütün **4 MiB A3 ağırlıklarını**, özgün A2 katsayılarını/eşiğini ve frekans okuma işini içerir. Frekans dosyaları toplam **{summary['frequency_table_bytes']/2**20:.3f} MiB disk alanı** kullanır; indeksler ve kayıtlar küçük dosya okumalarıyla alınır, tüm tablo RAM'e veya mmap'e açılmaz. Çalışma kümesi zorla boşaltılmadı. İşletim sisteminin dosya önbelleği süreç RSS'ine dahil değildir; bu toplam makine RAM'i kıyası değildir. Ölçümler sonlu test gözlemleridir, her büyüklükte girdi için üst sınır değildir.

## Native dışında kalanlar

Python hâlâ donmuş A1 aday üretimini, fiziksel aday parçalarının tercih metni için JSON serileştirilmesini, codec kodlanabilirlik sorgusunu, ham metin planı/sınırları ve token kodlama/çözmeyi yürütür. Ayrıca bu deneyin doğrulama köprüsü özgün Python referansını da çalıştırır.

**Dolayısıyla native bileşen belleği tam tokenizer belleği değildir.** Doğrulama köprüsü üretim yükleyicisi olarak sunulmaz. P73'ün bütün Python+native sistemi için <10 MiB veya P70'e göre hız kazancı iddiası yoktur. Kararlı yükleyici/seçim değiştirilmedi.

## Kaynak ve model koruması

A1/A2/A3 sözleşme kimlikleri summary.json ve protocol-v1.json içinde. P72 puan toplama ve Unicode tabloları bayt düzeyinde aynı; özellik çıkarımındaki tek değişiklik mevcut yol okuyucusunun görünürlüğü. A2 katsayıları/eşiği ve bütün frekans değerleri özgün ikili sayılarla taşındı; yeniden eğitim veya ayar seçimi yok.

Windows C matematik işlemleri ucrt üzerinden çağrılır; sürümün dosya SHA-256 özeti, Python yerleşik math modülünü taşıyan python311.dll özeti, Rust derleyici sürümü/komutu ve ikili özetleri kaydedildi. İlk ortam kaydı ayrı math.pyd varsayımı nedeniyle protokol/derleme başlamadan durdu; yerleşik modül bilgisiyle düzeltildi. İlk taslak ve açıklama korunur. Native ilk derleme ve bütün temel/pilot/regresyon kontrolleri geçti.

P70/P71/P72/P69 makbuzları ve C: üzerindeki 323 korunan kaynak/artifact dosyası doğrulandı. Yeni deneyin bütün kaynak, veri, derleme ve geçici dosyaları V: üzerinde.

## Devam

Tam <10 MiB hedefi için kalan A1, ham metin planı/sınırları ve codec aynı sözleşmeyle bağımsız yürütülmeli. Sonraki yeni deneyi bu kalan katmanlardan birine ayır; başarılı A3/A2 hesaplarını yeniden tasarlama, eski testleri sebepsiz tekrar çalıştırma.
"""
with (BASE/"P73-NATIVE-A23-RAPORU.md").open("x",encoding="utf8") as f:f.write(report)
note=f"""# P73 devam noktası

P73 tamamlandı: native A3 seçim/kanıt/ad belirsizliği ve A2 özellik/logit/risk/kabul-red.
2.084 metin / 67.594 aday çağrısı; 193.977 adayın 581.931 puanı, {summary['a2_feature_values_compared']} A2 özellik değeri ve {summary['a2_logits_compared']} logit birebir eşit.
Native son RSS {summary['native_final_rss_mib']:.6f} MiB; regresyon tepe {summary['native_regression_peak_rss_mib']:.6f} MiB; bütün süreçlerin tepe maksimumu {peak:.6f} MiB.
Özgün 4 MiB A3 ağırlıkları, A2 katsayıları ve disk frekans okumaları bu süreçte.
Tam tokenizer <10 MiB hedefi açık; son tam motor ölçümü P70 91,05078125 MiB son / 102,5390625 MiB tepe.
Native dışında: A1 aday üretimi, fiziksel yol tercihi JSON serileştirmesi, codec kodlanabilirliği, ham metin planı/sınırlar, kodlama/çözme ve Python referans doğrulayıcı.
P73 köprüsü bir doğrulama aracıdır, üretim yükleyicisi değildir. Hız kıyası yapılmadı.
Modeller/ID/sözlük/P21/P67 seçimi sabit; kapalı TEST açılmadı. Mevcut veride eşitlik, yeni doğruluk iddiası yok.
Protokol, temel/pilot/tam regresyon sonuçları, rapor ve makbuz bu klasörde; bitmiş testleri tekrar çalıştırma.
Sonraki yeni deney kalan A1/codec/ham sınır katmanlarına odaklanmalı; bütün yeni dosyalar V:/TurkTokenizer/Deneyler altında.
"""
with (BASE/"DEVAM-NOKTASI-P73.md").open("x",encoding="utf8") as f:f.write(note)
paths=sorted(q for q in BASE.rglob("*") if q.is_file() and q.name!="release-receipt.json")
write(BASE/"release-receipt.json",dict(stage="P73",files_sha256={q.relative_to(BASE).as_posix():sha(q) for q in paths},
 prior_receipts={s:sha(b/"release-receipt.json") for s,b in [("P70",P70),("P71",P71),("P72",P72)]},full_tokenizer_target_achieved=False))
print(json.dumps(summary,ensure_ascii=False,indent=2))
