import sys,statistics,json,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from p80_common import *
MIB=2**20
ARMS=["legacy_p21","p78","bpe32k","fallback2304"]
LABELS={"legacy_p21":"P21 (bugün yeniden)","p78":"TürkTokenizer P78","bpe32k":"Standart BPE","fallback2304":"Paketin küçük BPE’si"}
def number(x,d=2):return f"{x:,.{d}f}".replace(",","_").replace(".",",").replace("_",".")
def stats(values):return dict(median=statistics.median(values),minimum=min(values),maximum=max(values),samples=values)
def summarize():
 verify();v2=read(BASE/"protocol-v2.json")
 for n,h in v2["files_sha256"].items():assert sha(BASE/n)==h,n
 assert sha(SOURCE/"packaging/p21_beta/.validation/venv/Scripts/python.exe")==v2["interpreter_sha256"]
 lengths=read(BASE/"results/lengths-v1.json");task=read(BASE/"results/task-results-v1.json");assert lengths["status"]==task["status"]=="PASS"
 assert lengths["documents"]==84 and all(r["ids_equal"] and r["roundtrip"] for r in lengths["rows"])
 rows={}
 for arm in ARMS:
  runs=[read(BASE/f"results/benchmark-{i}-{arm}.json") for i in [1,2,3]]
  assert all(r["status"]=="PASS" and r["roundtrip_calls"]==42 for r in runs)
  rows[arm]=dict(first_14_encode_s=stats([sum(m["encode_seconds"] for m in r["measurements"] if m["repeat"]==-1) for r in runs]),
   warm_28_encode_s=stats([sum(m["encode_seconds"] for m in r["measurements"] if m["repeat"]>=0) for r in runs]),
   first_14_decode_s=stats([sum(m["decode_seconds"] for m in r["measurements"] if m["repeat"]==-1) for r in runs]),
   load_s=stats([r["load_seconds"] for r in runs]),
   total_rss_after_first_14_mib=stats([r["phases"][0]["memory"]["summed_working_set_bytes"]/MIB for r in runs]),
   total_rss_after_warm_28_mib=stats([r["phases"][-1]["memory"]["summed_working_set_bytes"]/MIB for r in runs]),
   total_private_after_first_14_mib=stats([r["phases"][0]["memory"]["summed_private_bytes"]/MIB for r in runs]),
   process_count_after_first_14=[len(r["phases"][0]["memory"]["processes"]) for r in runs],
   vocabulary_size=runs[0]["vocabulary_size"])
  if arm=="p78":
   rows[arm]["native_after_first_14_mib"]=stats([r["native_checkpoints"][0]["memory"]["rss_bytes"]/MIB for r in runs])
   rows[arm]["native_peak_mib"]=stats([r["native_final"]["final"]["peak_rss_bytes"]/MIB for r in runs])
   assert all(r["native_final"]["returncode"]==0 for r in runs)
 oldtask=read(P56/"task-results.json");old={}
 for arm in ["p21","bpe32k","fallback2304"]:
  r=read(P56/f"resource-audit-v2-{arm}.json")
  old[arm]=dict(first_14_encode_s=sum(m["encode_seconds"] for m in r["measurements"]),total_rss_after_first_14_mib=r["memory_after_work"]["summed_working_set_bytes"]/MIB,macro_f1=oldtask["means"][arm]["macro_f1"])
 for arm in ["p78","bpe32k","fallback2304"]:
  assert task["means"][arm]==oldtask["means"]["p21" if arm=="p78" else arm],arm
 assert task["paired_bootstrap"]==oldtask["paired_bootstrap"]
 assert all(r["weights_bitwise_equal"] and r["bias_equal"] and r["predicted_labels_equal"] and r["max_probability_difference"]==0 for r in task["reproduction"])
 dependencies()
 import numpy as np
 for item in task["reproduction"]:
  arm=item["arm"];seed=item["seed"];oldarm="p21" if arm=="p78" else arm
  with np.load(BASE/"classifiers"/f"{arm}-{seed}.npz") as new, np.load(P56/"classifiers"/f"{oldarm}-{seed}.npz") as previous:
   for field in ["weights","bias"]:
    assert new[field].shape==previous[field].shape and new[field].dtype==previous[field].dtype and new[field].tobytes()==previous[field].tobytes(),(arm,seed,field)
 p78=rows["p78"];current=rows["legacy_p21"]
 ratios=dict(historical_p21_over_p78_encode=old["p21"]["first_14_encode_s"]/p78["first_14_encode_s"]["median"],
  current_p21_over_p78_encode=current["first_14_encode_s"]["median"]/p78["first_14_encode_s"]["median"],
  current_p21_over_p78_warm=current["warm_28_encode_s"]["median"]/p78["warm_28_encode_s"]["median"],
  rss_reduction_vs_historical_percent=100*(1-p78["total_rss_after_first_14_mib"]["median"]/old["p21"]["total_rss_after_first_14_mib"]),
  rss_reduction_vs_current_percent=100*(1-p78["total_rss_after_first_14_mib"]["median"]/current["total_rss_after_first_14_mib"]["median"]),
  p78_over_standard_bpe_encode=p78["first_14_encode_s"]["median"]/rows["bpe32k"]["first_14_encode_s"]["median"],
  extra_tokens_vs_bpe_percent=100*(lengths["totals"]["p78"]/lengths["totals"]["bpe32k"]-1))
 summary=dict(status="PASS",stage="P80",engine="unchanged P78",benchmark=rows,historical_P56=old,ratios=ratios,
  token_totals=lengths["totals"],classification_means=task["means"],paired_bootstrap=task["paired_bootstrap"],
  all_nine_classifiers_bitwise_reproduced=True,fresh_panel_full_results_and_ids_equal=84,
  cached_review_ids=2000,cached_review_ids_provenance="P56 exact sequences previously matched by unchanged P78 in sealed full 2084-document regression; P80 classifiers freshly retrained",new_independent_accuracy_claim=False,closed_test_used=False,
  memory_scope="Current worker and all descendants, sum of working sets after first 14; three-run median, shared-page double counting possible, not simultaneous peak",p78_host_scope="P78 unchanged binary plus P68 Python loader/remaining loops/IPC and retained restoration objects; no duplicate original inference",public_default_changed=False,
  protected=read(BASE/"results/final-protection.json"))
 write(BASE/"summary.json",summary)
 columns=[("p78","TürkTokenizer P78"),("bpe32k","Standart BPE"),("fallback2304","Küçük BPE")]
 lines=["# P80 — P78 ile BPE karşılaştırması", "", "P78 referansına dönüldü. P78'in Rust ikilisi ve f32 ağırlıkları değiştirilmedi. P79 korunuyor; bu çalışmada kullanılmadı.", "",
  "## Ekran görüntüsündeki deneyin tekrarı", "", "P56 sütunu tarihsel tek ölçümdür. Yeni hız ve bellek değerleri, kol başına üç ayrı süreçte alınan ölçümlerin medyanıdır. F1 her zaman üç sınıflandırıcı tohumunun ortalamasıdır.", "",
  "| Ölçüm | Eski P21 / P56 | TürkTokenizer P78 | Standart BPE | Küçük BPE |", "|---|---:|---:|---:|---:|",
  "| Duygu sınıflandırma macro-F1 | %"+number(old["p21"]["macro_f1"]*100)+" | "+" | ".join("%"+number(task["means"][a]["macro_f1"]*100) for a,_ in columns)+" |",
  "| Aynı 84 metindeki token sayısı | 33.173 | "+" | ".join(number(lengths["totals"][a],0) for a,_ in columns)+" |",
  "| 14 metni ilk kodlama | "+number(old["p21"]["first_14_encode_s"])+" sn | "+" | ".join(number(rows[a]["first_14_encode_s"]["median"],3)+" sn" for a,_ in columns)+" |",
  "| İlk kodlama sonrası toplam süreç belleği | "+number(old["p21"]["total_rss_after_first_14_mib"])+" MiB | "+" | ".join(number(rows[a]["total_rss_after_first_14_mib"]["median"])+" MiB" for a,_ in columns)+" |", "",
  "## Aynı oturumda eski P21 ile karşılaştırma", "", "Makinenin güncel yükünü ve tarihsel ölçüm farkını görebilmek için eski kurulu P21 paketi de yeniden ölçüldü. Bütün kollar P56'nın mevcut Python 3.11.9 ortamında çalıştı. İşler sırayla çalıştırıldı; çalışma sırası ölçümden önce sabitlendi.", "",
  "| Ölçüm | P21 bugün | P78 bugün |", "|---|---:|---:|"]
 for key,label,d in [("first_14_encode_s","14 metni ilk kodlama (sn)",3),("warm_28_encode_s","Önbellek ısındıktan sonra 28 kodlama (sn)",3),("first_14_decode_s","14 metni geri çözme (sn)",4),("load_s","Yükleme (sn)",3),("total_rss_after_first_14_mib","İlk kodlama sonrası toplam RSS (MiB)",2),("total_rss_after_warm_28_mib","Sıcak tekrarlar sonrası toplam RSS (MiB)",2),("total_private_after_first_14_mib","İlk kodlama sonrası özel süreç belleği (MiB)",2)]:
  lines.append("| "+label+" | "+number(current[key]["median"],d)+" | "+number(p78[key]["median"],d)+" |")
 speed=ratios["current_p21_over_p78_encode"]
 lines += ["", "## Ne değişti?", "", f"- İlk kodlama süresinin P21/P78 oranı bugün {number(speed,3)}×; tarihsel P56/P78 oranı {number(ratios['historical_p21_over_p78_encode'],3)}×. Oranın 1'den büyük olması P78'in daha kısa sürede bitirmesidir.",
  f"- Toplam süreç RSS'si, bugünkü P21'e göre %{number(ratios['rss_reduction_vs_current_percent'])}, tarihsel P56'ya göre %{number(ratios['rss_reduction_vs_historical_percent'])} azaldı.",
  f"- Token sayısı ve macro-F1 değişmedi. P78, standart BPE'den hâlâ %{number(ratios['extra_tokens_vs_bpe_percent'])} daha uzun token dizileri üretiyor.",
  f"- P78'in ilk kodlama süresi bu 14 metinde standart BPE'nin {number(ratios['p78_over_standard_bpe_encode'],0)} katı. Bu oran uygulama karşılaştırmasıdır; Rust dilinin veya morfolojik yaklaşımın genel hız sınırı değildir.",
  "- Aynı değerlendirmede P78–standart BPE farkı +1,66 yüzde puan; %95 film kümeli bootstrap aralığı −2,56 ile +5,89 puan. Bu pilot hâlâ güvenilir bir sınıflandırma üstünlüğü göstermiyor.", "",
  "## 10 MiB sayısının kapsamı", "",
  "Önceki P78 kaydındaki 10,0546875 MiB, yalnızca native alt sürecin bütün eski testler arasındaki en yüksek RSS değeridir. 56 KiB aşımı kabul edildi; bu sınır için kod veya ağırlık düzeni değiştirilmedi.",
  f"Bu karşılaştırmada native alt sürecin ilk 14 metin sonundaki RSS medyanı {number(p78['native_after_first_14_mib']['median'])} MiB, üç hız koşusunda gözlenen native tepe değerlerinin en büyüğü {number(p78['native_peak_mib']['maximum'])} MiB'dir. Üstteki tabloda ise Python ana süreci de dahil toplam uygulama belleği vardır. Tam uygulama <10 MiB sonucu çıkarılamaz.",
  "P78 ölçümünde P68 Python yükleyicisi, kalan DFS/projeksiyon/replay/sonuç üretimi ve süreçler arası iletişim bulunur. Geri yükleme için tutulan orijinal model nesneleri de RAM'e dahildir. Eski motorla ikinci kez analiz/puan hesaplayan doğrulama çağrıları ölçüm köprüsünden çıkarılmıştır. Bu, en küçük üretim paketi belleği iddiası değildir.", "",
  "## Doğruluk ve yeniden üretim", "",
  "- Aynı 84 panel metni P78 ile bu deneyde yeniden kodlandı: bütün token ID'leri, tam analiz sonuçlarının SHA-256 özetleri ve UTF-8 geri dönüşleri eski P59 kayıtlarıyla birebir eşit. Her iki BPE de 84 metni kayıpsız geri çözdü.",
  "- 2.000 yorumun P56 token ID önbelleği yeniden kullanıldı. Bu yorumların değişmeyen P78 ikilisiyle eşitliği, mühürlü P78'in 2.084 belgeli regresyonunda önceden doğrulanmıştı; bu deneyde 2.000 yorum yeniden tokenize edilmiş gibi sunulmuyor.",
  "- 1.600 eğitim/400 değerlendirme, filmler ayrık; aynı 5601/5602/5603 tohumları. Üç kolun dokuz sınıflandırıcısı V diskinde yeniden eğitildi. Bütün ağırlıklar, bias, tahmin olasılıkları, sınıf kararları ve F1 sonuçları P56 ile birebir aynı çıktı.",
  "- Model: 262.144 özellik + bias, token unigram/bigram hash özellikleri, 200 Adam adımı, öğrenme oranı 0,05, L2=0,001. Parametre ve adım bütçesi eşit; toplam hesaplama maliyeti eşit değil.",
  "- BPE modelleri, tokenizer, A2/A3 veya eşikler yeniden eğitilmedi. Kapalı TEST açılmadı. Bu önceden görülmüş değerlendirme, bağımsız yeni doğruluk testi değildir. Macro-F1 morfolojik doğruluk ölçüsü değildir.", "",
  "## Ölçüm ayrıntıları", "",
  "İlk kodlama: sabit 14 metin birer kez; disk/işletim sistemi önbelleğinin soğuk olduğu iddia edilmez. Sıcak ölçüm: aynı metinlerde iki ek tur, toplam 28 kodlama. Zamanlayıcı yalnız encode/decode çağrısını kapsar; sonuç doğrulaması ve bellek sorguları dışarıdadır. Python başlatma süresi yükleme süresine dahil değildir.",
  "Bellek: çalışan ölçüm süreci ve tüm alt süreçlerin o anki working set toplamı. Paylaşılan sayfalar birden çok kez sayılabilir; eşzamanlı tepe bellek ölçümü değildir. Sınıflandırıcı eğitiminin belleği/tokenizasyon önbellek dosyaları tokenizer bellek tablosuna katılmadı. Aynı kapsam eski P56'nın düzeltilmiş resource-audit-v2 kayıtlarında da kullanılmıştır.", "",
  "| Kol | İlk kodlama: üç ayrı koşu (sn) | Toplam RSS: üç ayrı koşu (MiB) | Süreç sayıları |", "|---|---|---|---|"]
 for a in ARMS:
  lines.append("| "+LABELS[a]+" | "+" / ".join(number(x,3) for x in rows[a]["first_14_encode_s"]["samples"])+" | "+" / ".join(number(x,2) for x in rows[a]["total_rss_after_first_14_mib"]["samples"])+" | "+" / ".join(map(str,rows[a]["process_count_after_first_14"]))+" |")
 lines += ["", "## Kayıtlar", "", "- protocol-v1.json ve protocol-v2.json: önceden sabitlenmiş yöntem, veri/kod özetleri ve Python ortamı düzeltmesi. İlk başlatıcı eski P21'i temel Python ile açarken NumPy eksikliği yüzünden durdu; ölçüm üretmedi. Hata günlüğü korundu; bütün resmi koşular mevcut P56 venv'iyle çalıştı.",
  "- summary.json: makine tarafından okunabilir özet ve bütün oranlar.",
  "- results/benchmark-*.json: 12 ayrı süreçte ham süreler ve süreç ağacı bellek örnekleri.",
  "- results/lengths-v1.json: 84 güncel tam sonuç/ID kontrolü ve token toplamları.",
  "- results/task-results-v1.json, results/task-predictions-v1.json ve classifiers/: yeni eğitimlerin sonuçları.",
  "- data/setup.json: değişmeyen P78 ikilisi, önceki regresyon ve yalnız doğrulama tekrarlarını kaldıran köprü dönüşümleri.",
  "- results/final-protection.json ve release-receipt.json: eski kaynak/sonuç korumaları ve P80 dosya kimlikleri.", "",
  "P56, P69–P79, donmuş P21 ve koruma altındaki C kaynakları değiştirilmedi. Public turktokenizer.load_selected halen aynı kararlı giriştir. P80, seçilen P78 deney motorunun karşılaştırma kaydıdır.", ""]
 with (BASE/"P78-BPE-KARSILASTIRMA-P80.md").open("x",encoding="utf8") as f:f.write("\n".join(lines))
 print(json.dumps(dict(benchmark=rows,ratios=ratios),ensure_ascii=False,indent=2),flush=True)
if __name__=="__main__":summarize()
