"""P69 closeout from complete journals, preserved sources, and fresh stream summaries."""
from collections import Counter
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from experiment import BASE, SOURCE, RESULTS, read, write, digest, verify_protocol, corpus, reference_rows


def main():
    protocol=verify_protocol()
    assert read(RESULTS/'execution-complete.json')['status']=='PASS'
    protected=read(BASE/'source-protection.json')
    for name,sha in protected.items():assert digest(SOURCE/name)==sha,name
    docs=corpus();expected=reference_rows();expected_order=[d['id'] for d in docs]
    summaries={};validation={}
    for arm in protocol['order']:
        folder=RESULTS/f'stream-{arm}'
        s=read(folder/'summary.json');summaries[arm]=s
        assert s['status']=='PASS' and s['document_calls']==6252 and len(s['passes'])==3
        assert s['input_sha256']==protocol['input_sha256']
        assert s['all_results_ids_utf8_equal'] and s['all_cache_bounds_respected']
        assert s['maps_and_files_closed'] and s['repeat_close'] and s['closed_calls_rejected']
        rows=[json.loads(line) for line in (folder/'validated-documents.jsonl').read_text(encoding='utf8').splitlines()]
        assert len(rows)==6252
        for turn in (1,2,3):
            batch=[r for r in rows if r['pass_number']==turn]
            assert [r['id'] for r in batch]==expected_order
            assert all(r['result_sha256']==expected[r['id']]['result_sha256'] and r['ids_equal'] and r['utf8_equal'] for r in batch)
        samples=[json.loads(line) for line in (folder/'checkpoints.jsonl').read_text(encoding='utf8').splitlines()]
        checkpoints=[(0,0)]+[(n,i) for n in (1,2,3) for i in [*range(200,2001,200),2084]]
        assert [(r['pass_number'],r['documents']) for r in samples]==checkpoints
        assert all(r['caches']['features'][name]['currsize']<=r['caches']['features'][name]['maxsize'] for r in samples for name in ('identity','descriptors','hash_feature'))
        assert s['passes'][-1]['caches']['provider']['candidates']['evictions']>0
        validation[arm]=dict(documents_per_pass=2084,passes=3,validated_calls=len(rows),checkpoints=len(samples),all_reference_hashes_ids_utf8_exact=True)
    a=summaries['p66'];b=summaries['p68']
    assert b['private_feature_caches_cleared']
    assert b['runtime']['runtime_contract_id']==read(SOURCE/'results_architecture_p68/runtime-environment.json')['runtime_contract_id']
    rss=lambda s:s['passes'][-1]['memory']['working_set_bytes']/2**20
    private=lambda s:s['passes'][-1]['memory']['private_commit_bytes']/2**20
    reduction=100*(1-rss(b)/rss(a))
    checks=dict(functional=True,memory_observation_target_met=reduction>=10,finite_plateau_observed=b['last_pass_private_growth_mib']<=8)
    summary=dict(stage='P69',status='PASS',experiment_root=str(BASE),source_root=str(SOURCE),
        validation=validation,total_validated_calls=12504,protected_source_files=len(protected),
        reference_rss_mib=rss(a),p68_rss_mib=rss(b),observed_rss_reduction_percent=reduction,
        reference_private_mib=private(a),p68_private_mib=private(b),
        p68_last_pass_private_growth_mib=b['last_pass_private_growth_mib'],checks=checks,
        selected_p68_runtime_unchanged=True,selected_limits=dict(identity=2048,descriptors=2048,hash_feature=0),
        a1_contract_id=b['runtime']['feature_cache_configuration']['a1_contract_id'],
        a2_model_sha256=b['runtime']['feature_cache_configuration']['a2_model_sha256'],
        a3_model_manifest_sha256=b['runtime']['feature_cache_configuration']['a3_model_manifest_sha256'],
        runtime_contract_id=b['runtime']['runtime_contract_id'],new_accuracy_claim=False,
        replicated_speed_claim=False,global_ram_ceiling_claim=False,packaged=False,all_experiment_writes_on_v=True)
    write(BASE/'summary.json',summary)
    pass_rows=[]
    for arm,s in summaries.items():
        for p in s['passes']:
            pass_rows.append(f"| {arm.upper()} | {p['pass_number']} | {p['memory']['working_set_bytes']/2**20:.2f} | {p['memory']['private_commit_bytes']/2**20:.2f} | {p['analyze_seconds']:.2f} | {p['total_seconds_including_validation']:.2f} |")
    cache_rows=[]
    for arm,s in summaries.items():
        for name,c in s['passes'][-1]['caches']['features'].items():
            cache_rows.append(f"| {arm.upper()} | `{name}` | {c['currsize']:,} | {c['maxsize']:,} | {c['hits']:,} | {c['misses']:,} |")
    ready=all(checks.values())
    verdict=(f"P68 küçük bütçe uzun akış kontrolünü geçti. Son RSS **{rss(a):.2f} → {rss(b):.2f} MiB**; bu eş koşul gözleminde **%{reduction:.2f} azalma**."
        if ready else f"İşlevsel akış kontrolü geçti. Kaynak gözlem ölçütleri: {checks}. Bellek sonucu koşullu raporlanır; bütün ölçütler geçmiş gibi yorumlanmaz.")
    report=f'''# P69 — V: üzerinde P68 uzun akış doğrulaması

{verdict}

## Konum ve sabit çalışma yolu

Deney kökü: `{BASE}`. Betikler, günlükler, sonuçlar, rapor, makbuzlar ve geçici dizin V: altında. Kaynak proje `{SOURCE}` konumundan salt okunur kullanıldı. Python bytecode önbelleği kapalı; TEMP/TMP/TMPDIR bu deneyin `tmp` dizinine yönlendirildi. Python audit hook deney dışına yazmayı ve ağ erişimini reddetti. Uygulamanın kendi genel günlükleri bu deneyin denetim kapsamı değildir.

P68'in kabul edilmiş `identity=2048, descriptors=2048, hash_feature=0` bütçesi aynen kullanıldı. Kod, model, puan, aday, eşik, sözlük, ID, BPE veya ham metin sınırı değişmedi. P21 seçimi ve P67 ZIP'i korundu. Yeni wheel/ZIP üretilmedi.

## Protokol

- Daha önce kullanılan **84 P55 metni + 2.000 yorum = 2.084 geliştirme/regresyon metni**.
- Önce taze P66, sonra taze P68 süreci; her biri aynı sırada **3 tur / 6.252 çağrı**.
- Toplam **12.504 çağrıda** tam sonuç özeti, ID listesi ve UTF-8 geri dönüşü mühürlü referansla doğrulandı.
- Her 200 metinde ve tur sonunda, çıktı denetiminden sonra kontrol noktası diske boşaltıldı. Kol başına 34 kontrol noktası.
- Her iki motorun aynı Python 3.11.9, NumPy 1.26.4, hash tohumu 69 ve tek sayısal iş parçacığı düzeni kullanıldı. Gerçek import/çalışma yolları kol özetlerinde kayıtlıdır.
- P68'in 2.084 metin / 67.594 çağrılık tam aday ve bütün A3 puan izi denetimi önceki P68 kaydında tamamlandı. Kaynak aynı kaldığından bu kez bellek akışına aday izleme yükü eklenmedi. P69 için yeni tam aday izi iddiası yok.

Kapalı TEST açılmadı. Bu veri bağımsız değerlendirme değildir; yeni dilsel doğruluk iddiası yapılmaz.

## Üç turun süreç belleği

| Motor | Tur | Son RSS MiB | Son özel bellek MiB | Analiz süresi s | Doğrulama dahil tur s |
|---|---:|---:|---:|---:|---:|
{chr(10).join(pass_rows)}

Süreler bu iki akışın betimsel kaydıdır. Her kol yalnız bir taze uzun süreçte çalıştığı ve sıra dengelenmediği için yeni, tekrarlı bir hız yüzdesi sonucu çıkarılmaz. P68'deki üçer süreçlik 142 metin karşılaştırmasının hız sonucu kendi kaydında kalır.

Son P68 turundaki özel bellek artışı **{b['last_pass_private_growth_mib']:.3f} MiB**. Önceden kaydedilmiş 8 MiB sonlu akış gözlem sınırı sonucu: **{checks['finite_plateau_observed']}**. En az %10 son RSS azalma gözlem hedefi sonucu: **{checks['memory_observation_target_met']}**. Bütçe veya eşik sonuç görüldükten sonra değiştirilmedi; uzun koşu tekrar edilmedi.

Bu bellek motoru, aynı girdileri, referans özetlerini ve denetim yardımcısını kapsar; IPC üst süreci ve tüketici modelin embedding tablosu dahil değildir. P67'nin farklı izleme yüklü sayılarıyla doğrudan kıyaslanmaz. Üç geçiş genel RAM tavanı veya her iş yükünde sızıntısızlık kanıtı değildir.

## Önbellek ve kapanış

| Motor | Özellik önbelleği | Son kayıt | Sınır | İsabet | Yeniden hesaplama |
|---|---|---:|---:|---:|---:|
{chr(10).join(cache_rows)}

Sağlayıcının kayıt/bayt bütçeleri ve kompakt arama sınırı bütün kontrol noktalarında korundu. Her iki sağlayıcı eski kayıtları atarak çalıştı. P68'in hash önbelleği sıfır kayıtla aynı CRC32 değerlerini yeniden hesapladı.

Her motor için mmap ve dosya tutamakları kapatılmadan önce saklandı; kapanış, tekrar kapanış ve kapalı çağrı reddi doğrulandı. P68'in örneğe ait üç özellik önbelleği kapatmada boşaldı. P66'nın modül düzeyindeki önbellekleri temizlenmiş gibi raporlanmaz.

## Ön kontrol ve koruma

İlk iki metinlik pilot, yeni betiğin dosya tutamacını `.file` yerine `.stream` alanından alması gerektiğini gösterdi. İlk betik ve pilot kaydı saklandı; düzeltilmiş iki pilot geçti. Bu düzeltme protokol dondurulmadan ve uzun akış başlamadan önce yapıldı; motor değiştirilmedi.

P68 ve daha eski kaynak/paket makbuzlarından **{len(protected)} dosya** ölçüm öncesinde ve sonrasında doğrulandı. P69 betikleri ve girdileri `protocol.json` içinde sabitlendi. Kol günlükleri, tam çağrı kayıtları ve ham süre/bellek değerleri korunur.

## Devam

{('P68 küçük bütçeyi ayrı, V: altında hazırlanacak paket adayına almak sonraki ürün adımıdır. P67 paketini yerinde yeniden üretme.' if ready else 'Bellek gözlemindeki koşulu raporla; yeni paket kararı vermeden önce kullanıcı ihtiyacına göre sonraki incelemeyi belirle.')}

Yeni deneylerin varsayılan yeri kullanıcı kararıyla `V:/TurkTokenizer/Deneyler`. Eski C: dosyalarını veya makbuzları silme/taşıma.

Makbuz: `release-receipt.json`.
'''
    report_path=BASE/'P69-UZUN-AKIS-RAPORU.md'
    with report_path.open('x',encoding='utf8',newline='\n') as f:f.write(report)
    continuation=f'''# P69 devam noktası

{verdict}
Deney: `{BASE}`.
Rapor: `P69-UZUN-AKIS-RAPORU.md`; sayısal sonuç: `summary.json`.
P66 ve P68: 2.084 metin x 3 tur; toplam 12.504 tam sonuç/ID/UTF-8 kontrolü geçti.
P68 son tur özel bellek farkı: {b['last_pass_private_growth_mib']:.3f} MiB; sonlu gözlem kontrolleri: {checks}.
Yeni tekrarlı hız veya bağımsız doğruluk iddiası yok. Kapalı TEST kullanılmadı.
P68 küçük bütçe aynen: identity=2048, descriptors=2048, hash_feature=0.
P21 kilidi, model/puan/aday/ID/ham metin sınırları ve P67 paketi sabit.
Yeni deneyler kullanıcı kararıyla V:/TurkTokenizer/Deneyler altında; TEMP/TMP/bytecode dosyaları C: üzerinde birikmesin.
Eski C: kaynakları ve makbuzları koru. Bu ölçümü sebepsiz tekrarlama.
{('Sonraki adım: kabul edilmiş P68 bütçesini V: altında ayrı paket adayına almak.' if ready else 'Kaynak gözlem kontrollerinin koşulunu sonraki karara taşı; hepsi geçmiş gibi sunma.')}
'''
    with (BASE/'DEVAM-NOKTASI-P69.md').open('x',encoding='utf8',newline='\n') as f:f.write(continuation)
    files=[p for p in BASE.rglob('*') if p.is_file() and p.name!='release-receipt.json']
    write(BASE/'release-receipt.json',dict(stage='P69',experiment_root=str(BASE),source_root=str(SOURCE),
        experiment_files_sha256={p.relative_to(BASE).as_posix():digest(p) for p in sorted(files)},
        source_protection_sha256=digest(BASE/'source-protection.json')))
    print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)


if __name__=='__main__':main()
