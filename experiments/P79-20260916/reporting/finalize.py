import sys,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from p79_support import *
def finish():
 protocol=verify_protocol();old=verify_old()
 docs={k:read(BASE/f"results/{k}-v1.json") for k in ["basics","pilot","regression","warm-stress","performance"]}
 assert all(d["status"]=="PASS" for d in docs.values())
 r=docs["regression"];b=docs["basics"];w=docs["warm-stress"];perf=docs["performance"];c=r["counters"];n=r["memory"]
 assert r["documents"]==2084 and r["candidate_calls"]==67594 and r["all_outputs_exact"]
 assert n["calls"]["rank_vectors"]==193977 and c["a2_feature_values"]==3263952 and c["a2_logits"]==61584
 assert c["forbidden_python_a1_calls"]==0 and c["native_live_histories_after"]==0
 assert c["raw_analysis_checks"]==26064 and c["raw_visited_nodes"]==758372 and c["raw_budget_stops"]==0
 assert w["stress_plan_calls"]==69 and len(perf["rows"])==10 and perf["all_outputs_exact"]
 assert b["counts"]==dict(json_quote_sha256=537,raw_default_cases=86,budget_comparisons=288,budget_stops=184,replay_paths=242,replay_controls=189)
 assert read(BASE/"reporting/source-audit.json")["status"]=="PASS"
 assert sha(BASE/"bin/a1_search_v1.exe")==read(BASE/"binary-v1.json")["sha256"]
 assert not list((BASE/"results").glob("*failure-v1.json"))
 assert not list((BASE/"tmp").iterdir()) and not list(BASE.rglob("__pycache__"))
 peaks={k:d["memory"]["final"]["peak_rss_bytes"]/2**20 for k,d in docs.items()}
 prior=read(P78/"summary.json")
 for key in AUDIT_KEYS:assert c["native_rule_"+key]==prior["regression_counters"]["rule_"+key],key
 summary=dict(stage="P79",selected_revision="v1",status="EQUIVALENCE_PASS_PERFORMANCE_REGRESSION_NOT_PROMOTED",
  completed_at=datetime.datetime.now().astimezone().isoformat(),full_tokenizer_under_10_mib_achieved=False,
  user_decision="Dense f32 weights/arithmetic unchanged; no bit packing or reconstruction. Continue Python-to-Rust migration and measure correctness, memory and CPU.",
  helper_test_counts=b["counts"],regression_documents=2084,candidate_calls=67594,native_candidate_vectors=193977,score_values_compared=581931,
  a2_feature_values_compared=c["a2_feature_values"],a2_logits_compared=c["a2_logits"],native_calls=n["calls"],regression_counters=c,
  native_loaded_rss_mib=n["loaded"]["rss_bytes"]/2**20,native_final_rss_mib=n["final"]["rss_bytes"]/2**20,
  native_regression_peak_rss_mib=n["final"]["peak_rss_bytes"]/2**20,native_final_private_mib=n["final"]["private_bytes"]/2**20,
  native_phase_peaks_mib=peaks,native_all_phases_peak_rss_mib=max(peaks.values()),native_component_all_phases_under_10_mib=max(peaks.values())<10,
  p78_native_final_rss_mib=prior["native_final_rss_mib"],p78_native_all_phases_peak_rss_mib=prior["native_all_phases_peak_rss_mib"],
  warm_stress_cycles=3,warm_stress_plan_calls=69,benchmark_median=perf["median"],benchmark_reference_over_native=perf["reference_over_native"],
  component_benchmark_scope=perf["component"],not_whole_tokenizer_benchmark=True,performance_upgrade_accepted=False,
  word_wall_overhead_percent=(1/perf["reference_over_native"]["wall_seconds"]-1)*100,word_cpu_overhead_percent=(1/perf["reference_over_native"]["total_cpu_seconds"]-1)*100,
  next_action="Profile/reduce native word-analysis copying/allocation; run the component benchmark before another expensive full regression, then continue remaining projection/API migration. Keep dense f32 unchanged.",
  retained_context_field_fraction=c["native_context_fields_retained"]/c["native_context_fields_generated"],
  native_executable_bytes=(BASE/"bin/a1_search_v1.exe").stat().st_size,shared_lexicon_disk_bytes=prior["shared_lexicon_disk_bytes"],
  a3_weights_bytes=4194304,weights_packing_used=False,weights_sha256=protocol["raw_weights_sha256"],weight_loading_unchanged=True,
  latest_full_tokenizer_p70_final_rss_mib=91.05078125,latest_full_tokenizer_p70_peak_rss_mib=102.5390625,
  inherited_modules_unchanged=protocol["inherited_modules_unchanged"],protected_files=old,
  a1_contract_id=protocol["a1_contract_id"],a2_model_sha256=protocol["a2_model_sha256"],a3_manifest_sha256=protocol["a3_manifest_sha256"],
  closed_test_used=False,new_independent_accuracy_claim=False,no_working_set_trim=True,stable_selection_changed=False,
  remaining_python="Surface/functional candidate projection and typed filtering/dedup cache, path preference serialization, sentence result assembly, public loader/API adapter. The validation harness also retains the reference Python model and is excluded from native RSS.",
  development_failures_preserved=["logs/compile-development-001.log","results/development-basics-failure-001.json"],
  source_audit_sha256=sha(BASE/"reporting/source-audit.json"))
 write(BASE/"summary.json",summary)
 pm=perf["median"]["python_reference"];nm=perf["median"]["rust_native"];speed=perf["reference_over_native"]
 report=f"""# P79 — Rust araması ve tipli yol denetimi

## Sonuç
Kullanıcının kararı uygulandı: **4 MiB yoğun f32 ağırlıkları ve bütün hesapları değişmedi; bit paketleme veya yeniden birleştirme yapılmadı.**
**Doğruluk kontrolleri geçti, fakat bu sürüm performans iyileştirmesi olarak kabul edilmedi.** Kelime analizi medyanda %{summary["word_wall_overhead_percent"]:.2f} daha uzun sürdü ve %{summary["word_cpu_overhead_percent"]:.2f} daha fazla CPU kullandı. Native süreç belleği de P78 gözlemlerinden yüksek. Kararlı yükleyici değişmedi.

DFS arama yığını, görülmüş durumlar, bütçe duruşları, bulunan analizlerin sıralanması, ham analiz/iz/kimlik üretimi ve tipli replay döngüsü Rust'a taşındı. Replay, seçilen ek dizisini kurallardan yeniden geçirerek olay dizisini doğrular.

Dallar ortak geçmişi paylaşır. Tam yerel kural kontrolünden sonra, geçmiş bağlamında sonraki/son denetimlerin kullandığı alanlar tutulur. Görülmüş durum anahtarı özgün motorunkiyle aynıdır; hash çakışması eşitlik kontrolünü atlamaz. Satır/MID/çıktı sırası ve bütçe eşitsizlikleri korundu.

## Doğruluk ve kapsam
- 537 JSON kaçış/SHA-256 kontrolü; 86 tam ham analiz.
- 288 farklı alt bütçe karşılaştırması, bunların 184'ünde duruş. Seçili 20.000 düğüm/256 aday/20 adım sınırları değişmedi; bu kontroller ayrı referans nesnesinde yapıldı.
- 242 replay yolu ve 189 eksik/geçersiz girdi kontrolü.
- 12 pilot; **2.084 mevcut regresyon belgesi, 67.594 aday çağrısı** geçti.
- 193.977 aday vektörü / 581.931 skor; 3.263.952 A2 özellik değeri / 61.584 logit eşit.
- 26.064 tam ham analiz / 758.372 ziyaret / 0 bütçe durması eşit; **{c['replay_checks']:,} tipli replay** karşılaştırması geçti.
- 121.161.329 kural denemesi ve 69.710.768 yüzey adımı dahil bütün aşama sayaçları P78 kaydıyla eşit.
- Taşınmış Python yardımcılarına geri dönüş **0**; işlem sonunda canlı geçmiş düğümü **0**.
- Aynı Rust sürecinde bütün bileşenler ısındıktan sonra 69 ham metin stres planı geçti.
- Tam sonuç, aday/puan/karar, token ID ve UTF-8 karşılaştırmaları özgün P59 referansıyla eşit. Bunlar geliştirme/regresyon verileridir; kapalı TEST açılmadı, yeni bağımsız doğruluk ölçümü yapılmadı.

## CPU ve süre: yalnızca kelime morfolojisi
64 mevcut yardımcı sözcük, her örnekte iki tur; 5 çift ölçümde çalışma sırası değiştirildi. Süreçler ısıtıldı, referans ham analiz önbelleği her kelimeden önce temizlendi. Referans, derlenmiş geçiş yardımcısını kullanan optimized_p68'dir. Eşitlik kontrolleri zamanlama dışında yapıldı.

| 128 kelime çağrısı için medyan | Python referans | Rust + Python iletişim katmanı |
|---|---:|---:|
| Geçen süre, saniye | {pm['wall_seconds']:.6f} | {nm['wall_seconds']:.6f} |
| Toplam CPU, saniye | {pm['total_cpu_seconds']:.6f} | {nm['total_cpu_seconds']:.6f} |

Bu örneklerde Rust geçen süreyi %{summary["word_wall_overhead_percent"]:.2f}, toplam CPU süresini %{summary["word_cpu_overhead_percent"]:.2f} artırdı. Geçen süre oranı **{speed['wall_seconds']:.2f}×**, CPU oranı **{speed['total_cpu_seconds']:.2f}×** (referans / Rust). Rust sütunu alt süreç CPU'suna Python iletişim katmanını, boru iletişimini, JSON çözümlemeyi ve sayaçları dahil eder. Bütün örnekler performance-v1.json içindedir.

**Bu ölçüm bütün tokenizer hızını veya yükleme süresini göstermez.** A3/A2 puanlama, aday projeksiyonu ve cümle sonucu kurma zamanlamaya dahil değildir. Ağırlık temsili zaten değişmedi; bu hız oranı ağırlık optimizasyonu değildir.

## Bellek
| Rust alt süreci | MiB |
|---|---:|
| Regresyon yükleme | {summary['native_loaded_rss_mib']:.6f} |
| Regresyon son RSS | {summary['native_final_rss_mib']:.6f} |
| Regresyon tepe RSS | {summary['native_regression_peak_rss_mib']:.6f} |
| Bütün sabit v1 kontrollerindeki tepe | {summary['native_all_phases_peak_rss_mib']:.6f} |
| Regresyon son özel bellek | {summary['native_final_private_mib']:.6f} |

P78'de Rust son RSS 9,44921875 MiB, bütün kontrollerde tepe 10,0546875 MiB idi. P79 daha fazla işi bu sürece aldı. Bu ayrı koşuların bellek değerleri tek başına kontrollü bir bellek kazancı/kaybı ölçümü değildir. Çalışma kümesi kırpılmadı; 4 MiB ağırlık dosyasının tamamı yüklendi. Yeni kaynak/binary boyutu RSS ile aynı şey değildir. Salt okunur PE incelemesi exe boyutunda 106 KiB artış ve ek bcryptprimitives.dll yüklemesi gösterdi; bu DLL için eşlenen imaj boyutu 688 KiB ölçüldü. Bu değer RSS ayrıştırması değildir. Ayrıntı: reporting/BELLEK-INCELEMESI.md.

Yerel denetimi geçip geçmişe eklenen adımlardaki {c['native_context_fields_generated']:,} bağlam alanının {c['native_context_fields_retained']:,} tanesi geçmişlerde tutuldu (%{summary['retained_context_field_fraction']*100:.2f}); bu bir bayt/RSS tasarruf oranı değildir. En fazla {c['native_max_live_histories']} canlı geçmiş düğümü, {c['native_max_stack']} bekleyen arama/replay durumu ve {c['native_max_seen']} görülmüş durum ölçüldü.

**Tam tokenizer için 10 MiB altı hedefi henüz tamamlanmadı.** Bu tabloda Python referans/doğrulayıcı, kalan aday projeksiyonu, cümle/API nesneleri yoktur. Son tam motor ölçümü P70: son 91,05078125 MiB; tepe 102,5390625 MiB. Başlangıç referansı 228,734375 MiB idi.

## Koruma ve devam
P70–P78/P69 makbuzları ve C üzerindeki 323 korunan dosya doğrulandı. P21 sözlük/kuralları, 345.127 ID, BPE, ham sınırlar, A1 sözleşmesi, A3 modeli ve A2 modeli aynı. Genel turktokenizer.load_selected değiştirilmedi. Bu binary seçili P21 yapılandırmasının deney uygulamasıdır.

Geliştirmede iki hata kaydı korundu: Rust olay listesi için tür çıkarımı düzeltmesi; alt bütçe testinin donmuş model korumasını tetiklemesi. İkincisinde koruma gevşetilmedi, ayrı düz referans Analyzer kullanıldı. Ardından v1 donduruldu ve bütün sürüm kontrolleri geçti.

Öncelik, bu kopyalama/ayırma maliyetini ayrı profilleme ile azaltmak ve önce aynı bileşen ölçümünde sınamaktır; yalnızca Rust diline taşımak hız kazancını garanti etmedi. Kaynak inceleme notları reporting/SONRAKI-PARCA.md içindedir ve ölçülmüş darboğaz iddiası değildir.

Bundan sonra kalan parça: ham analizlerden adayların parça/olay/anahtar dizilerini üretme; apostrof, birleşik kök, ad okuması ve yazım kökeni açıklamaları; tipli aday filtreleme ve önbelleği. Ardından cümle sonucu ve genel çalışma zamanı/API kalır. Yeni aday veya model değişikliği yapılmadan taşınmalı. Ağırlık paketleme önerisi kapalıdır.

Tüm yeni deney/derleme/veri/geçici dosyalar V diskindedir.
Kayıtlar: protocol-v1.json, binary-v1.json, results/*-v1.json, reporting/source-audit.json, summary.json ve release-receipt.json.
"""
 with (BASE/"P79-RUST-ARAMA-RAPORU.md").open("x",encoding="utf8") as f:f.write(report)
 note=f"""# P79 — deney tamamlandı; performans iyileştirmesi kabul edilmedi

Deney: V:\\TurkTokenizer\\Deneyler\\P79-20260916
Rapor: P79-RUST-ARAMA-RAPORU.md; özet: summary.json; makbuz: release-receipt.json.

Kullanıcı kararı: 56 KiB için f32 bit paketleme/yeniden birleştirme YAPMA. 4 MiB ağırlıkları ve aritmetiği koru. P78'in bu yöndeki son önerisi iptal.
P79 v1: DFS/yığın/seen/bütçe/sıralama; tam ham analiz/iz/JSON/SHA kimlikleri; tipli replay Rust'ta.
Geçmiş paylaşılır; yalnızca gerekli tarihsel bağlam alanları saklanır.
537 JSON/SHA, 86 ham analiz, 288 bütçe (184 duruş), 242 replay/189 kontrol; 12 pilot ve 2084 regresyon geçti.
67594 aday çağrısı, 193977 vektör/581931 skor, 3263952 A2 özellik/61584 logit eşit.
26064 ham analiz/758372 ziyaret/0 bütçe durması; {c['replay_checks']} replay; 0 yasak Python çağrısı; 69 sıcak stres geçti.
Native son RSS {summary['native_final_rss_mib']:.6f}; regresyon tepe {summary['native_regression_peak_rss_mib']:.6f}; bütün v1 kontrolleri tepe {summary['native_all_phases_peak_rss_mib']:.6f} MiB.
Kelime morfolojisi bileşeni medyan geçen süre oranı {speed['wall_seconds']:.3f}x, toplam CPU oranı {speed['total_cpu_seconds']:.3f}x (Python referans/Rust). Bütün tokenizer hız ölçümü değildir.
Bu v1 kelime ölçümünde %{summary["word_wall_overhead_percent"]:.2f} daha yavaş ve %{summary["word_cpu_overhead_percent"]:.2f} daha fazla CPU kullanıyor; performans yükseltmesi olarak kabul edilmedi. Öncelik native kopyalama/ayırma maliyetini profilleyip azaltmak, önce bileşen CPU ölçümünü yapmak. Sonra kalan Python projeksiyonu/API taşınabilir. Ağırlıklar aynı kalacak.
Tam tokenizer <10 MiB hedefi halen açık; son tam ölçüm P70 91.05078125/102.5390625 MiB son/tepe.
Kalan Python: surface/projection_paths aday projeksiyonu, typed filter/cache, path preference JSON, cümle sonucu ve genel runtime API.
Sonraki kaynak haritası reporting/SONRAKI-PARCA.md ve reporting/source-audit.json. Önce bu parçaları incele. Public load_selected aynı.
Kapalı TEST/yeni bağımsız doğruluk iddiası yok. Eski P70–P78/P69/C323 korumaları geçti.
Bu tamamlanmış testleri yeniden çalıştırma. Sabit v1 kaynak/protokol/sonuçları değiştirme; yeni deneyi V diskinde ayrı sürüme yaz.
"""
 with (BASE/"DEVAM-NOKTASI-P79.md").open("x",encoding="utf8") as f:f.write(note)
 paths=sorted(p for p in BASE.rglob("*") if p.is_file() and p.name!="release-receipt.json")
 write(BASE/"release-receipt.json",dict(stage="P79",files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in paths},
  file_count=len(paths),total_bytes=sum(p.stat().st_size for p in paths),protected_files=old,protocol_sha256=sha(BASE/"protocol-v1.json"),binary_sha256=sha(BASE/"bin/a1_search_v1.exe")))
 print("P79 FINISH PASS",len(paths),"files",sum(p.stat().st_size for p in paths),"bytes",flush=True)
 print(json.dumps({k:v for k,v in summary.items() if "rss_mib" in k or "benchmark_reference" in k},ensure_ascii=False),flush=True)
if __name__=="__main__":finish()



