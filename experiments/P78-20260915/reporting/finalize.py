import sys,time,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from p78_support import *
def finish():
 protocol=verify_protocol();old=verify_old()
 docs={k:read(BASE/f"results/{k}-v1.json") for k in ["basics","pilot","regression","warm-stress"]}
 assert all(d["status"]=="PASS" for d in docs.values())
 r=docs["regression"];b=docs["basics"];w=docs["warm-stress"]
 assert r["documents"]==2084 and r["candidate_calls"]==67594 and r["all_outputs_exact"]
 assert r["memory"]["calls"]["rank_vectors"]==193977
 assert r["counters"]["forbidden_python_rule_calls"]==0
 assert r["counters"]["raw_analysis_checks"]==26064 and r["counters"]["raw_visited_nodes"]==758372
 assert r["counters"]["rule_surface_steps"]==69710768
 assert r["counters"]["raw_budget_stops"]==0 and w["stress_plan_calls"]==69
 assert not list((BASE/"tmp").iterdir())
 assert not list(BASE.rglob("__pycache__"))
 assert sha(BASE/"bin/a1_rules_v1.exe")==read(BASE/"binary-v1.json")["sha256"]
 peaks={k:max(d["memory"][p]["peak_rss_bytes"] for p in ["loaded","final"])/2**20 for k,d in docs.items()}
 n=r["memory"];prior=read(P77/"summary.json")
 summary=dict(stage="P78",selected_revision="v1",status="A1_RULES_AND_STATE_EXPANSION_INTEGRATED_EQUIVALENCE_PASS",
  completed_at=datetime.datetime.now().astimezone().isoformat(),full_tokenizer_under_10_mib_achieved=False,
  helper_test_counts=b["counts"],helper_native_calls=b["memory"]["calls"],regression_documents=2084,candidate_calls=67594,
  native_candidate_vectors=193977,score_values_compared=581931,a2_feature_values_compared=r["counters"]["a2_feature_values"],
  a2_logits_compared=r["counters"]["a2_logits"],native_calls=n["calls"],regression_counters=r["counters"],
  native_loaded_rss_mib=n["loaded"]["rss_bytes"]/2**20,native_final_rss_mib=n["final"]["rss_bytes"]/2**20,
  native_regression_peak_rss_mib=n["final"]["peak_rss_bytes"]/2**20,native_final_private_mib=n["final"]["private_bytes"]/2**20,
  native_phase_peaks_mib=peaks,native_all_phases_peak_rss_mib=max(peaks.values()),
  native_component_all_phases_under_10_mib=max(peaks.values())<10,
  warm_stress_cycles=3,warm_stress_plan_calls=69,new_rule_runtime_data_files=0,
  rule_static_source_bytes=(BASE/"src/rule_data.rs").stat().st_size,native_executable_bytes=(BASE/"bin/a1_rules_v1.exe").stat().st_size,
  shared_lexicon_disk_bytes=prior["shared_lexicon_disk_bytes"],a3_weights_bytes=4194304,
  latest_full_tokenizer_p70_final_rss_mib=91.05078125,latest_full_tokenizer_p70_peak_rss_mib=102.5390625,
  inherited_modules_unchanged=protocol["inherited_modules_unchanged"],protected_files=old,
  a1_contract_id=protocol["a1_contract_id"],a2_model_sha256=protocol["a2_model_sha256"],a3_manifest_sha256=protocol["a3_manifest_sha256"],
  closed_test_used=False,new_independent_accuracy_claim=False,no_working_set_trim=True,stable_selection_changed=False,
  full_output_equality_scope="Existing development/regression corpus, all result and candidate-score digests against frozen P59 reference; new raw and expansion checks against source.",
  remaining_python="DFS stack/seen/budget loop, raw analysis assembly/fingerprints, candidate projection, typed replay loop, result assembly and public runtime API.",
  development_failures=[p.name for p in sorted((BASE/"results").glob("development-*-failure-*.json"))])
 write(BASE/"summary.json",summary)
 report=f"""# P78 — A1 kuralları ve durum genişletmesi

## Sonuç
Donmuş P21 kurallarının geçiş, bağlam, koşul, sonraki ek ve son durum kontrolleri Rust'a taşındı. Bir arama durumunun seçenekleri artık tek Rust çağrısında işleniyor. Yeni kural, aday, ID veya model eklenmedi. Binary, seçili P21 yapılandırmasına bağlıdır (combined fonetik kolu, sabit bayraklar, allow_repeated=False); tarihsel farklı bayrak/kural kolları için genel bir uygulama değildir.

**Tam tokenizer için 10 MiB altı hedefi henüz tamamlanmadı.** Ölçülen RSS, yeni kuralları ve önceki P71–P77 parçalarını içeren Rust alt sürecine aittir. Python doğrulayıcı, arama yığını, aday projeksiyonu, replay döngüsü ve sonuç/API nesneleri dışarıdadır. Son tam motor ölçümü P70: son 91,05078125 MiB; tepe 102,5390625 MiB. Başlangıç referansı 228,734375 MiB idi.

## Eşitlik
- 64 sözcükten 1.916 erişilmiş durum; 260.818 sonraki-ek kontrolü.
- 750 farklı durumda bütün 752 etkin kayıt/MID seçeneği: **564.000 geçiş**, None/boş liste ayrımı, tüm çıktı sırası ve özellik değerleri. Aynı kapsamda bağlam ve tam/yerel kayıt kontrolleri.
- 1.432 telaffuz girdisi, 1.289 üç değerli koşul denemesi; 876 kaydın 16 sesli/ötümsüzlük kombinasyonu ve eksik bağlamı: 14.892 kontrol.
- 12 pilot; **2.084 mevcut regresyon metni / 67.594 aday çağrısı** geçti.
- 193.977 aday vektörü / 581.931 skor; {summary['a2_feature_values_compared']:,} A2 özellik değeri / {summary['a2_logits_compared']:,} logit eşit.
- 26.064 tam ham analiz / 758.372 ziyaret durumu / 0 bütçe durması eşit.
- {r['counters']['rule_attempts']:,} kural denemesi ve 69.710.768 yüzey adımının genişletme sayaçları eşit; geçerli dalların tüm geçiş/bağlam değerleri karşılaştırıldı.
- Taşınan Python kural yöntemlerine geri dönüş: **0**. Aynı süreçte 69 yoğun ham metin planı geçti.
- Tam sonuç, aday/puan/karar, ID ve UTF-8 eşitliği özgün P59 makbuzlarına karşı doğrulandı. Bunlar geliştirme/regresyon verileridir; kapalı TEST açılmadı, yeni bağımsız doğruluk iddiası yok.

Entegrasyon sırasında elenen her geçişin bütün tuple içeriği dışarı aktarılmaz; eleme aşaması sayaçları karşılaştırılır. Bu geçişlerin doğrudan değer kontrolleri yukarıdaki yardımcı testlerinde yapılmıştır. Sözdizimsel olarak geçersiz Python değerlerinin istisna sınıflarını taklit etmek bu dahili ABI'nin kabul ölçütü değildir.

## Rust süreci belleği
| Ölçüm | MiB |
|---|---:|
| Regresyon yükleme | {summary['native_loaded_rss_mib']:.6f} |
| Regresyon son RSS | {summary['native_final_rss_mib']:.6f} |
| Regresyon tepe RSS | {summary['native_regression_peak_rss_mib']:.6f} |
| Bütün sabit sürüm kontrollerinde tepe | {summary['native_all_phases_peak_rss_mib']:.6f} |
| Regresyon son özel bellek | {summary['native_final_private_mib']:.6f} |

Çalışma kümesi kırpılmadı. 4 MiB A3 ağırlıkları, sözlük ve codec dosyaları ölçülen süreç tarafından kullanılır. Büyük salt okunur veri dosyaları önceki deneylerden paylaşılır. Kural verisi 337.660 baytlık üretilmiş Rust kaynağıyla binary içine alınmıştır; bu kaynak boyutu RSS ölçümü değildir. Doğrulayıcı masrafları nedeniyle çalışma süresi hız karşılaştırması olarak sunulmaz.

Rust çekirdeği de bütün kontroller boyunca 10 MiB altında kalmadı: üçüncü stres döngüsünde 10,0546875 MiB tepe görüldü (sınırın 56 KiB üstü). Son RSS değerinin daha düşük olması bu tepeyi ortadan kaldırmaz.

## Koruma ve devam
P70–P77/P69 kayıtları ve C üzerindeki 323 korunan dosyanın SHA-256 değerleri değişmedi. P21 seçimi, 345.127 ID, sözlük, morfotaktik kurallar, ham sınırlar ve BPE sabit.

İlk geliştirme helper çalışması, referans nesnesinin eksik _cache başlangıcı nedeniyle durdu; hata kaydı korundu. Test düzeneği düzeltildi. Dört cümle ve geniş geliştirme testleri geçti; sonra v1 sabitlendi ve yayımlanacak binary/protokol altında yardımcı testler yeniden doğrulandı. Native kural kaynağı bu kontroller sırasında değiştirilmedi.

Ek salt okunur ağırlık analizi: 1.048.576 katsayının 59.788 tanesi pozitif sıfırdır. Bütün bitleri koruyan bitmap/sıra tablosu hesabı yalnızca 91.692 bayt (~89,54 KiB) tasarruf öngörür; bu bir RSS sonucu değildir ve binary içine uygulanmadı. Kayıt: reporting/weights-lossless-size-analysis.json. Arama belleği tasarım notu: reporting/next-dfs-memory-design.json.

Öncelik: DFS taşınmadan önce bellek payı açmak. reporting/weights-exponent-size-analysis.json, işaret/mantis bitlerini ve üs bitlerini kayıpsız ayrı saklama boyut hesabını içerir; henüz native uygulama veya RSS sonucu değildir.

Ardından uygulama parçası, donmuş DFS arama döngüsü ile ham analiz oluşturma ve kimlik hesaplamasıdır; ardından tipli replay ve aday projeksiyonu gelir. Kaynak haritası: reporting/next-a1-slice.json.

Dosyalar: protocol-v1.json, binary-v1.json, results/*-v1.json, summary.json ve release-receipt.json. Tüm deney/derleme/geçici dosyalar V diskindedir.
"""
 (BASE/"P78-NATIVE-KURAL-RAPORU.md").write_text(report,encoding="utf8")
 note=f"""# P78 — tamamlandı

Deney: V:\\TurkTokenizer\\Deneyler\\P78-20260915
Rapor: V:\\TurkTokenizer\\Deneyler\\P78-20260915\\P78-NATIVE-KURAL-RAPORU.md
Özet: summary.json; makbuz: release-receipt.json.

Geçiş/bağlam/predicate/local/next/final ve her durumun genişletmesi Rust'ta.
564000 doğrudan geçiş; 1432 telaffuz; 876 kayıt/14892 koşul kontrolü; 12 pilot ve2084 regresyon geçti.
67594 aday çağrısı;193977 vektör/581931 skor; bütün sonuç/ID/UTF8 eşit.
26064 tam ham analiz;758372 ziyaret;0 bütçe durması;69710768 yüzey adımı eşit.
Taşınan Python yöntemine dönüş0; aynı süreçte69 stres planı geçti.
Native son RSS {summary['native_final_rss_mib']:.6f}; regresyon tepe {summary['native_regression_peak_rss_mib']:.6f}; bütün sabit kontroller tepe {summary['native_all_phases_peak_rss_mib']:.6f} MiB.
Native stres tepesi de10MiB sınırını56KiB aştı; önce bellek payı açılmalı. reporting/weights-exponent-size-analysis.json yalnızca kayıpsız temsil boyut hesabıdır, henüz uygulanmadı.
Tam tokenizer <10 MiB hedefi halen açık; son tam P70 91.05078125/102.5390625 MiB son/tepe.
Python DFS/ham sonuç/fingerprint/aday projeksiyonu/typed replay döngüsü/sonuçAPI kalır.
Sonraki kaynak haritası reporting/next-a1-slice.json. Üretim load_selected değiştirilmedi.
Bu sürüm kontrollerini yeniden çalıştırma; protokol, sonuçlar, tüm geçmiş ve makbuzlar korunmalı.
Kapalı TEST/yeni bağımsız doğruluk veya hız iddiası yok. Tüm yeni çıktılar V diskinde.
"""
 (BASE/"DEVAM-NOKTASI-P78.md").write_text(note,encoding="utf8")
 paths=sorted(p for p in BASE.rglob("*") if p.is_file() and p.name!="release-receipt.json")
 write(BASE/"release-receipt.json",dict(stage="P78",files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in paths},file_count=len(paths),total_bytes=sum(p.stat().st_size for p in paths),protected_files=old,protocol_sha256=sha(BASE/"protocol-v1.json"),binary_sha256=sha(BASE/"bin/a1_rules_v1.exe")))
 print("P78 FINISH PASS",len(paths),"files",sum(p.stat().st_size for p in paths),"bytes",flush=True)
 print(json.dumps({k:v for k,v in summary.items() if "rss_mib" in k},ensure_ascii=False),flush=True)
if __name__=="__main__":finish()
