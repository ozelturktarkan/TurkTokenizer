from pathlib import Path
B=Path("V:/TurkTokenizer/Deneyler/P76-20260915")
s=(B/"reporting/closeout.py").read_text(encoding="utf8")
s=s.replace("from p76_support import *","from p76_support_v2 import *").replace("v1","v2")
s=s.replace('BASE/"scripts/warm_stress.py"','BASE/"scripts/warm_stress_v2.py"').replace('BASE/"src"/name','BASE/"src-v2"/name')
s=s.replace('==421195+48','==421195+48+313')
s=s.replace('assert b["memory"]["calls"]["lex_variants"]==118668+928','''assert b["memory"]["calls"]["lex_variants"]==118668+928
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
''')
s=s.replace('peak=max(x["memory"]["final"]["peak_rss_bytes"] for x in [b,pilot,r,warm])/2**20','peak=max([x["memory"]["final"]["peak_rss_bytes"] for x in [b,pilot,r,warm,vb,vp]]+[stop["peak_rss_bytes"]])/2**20')
s=s.replace('summary=dict(stage="P76",status=','summary=dict(stage="P76",selected_revision="v2",v1_status="INTENTIONALLY_STOPPED_FOR_BOUNDED_READ_CACHE",v1_partial_documents=50,v1_partial_candidate_calls=4808,cache_max_entries=128,cache_limit_bytes=65536,cache_stats=r["memory"]["cache_stats"],status=')
s=s.replace('**A1 sözlük okuma, kök bulma/sıralama ve ad okuması kabulü aynı native Rust sürecine eklendi. Tam tokenizer için <10 MiB hedefi hâlâ açık.**','''**A1 sözlük okuma, kök bulma/sıralama ve ad okuması kabulü aynı native Rust sürecine eklendi. Tam tokenizer için <10 MiB hedefi hâlâ açık.**

Tamamlanan sürüm **V2**. V1 temel kontrolleri, 12 pilot ve 50 metin /4.808 aday çağrısı eşitti; yoğun tekrarlanan disk okumaları görülünce koşu bilinçli durduruldu. V1 kaynak/protokol/binary/sonuç dosyaları aynen korunur. regression-failure-v1.json, bu amaçlı süreç durdurmasının EOF sonucudur; tespit edilmiş bir eşitlik farkı değildir. Durdurma gerekçesi regression-stop-v1.json içindedir.

V2, en fazla **128 kayıt /64 KiB ayrılmış kapasite** tutan FIFO okuma önbelleği ekler. Hem bulunan payload hem yok sonuçları saklanır. Veri sabit olduğundan kayıt çıkarma hesaplanan değeri değiştirmez. Bütün temel kontroller bu değişiklik nedeniyle V2 içinde tekrarlandı; V1/V2 kök izleri de eşit. Önbellek isabetleri, kayıt çıkarma, yeniden sorgu ve kapasiteyi aşan anahtarın saklanmadan okunması için 313 ek sorgu geçti.''')
s=s.replace("Büyük sözlük RAM'e alınmaz; küçük ikili aramalar ve gerektiği kadar kayıt okunur.","Büyük sözlük RAM'e alınmaz; küçük ikili aramalar ve gerektiği kadar kayıt okunur. Tekrarlanan tablo yanıtları sınırlı V2 önbelleğine girebilir.")
s=s.replace('Çalışma kümesi zorla boşaltılmadı. İşletim sisteminin','''Tam regresyonda önbellek **{summary['cache_stats']['hits']:,} isabet**, **{summary['cache_stats']['misses']:,} dosya sorgusu**, **{summary['cache_stats']['evictions']:,} kayıt çıkarma** yaptı. Tepe saklanan kapasite **{summary['cache_stats']['peak_retained_bytes']:,} bayt**. 64 KiB sınırı vektör yapılarını, anahtar ve payload kapasitelerini sayar; allocator yönetim yükü ve geçici çıktı kopyaları ayrıca gerçek RSS ölçümüne girer. Bu sayılar işlem istatistiğidir; kontrollü bir hız karşılaştırması değildir.

Çalışma kümesi zorla boşaltılmadı. İşletim sisteminin''')
s=s.replace('A1 sözlük erişimi, önekten kök bulma/tekilleştirme/sıralama, bağlı kök sırası ve grammar_p11 ad kabulü native yürütücüde.','''Seçilen revizyon V2. V1 temel/pilot/50 metin/4808 aday eşitti; tekrarlanan disk okumaları nedeniyle amaçlı durduruldu, kanıtları korundu.
V2 en fazla 128 kayıt/64 KiB ayrılmış kapasite tutan FIFO tam değer/yok sonucu okuma önbelleği kullanır.
A1 sözlük erişimi, önekten kök bulma/tekilleştirme/sıralama, bağlı kök sırası ve grammar_p11 ad kabulü native yürütücüde.''')
(B/"reporting/closeout_v2.py").write_text(s,encoding="utf8")
import ast
ast.parse(s)
print("V2 CLOSEOUT READY")