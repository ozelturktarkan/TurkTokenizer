import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p72_common_v2 import *
from p60_support import corpus,reference_rows
p=verify_protocol();old=verify_old();supp=read(BASE/"protocol-harness-v2.json")
assert sha(BASE/"protocol-v1.json")==supp["prior_protocol_sha256"]
assert sha(BASE/"bin/features_v1.exe")==supp["binary_sha256"]
for name,value in supp["harness_files_sha256"].items():assert sha(BASE/name)==value,name
assert sha(BASE/"results/unicode-v1.json")==supp["unicode_result_sha256"]
u=read(BASE/"results/unicode-v1.json");pilot=read(BASE/"results/pilot-v1.json");r=read(BASE/"results/regression-v1.json")
assert u["status"]==pilot["status"]==r["status"]=="PASS"
assert u["cases"]==3360482 and pilot["synthetic_vectors"]==420 and pilot["counters"]["candidate_vectors"]==113
assert r["documents"]==2084 and r["candidate_calls"]==67594 and r["all_outputs_exact"]
rows=[json.loads(line) for line in (BASE/"results/regression-v1.jsonl").read_text(encoding="utf8").splitlines()]
docs=corpus();expected=reference_rows()
assert [row["id"] for row in rows]==[d["id"] for d in docs]
for row in rows:
    e=expected[row["id"]]
    assert row["result_sha256"]==e["result_sha256"] and row["candidate_scores_sha256"]==e["candidate_scores_sha256"]
    assert row["occurrences"]==e["occurrences"] and row["ids_equal"] and row["utf8_equal"]
assert sum(row["occurrences"] for row in rows)==67594
assert rows[-1]["native_vectors"]==r["counters"]["candidate_vectors"]
m=r["memory"];final=m["final"]
summary=dict(stage="P72",status="COMPONENT_EQUIVALENCE_PASS",unicode_checks=u["cases"],pilot_actual_vectors=113,synthetic_vectors=420,
    regression_documents=2084,candidate_calls=67594,native_candidate_vectors=r["counters"]["candidate_vectors"],feature_indices_compared=r["counters"]["feature_indices"],
    scalar_sums_compared=3*r["counters"]["candidate_vectors"],native_loaded_rss_mib=m["loaded"]["rss_bytes"]/2**20,
    native_final_rss_mib=final["rss_bytes"]/2**20,native_peak_rss_mib=final["peak_rss_bytes"]/2**20,native_final_private_mib=final["private_bytes"]/2**20,
    native_component_peak_under_10_mib=final["peak_rss_bytes"]<10*2**20,
    native_all_phases_peak_rss_mib=max(z["memory"]["final"]["peak_rss_bytes"] for z in (u,pilot,r))/2**20,
    full_tokenizer_under_10_mib_achieved=False,latest_full_tokenizer_p70_final_rss_mib=read(P70/"summary.json")["long_stream_final_rss_mib"],
    scope=m["scope"],protected_files=old,a1_contract_id=p["a1_contract_id"],a2_model_sha256=p["a2_model_sha256"],a3_manifest_sha256=p["a3_manifest_sha256"],
    source_binary_and_prior_receipts_verified=True,no_working_set_trim=True,closed_test_used=False,new_accuracy_claim=False,stable_selection_changed=False,
    speed_benchmark_performed=False,all_experiment_files_on_v=True)
write(BASE/"summary.json",summary)
report=f"""# P72 — Yerel A3 özellik çıkarımı ve puan toplama

**Bileşen eşitliği geçti. Tam tokenizer için 10 MiB hedefi henüz sağlanmadı.**

P72, P71'deki özgün float32 toplama işlemini koruyup A3 özellik çıkarımını aynı Rust yürütücüsüne ekledi. Türkçe normalleştirme, Unicode 14.0.0 işlemleri, kanonik JSON yolunu okuma, bütün yerel/bağlam özellikleri, CRC32, indeks sıralama/tekilleştirme ve toplam/yerel/bağlam puanları native süreçte çalışır.

## Doğrulama

- **3.360.482 Unicode kontrolü**: bütün Unicode skalerleri tek başına ve iki sigma bağlamında; kanonik ayrışmalar, Hangul birleşimi, işaret sırası ve ek diziler. Türkçe lower ve ilk karakter isupper sonuçları özgün Python 3.11.9 ile aynı.
- Mevcut 12 özel durumdaki **113 gerçek aday**, ayrıca **420** JSON kaçış/bağlam/noktalama denemesi geçti.
- Eski geliştirme/regresyon verisindeki **2.084 metin / 67.594 aday çağrısı** geçti.
- Bu akışta **{summary['native_candidate_vectors']:,} aday özellik dizisi**, **{summary['feature_indices_compared']:,} indeks** ve **{summary['scalar_sums_compared']:,} float32 puan** karşılaştırıldı. Tam yerel/bağlam CRC32 dizileri de karşılaştırıldı.
- Native puanlar sonraki Python seçim/güven/kodlama akışına verildi. Tam aday/puan/karar izleri, sonuç nesneleri, token ID'leri ve UTF-8 geri dönüşleri eski P59 referansıyla eşleşti.
- Kapalı TEST kullanılmadı. Bunlar davranış eşitliği/regresyon denetimleridir; yeni bağımsız doğruluk ölçümü değildir.

## Bellek ve kapsam

| Ölçüm | MiB |
|---|---:|
| P72 native yükleme RSS | {summary['native_loaded_rss_mib']:.3f} |
| P72 native son RSS | {summary['native_final_rss_mib']:.3f} |
| P72 native süreç tepe RSS | {summary['native_peak_rss_mib']:.3f} |
| P72 bütün kontrol süreçlerinin en yüksek tepe RSS değeri | {summary['native_all_phases_peak_rss_mib']:.3f} |
| P72 native son özel bellek | {summary['native_final_private_mib']:.3f} |
| P70 tam tokenizer uzun akış son RSS | {summary['latest_full_tokenizer_p70_final_rss_mib']:.3f} |

P72 native süreç özgün **4 MiB A3 ağırlıklarının tamamını** içerir. Çalışma kümesi zorla boşaltılmadı. Son ve tepe RSS, tek tam regresyon geçişindeki sonlu gözlemlerdir; her girdi için genel bir üst sınır değildir.

**Aday üretimi, A3 seçim/kanıt düzenleme, A2 güven kapısı, kodlama ve Python doğrulayıcı bu native ölçümüne dahil değildir.** Bu nedenle P72 sayısı P70/P69 tam tokenizer sayısıyla eşdeğer kapsamda değildir. Python ile native bileşenin birlikte çalıştığı tüm sistem için <10 MiB iddiası yoktur. P72 kararlı girişe kurulmadı.

Hız deneyi yapılmadı; karşılaştırma ve iz toplama süresini üretim hızı diye kullanma. P70'in kısa tekrarlı kıyasında analiz süresi yaklaşık 5,02 katına çıkmıştı; P72 bu maliyetin tüm motor düzeyinde giderildiğini kanıtlamaz.

## Kayıtlar ve koruma

protocol-v1.json native kaynakları ve ilk çalıştırıcıyı dondurur. İlk izole başlatmada betik yolu eksikti; derleme/doğrulama başlamadan düzeltildi. İlk pilotta yardımcı common adı donmuş proje modülüyle çakıştı; native çağrı başlamadan durdu. protocol-harness-v2.json yardımcı modül adının ayrı sürümde düzeltilmesini kaydeder. İlk dosyalar/loglar, başarılı Unicode sonucu ve aynı native ikili korundu; yeniden derlenmedi.

P70/P71 makbuzları, P69 ve C: üzerinde korunan eski kaynaklar yeniden SHA-256 ile doğrulandı. P21 model, sözlük, aday, ID ve ham sınır değerleri değişmedi. Deneyin kaynakları, derleme/geçici dosyaları ve kayıtları V: üzerinde.

## Devam

Tam <10 MiB hedefi için kalan seçim/kanıt, A2 ve aday/kodlama katmanlarının aynı sözleşmeyle bağımsız yürütülmesi gerekir. Sonraki yeni deneyde önce A3 karar/kanıt ve A2 sayısal akışını incele; ölçüme dahil olmayan parçaları bellekte yokmuş gibi sayma. P70/P71/P72 bitmiş denetimlerini sebepsiz yeniden çalıştırma.
"""
with (BASE/"P72-NATIVE-OZELLIK-RAPORU.md").open("x",encoding="utf8") as f:f.write(report)
note=f"""# P72 devam noktası

P72 yerel A3 özellik çıkarımı + özgün ağırlık toplama bileşeni doğrulandı.
Unicode 3.360.482 kontrol; 2.084 metin / 67.594 aday çağrısı; {summary['native_candidate_vectors']} özellik dizisi ve {summary['scalar_sums_compared']} puan birebir eşleşti.
Native son RSS {summary['native_final_rss_mib']:.6f} MiB; tepe {summary['native_peak_rss_mib']:.6f} MiB. Özgün 4 MiB ağırlıklar dahil.
Bu tam tokenizer değildir. Aday üretimi, A3 karar/kanıt düzenleme, A2 ve kodlama Python'da; doğrulayıcı ayrı.
Son tam motor ölçümü P70: 91,05078125 MiB son / 102,5390625 MiB tepe RSS. <10 MiB hedefi açık.
A1/A2/A3/P21/P67 değerleri ve seçimi değişmedi. Kapalı TEST açılmadı. Eski geliştirme verisinde eşitlik, yeni doğruluk iddiası yok.
P72 ilk pilotun yardımcı modül adı çakışması ve v2 düzeltmesi ayrı protokol/loglarda korundu; native v1 hiç değişmedi.
Sonraki yeni deney kalan karar/kanıt ve A2 akışının native doğrulanması olabilir; aday ve codec de taşınmadan tam motor hedefi sağlanmış sayılmaz.
Yeni deney/veri/geçici dosyalar V:/TurkTokenizer/Deneyler altında; bitmiş deneyleri tekrar çalıştırma.
"""
with (BASE/"DEVAM-NOKTASI-P72.md").open("x",encoding="utf8") as f:f.write(note)
files=[p for p in BASE.rglob("*") if p.is_file() and p.name!="release-receipt.json"]
write(BASE/"release-receipt.json",dict(stage="P72",files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in sorted(files)},
    prior_receipts={s:sha(b/"release-receipt.json") for s,b in (("P70",P70),("P71",P71))},full_tokenizer_target_achieved=False))
print(json.dumps(summary,ensure_ascii=False,indent=2))
