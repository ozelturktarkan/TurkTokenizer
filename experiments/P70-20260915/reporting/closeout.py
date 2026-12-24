"""P70 closeout: equivalence and total-RSS target are separate outcomes."""
import sys,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from p70_common import *
sys.path.insert(0, str(BASE/"scripts"))
from experiment import protocol
def main():
    protocol();protected=verify_sources()
    assert read(BASE/"results/execution-complete.json")["status"]=="PASS"
    assert read(BASE/"results/pilot.json")["status"]=="PASS"
    build=read(BASE/"results/image-build.json");assert build["checked_records"]==543844
    docs=corpus();expected=reference_rows();ids=[d["id"] for d in docs]
    rows=[json.loads(s) for s in (BASE/"results/regression.jsonl").read_text(encoding="utf8").splitlines()]
    assert [r["id"] for r in rows]==ids
    for r in rows:
        e=expected[r["id"]]
        assert r["result_sha256"]==e["result_sha256"] and r["candidate_scores_sha256"]==e["candidate_scores_sha256"]
        assert r["occurrences"]==e["occurrences"] and r["ids_equal"] and r["utf8_equal"]
    assert sum(r["occurrences"] for r in rows)==67594
    journal=[json.loads(s) for s in (BASE/"results/stream-validation.jsonl").read_text(encoding="utf8").splitlines()]
    assert len(journal)==6252
    for turn in (1,2,3):
        batch=[r for r in journal if r["turn"]==turn];assert [r["id"] for r in batch]==ids
        assert all(r["result_sha256"]==expected[r["id"]]["result_sha256"] and r["ids_equal"] and r["utf8_equal"] for r in batch)
    points=[json.loads(s) for s in (BASE/"results/stream-checkpoints.jsonl").read_text(encoding="utf8").splitlines()]
    assert [(r["turn"],r["documents"]) for r in points]==[(0,0)]+[(n,i) for n in (1,2,3) for i in [*range(200,2001,200),2084]]
    for r in points:
        for c in (r["caches"]["provider"]["raw"],r["caches"]["provider"]["candidates"]):
            assert c["charged_bytes"]<=c["max_bytes"] and c["entries"]<=c["max_entries"]
        assert all(c["currsize"]<=c["maxsize"] for c in r["caches"]["features"].values())
    bench={}
    for arm in ("p68","p70"):
        runs=[read(BASE/"results"/f"benchmark-{i}-{arm}.json") for i in range(3)]
        assert all(r["status"]=="PASS" and r["documents"]==142 and len(r["phases"])==3 and r["all_results_ids_utf8_exact"] for r in runs)
        median=statistics.median
        bench[arm]=dict(final_rss_mib=median(r["phases"][-1]["memory"]["working_set_bytes"]/2**20 for r in runs),
            final_private_mib=median(r["phases"][-1]["memory"]["private_commit_bytes"]/2**20 for r in runs),
            total_analyze_s=median(sum(q["analyze_seconds"] for q in r["phases"]) for r in runs),
            first_analyze_s=median(r["phases"][0]["analyze_seconds"] for r in runs),
            repeat_analyze_s=median(sum(q["analyze_seconds"] for q in r["phases"][1:]) for r in runs),
            load_s=median(r["load_seconds"] for r in runs))
    stream=read(BASE/"results/stream-summary.json")
    assert stream["status"]=="PASS" and stream["calls"]==6252 and stream["sqlite_and_mmaps_closed"]
    assert stream["all_results_ids_utf8_exact"] and stream["all_cache_bounds_respected"]
    final=stream["passes"][-1]["memory"];historical=read(PRIOR/"summary.json")
    goal=final["working_set_bytes"]<10*2**20 and final["peak_working_set_bytes"]<10*2**20
    reduction=100*(1-bench["p70"]["final_rss_mib"]/bench["p68"]["final_rss_mib"])
    time_change=100*(bench["p70"]["total_analyze_s"]/bench["p68"]["total_analyze_s"]-1)
    summary=dict(stage="P70",status="FUNCTIONAL_PASS",target_under_10_mib_achieved=goal,
        benchmark_medians=bench,matched_median_rss_reduction_percent=reduction,matched_median_total_analyze_change_percent=time_change,
        long_stream_final_rss_mib=final["working_set_bytes"]/2**20,long_stream_peak_rss_mib=final["peak_working_set_bytes"]/2**20,
        long_stream_final_private_mib=final["private_commit_bytes"]/2**20,
        long_stream_last_pass_private_growth_mib=stream["last_pass_private_growth_mib"],
        p69_historical_final_rss_mib=historical["p68_rss_mib"],
        exhaustive_table_records=543844,regression_documents=2084,all_candidate_score_calls=67594,long_stream_calls=6252,benchmark_calls=2556,
        exact_candidates_scores_decisions_results_ids_utf8=True,
        protected_c_files=len(protected["c_source"]),protected_p69_files=len(protected["p69"]),image_bytes=build["binary_bytes"],
        runtime_contract_id=stream["runtime"]["runtime_contract_id"],
        a1_contract_id=stream["runtime"]["feature_cache_configuration"]["a1_contract_id"],
        a2_model_sha256=stream["runtime"]["feature_cache_configuration"]["a2_model_sha256"],
        a3_model_manifest_sha256=stream["runtime"]["feature_cache_configuration"]["a3_model_manifest_sha256"],
        no_working_set_trim=True,closed_test_used=False,new_accuracy_claim=False,stable_selection_changed=False,packaged=False,all_experiment_data_on_v=True)
    write(BASE/"summary.json",summary)
    floor=read(BASE/"results/memory-floor.json")["memory"][-1]["rss_mib"]
    bench_rows=[f"| {a.upper()} | {b['final_rss_mib']:.2f} | {b['final_private_mib']:.2f} | {b['first_analyze_s']:.2f} | {b['repeat_analyze_s']:.2f} | {b['total_analyze_s']:.2f} |" for a,b in bench.items()]
    stream_rows=[f"| {r['turn']} | {r['memory']['working_set_bytes']/2**20:.2f} | {r['memory']['private_commit_bytes']/2**20:.2f} | {r['analyze_seconds']:.2f} |" for r in stream["passes"]]
    report=f"""# P70 — doğruluğu koruyarak diskten okunan tablolar

**İşlevsel denetimler geçti. 10 MiB altı hedefi: {'sağlandı' if goal else 'henüz sağlanmadı'}.**

P69 P68 uzun akış sonu {historical['p68_rss_mib']:.2f} MiB; P70 uzun akış sonu **{summary['long_stream_final_rss_mib']:.2f} MiB**. Bu tarihsel bir kıyastır. Aynı P70 koşullarında üçer taze süreçle ölçülen son RSS medyanı **{bench['p68']['final_rss_mib']:.2f} → {bench['p70']['final_rss_mib']:.2f} MiB** (%{reduction:.2f} azalma).

## Hedef ve kapsam

Hedef toplam çalışan süreç belleğini 10 MiB altına indirmek. Python/NumPy veya model verileri ölçümden çıkarılmadı; çalışma kümesi zorla boşaltılmadı, ölçüm sırasında zorunlu çöp toplama yapılmadı.

Taze tanı sürecinde tokenizer yüklenmeden Python + NumPy ve ölçüm için gereken standart kitaplıklar yaklaşık **{floor:.2f} MiB RSS** tuttu. Bu evrensel bir Python alt sınırı değildir; mevcut çalışma yolunun 10 MiB hedefine yetmediğini gösterir.

## Değişiklik

P21'in son sözlüğü, kök/tohum dizinleri, tekrar oynatma sözlüğü, ad okunuşları ve güven kapısı frekansları salt okunur SQLite dosyasından gerektiğinde okunur. **543.844 kayıt** özgün değer, tür ve sırayla karşılaştırıldı. Her okuma bağımsız bir değer üretir; özel tablo nesnelerinin dışarıdan değiştirilmesi desteklenmez.

A3 ağırlıkları ve toplama sırası, A2 hesapları/eşikler, aday/ID/sözlük değerleri, morfoloji, sınırlar ve BPE aynı. Yükleme örneğe özel kurucularda değişti; donmuş modül ve sınıflar değişmedi.

Önbellekler: sağlayıcı 128 kayıt, aday 256 KiB, ham 64 KiB; identity=128, descriptors=128, hash_feature=0. SQLite sayfa önbelleği hedefi 512 KiB, SQLite mmap kapalı. Bunlar toplam RAM tavanı değildir.

Türetilmiş tablo dosyası **{build['binary_bytes']/2**20:.2f} MiB disk alanı** kullanır. Bütün yeni deney verileri V:/TurkTokenizer/Deneyler/P70-20260915 altındadır. C: kaynaklar korundu; yalnız küçük devam işaretçisi güncellendi.

## Eş koşullu karşılaştırma

142 eski geliştirme/regresyon metni × 3 tur; her motor için 3 taze süreç. Sıra protokolde sabitlendi. Ölçüm sırasında aday izi veya nesne grafiği taraması yok; iki motor aynı girdileri/referans özetlerini tuttu.

| Motor | Son RSS medyanı MiB | Son özel bellek MiB | İlk analiz s | İki tekrar s | Toplam analiz s |
|---|---:|---:|---:|---:|---:|
{chr(10).join(bench_rows)}

Toplam analiz süresi medyanı değişimi **%{time_change:+.2f}**. Kullanıcı hız kaybı kotası vermedi; hız maliyeti açıkça raporlandı. Küçük önbellek, tekrar metinlerinde daha fazla hesaplamaya yol açar. Ham kayıtlar results/benchmark-*.json dosyalarında.

## Uzun akış

Aynı 2.084 metin × 3 tur; **6.252 çağrıda** tam sonuç/ID/UTF-8 eşitliği.

| Tur | Son RSS MiB | Son özel bellek MiB | Analiz s |
|---|---:|---:|---:|
{chr(10).join(stream_rows)}

Son RSS **{summary['long_stream_final_rss_mib']:.2f} MiB**, tepe RSS **{summary['long_stream_peak_rss_mib']:.2f} MiB**. Son tur özel bellek farkı **{stream['last_pass_private_growth_mib']:.3f} MiB**. 34 kontrol noktasında önbellek bütçeleri korundu.

P69 kıyası aynı girdileri ve referansları tutan doğrudan süreç kapsamındadır; farklı zamanda çalıştı, tohum 69 yerine 70'tir. İşletim sistemi dosya önbelleği ve çalıştırıcı üst süreç iki RSS ölçümünde de kapsam dışıdır. SQLite disk okumasını ve işletim sistemi dosya önbelleğini kullanır; süreç RSS azalması aynı oranda bütün makine RAM tasarrufu garantisi değildir. Üç tur genel RAM tavanı veya bütün girdilerde sızıntısızlık kanıtı değildir.

## Doğrulama

- 2.084 metin / **67.594 çağrı**: bütün adaylar, A3 skor bitleri, kararlar ve tam sonuçlar mühürlü referansla eşleşti.
- Uzun akışın 6.252 ve kısa karşılaştırmanın 2.556 çağrısında tam sonuç/ID/UTF-8 eşitliği geçti.
- 12 özel durum, tablo sırası/eksik anahtar/dilimler, eşzamanlı çağrı, çıktı ve örnek bağımsızlığı, tekrar kapanış geçti.
- SQLite bağlantısı ve codec/yüzey mmap'leri kapandı.
- **{len(protected['c_source'])} C: dosyası, {len(protected['p69'])} P69 dosyası** koruma özetleriyle doğrulandı.
- Kapalı TEST açılmadı. Veriler geliştirme/regresyon verisidir; yeni bağımsız doğruluk iddiası yok.

## Devam

P70 deney adayı V: üzerinde korunur. P21 seçimi/P67 paketi değişmedi; yeni dağıtım paketi üretilmedi. 10 MiB hedefi açık kalır. Sonraki adım Python/NumPy dışı yürütücünün aynı aday/puan/ID sözleşmesiyle bir dikey kesitini doğrulamaktır. Yalnız BPE veya arayüzün küçük olması, tam tokenizer hedefine ulaşıldığı anlamına gelmez.

Makbuz: release-receipt.json. Bu tamamlanmış koşuları yeni gerekçe olmadan tekrarlama.
"""
    with (BASE/"P70-BELLEK-RAPORU.md").open("x",encoding="utf8") as f:f.write(report)
    note=f"""# P70 devam noktası

İşlevsel denetimler geçti; 10 MiB toplam RAM hedefi {'sağlandı' if goal else 'henüz sağlanmadı'}.
Deney: {BASE}; rapor: P70-BELLEK-RAPORU.md; sayısal sonuç: summary.json.
P70 uzun akış son RSS {summary['long_stream_final_rss_mib']:.2f} MiB, tepe {summary['long_stream_peak_rss_mib']:.2f} MiB.
Eş koşullu RSS medyanı {bench['p68']['final_rss_mib']:.2f} → {bench['p70']['final_rss_mib']:.2f} MiB; toplam analiz süresi değişimi %{time_change:+.2f}.
543.844 tablo kaydı, 2.084 metin/67.594 tüm aday-skor çağrısı ve 6.252 uzun akış çağrısı doğrulandı.
P21/P67 seçimi/paketi sabit. Kapalı TEST kullanılmadı; bağımsız doğruluk iddiası yok.
Bütün yeni deneyler V: altında. P70 betikleri/protokol/sonuçları korunur; sebepsiz tekrar yok.
Hedef için paketlemeden önce bellek çalışmasına devam et. Mevcut Python+NumPy tanı süreci yaklaşık {floor:.2f} MiB.
Sonraki adım: Python/NumPy dışı yürütücünün aynı aday ve skor bitlerini koruyan dikey kesiti; tam motor doğrulanmadan 10 MiB iddiası yapma.
"""
    with (BASE/"DEVAM-NOKTASI-P70.md").open("x",encoding="utf8") as f:f.write(note)
    files=[f for f in BASE.rglob("*") if f.is_file() and f.name!="release-receipt.json"]
    write(BASE/"release-receipt.json",dict(stage="P70",experiment_root=str(BASE),source_root=str(SOURCE),
        experiment_files_sha256={f.relative_to(BASE).as_posix():digest(f) for f in sorted(files)},
        source_protection_sha256=digest(BASE/"source-protection.json")))
    print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
if __name__=="__main__":main()


