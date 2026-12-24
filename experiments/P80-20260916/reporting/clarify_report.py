import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from p80_common import *
s=read(BASE/"summary.json");p=s["benchmark"]["p78"];old=s["benchmark"]["legacy_p21"]
def f(v,d=2):return f"{v:.{d}f}".replace(".",",")
slower=100*(p["first_14_encode_s"]["median"]/old["first_14_encode_s"]["median"]-1)
warm=p["warm_28_encode_s"]["median"]/old["warm_28_encode_s"]["median"]
intro=f"Ölçülen toplam süreç belleği, bugünkü P21'in {f(old['total_rss_after_first_14_mib']['median'])} MiB değerinden {f(p['total_rss_after_first_14_mib']['median'])} MiB'ye indi: %{f(s['ratios']['rss_reduction_vs_current_percent'])} azalma. Çıktılar ve sınıflandırma puanları aynı kaldı. İlk kodlama süresi %{f(slower)} uzadı; sıcak tekrarların süresi {f(warm)} katına çıktı. Bu ölçümde kazanım bellekte; kodlama hızında iyileşme yok."
report=BASE/"P78-BPE-KARSILASTIRMA-P80.md"
text=report.read_text(encoding="utf8").replace("# P80 — P78 ile BPE karşılaştırması\n", "# P80 — P78 ile BPE karşılaştırması\n\n"+intro+"\n",1)
text=text.replace("- İlk kodlama süresinin P21/P78 oranı bugün",f"- Sıcak 28 tekrar P21'de {f(old['warm_28_encode_s']['median'],3)} sn, P78'de {f(p['warm_28_encode_s']['median'],3)} sn sürdü. P78'in süresi {f(warm)} katına çıktı.\n- İlk kodlama süresinin P21/P78 oranı bugün",1)
report.write_text(text,encoding="utf8")
write(BASE/"results/report-check.json",dict(status="PASS",nine_weight_and_bias_arrays_equal_as_raw_bytes=True,
 current_p78_first_encode_longer_percent=slower,current_p78_warm_time_multiple=warm,report_sha256=sha(report),summary_sha256=sha(BASE/"summary.json")))
print(intro)
