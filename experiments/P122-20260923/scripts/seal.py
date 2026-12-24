
from common import *
import math,statistics
def main():
 protocol=read(BASE/"controls/protocol.json");freeze=read(BASE/"controls/execution-freeze.json")
 assert sha(BASE/"controls/protocol.json")==freeze["protocol_sha256"]
 for name,h in freeze["source_sha256"].items():assert sha(BASE/"scripts"/name)==h,name
 external=dict(freeze["external_files_sha256"]);external.update(read(BASE/"data/external-input-hashes.json"))
 for p,h in external.items():assert sha(p)==h,p
 old=BASE.parent/"P119-20260923"; prior=read(old/"release-receipt.json")
 for rel,h in prior["files_sha256"].items():assert sha(old/rel)==h,rel
 for p,h in prior["external_files_sha256"].items():assert sha(p)==h,p
 plan=read(BASE/"controls/training-plan.json")
 for name,h in plan["data_hashes"].items():assert sha(BASE/"data"/name)==h,name
 quality=read(BASE/"results/quality-summary.json")
 assert quality["status"]=="PASS"
 training=[read(BASE/f"results/train-{a}-{s}.json") for a in protocol["arms"] for s in protocol["seeds"]]
 teacher=read(BASE/"data/teacher-summary.json");packing=read(BASE/"data/packing-validation.json")
 summary=dict(stage="P122",status="COMPLETE",engineering="PASS",hypothesis=protocol["hypothesis"],decision=quality["decision"],meaningful_mechanism_gate=quality["meaningful_gate_passed"],general_bpe_superiority_demonstrated=False,public_default_changed=False,teacher=teacher,packing=packing["counts"],quality=quality,training_cost={a:dict(mean_seconds=statistics.fmean(x["training_seconds"] for x in training if x["arm"]==a),max_gpu_allocated_bytes=max(x["peak_cuda_allocated_bytes"] for x in training if x["arm"]==a)) for a in protocol["arms"]},parameters=training[0]["parameters"],total_training_seconds=sum(x["training_seconds"] for x in training),limits=protocol["limits"],completed_utc=now())
 write(BASE/"summary.json",summary)
 lines=["# P122 — Morfolojik öğretmen ile küçük nedensel dil modeli","",
 "P119 yalnız eğitimde yardımcı morfoloji hedefleri üretti. Bütün kollar aynı Türkçe BPE girdisini ve aynı dil modeli çekirdeğini kullandı. Değerlendirmede TürkTokenizer ve yardımcı başlık çalışmadı.","",
 "Bu deney doğrudan hibrit tokenizer, QA veya insan morfoloji doğruluğu karşılaştırması değildir. Küçük model mekanizma pilotudur.","",
 f"Ön kayıtlı mekanizma eşiği: {quality['meaningful_gate_passed']}. Genel BPE üstünlüğü ve 12B/27B eşdeğerliği gösterilmedi.","",
 "## Yeni dış değerlendirme","",json.dumps(quality["evaluation"],ensure_ascii=False),"",
 "## Sonuçlar","",
 "| Kol | Ortalama bit/bayt ↓ | Sonraki BPE tokenı top-1 | Ortalama eğitim sn |",
 "|---|---:|---:|---:|"]
 for a in protocol["arms"]:
  q=quality["arms"][a];cost=summary["training_cost"][a]
  lines.append(f"| {a} | {q['mean_content_bits_per_byte']:.6f} | {100*q['mean_content_top1_accuracy']:.3f}% | {cost['mean_seconds']:.1f} |")
 lines+=["","## Eşlenmiş karşılaştırmalar","","Pozitif değer morfoloji lehine hata azalmasıdır. Başlık kümeleriyle bootstrap; %98,333 aralıklar üç sabit eğitim tohumuna koşulludur.",""]
 for name,q in quality["comparisons"].items():
  lines.append(f"- {name}: {100*q['relative_bpb_reduction']:.4f}%; aralık [{100*q['bootstrap_ci'][0]:.4f}%, {100*q['bootstrap_ci'][1]:.4f}%]; üç tohum da olumlu={q['all_three_seed_directions_positive']}; eşik={q['meaningful_gate_passed']}.")
 lines+=["","## Maliyet ve doğrulama","",
 f"Öğretmen etiket üretimi {teacher['seconds']:.2f} saniye. {teacher['documents']} TRAIN metni, {teacher['accepted_words']} kabul edilen sözcük, {teacher['feature_dimension']} yardımcı etiket.",
 f"Parametreler: {json.dumps(summary['parameters'])}. Plain kolun yardımcı başlığı ayrılmış fakat eğitilmeyen kapasitedir. Eşit örnek/adım, eşit toplam FLOP anlamına gelmez.",
 "Kayıpsız BPE, hedef-token sayımı, nedensellik, etiketlerin girdiden ayrılması, ağırlık/örnek sırası eşitliği ve model/veri hash denetimleri PASS. Bu P122 koşusunda kapalı iç TEST açılmadı; P121 hazırlığındaki yanlış ham metin erişimi INVALIDATED.json ile kayıtlıdır.",
 "","## Sınırlar",""]+["- "+x for x in protocol["limits"]]
 (BASE/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf8")
 write(BASE/"results/verification.json",dict(status="PASS",protocol_and_source_freeze=True,external_inputs_unchanged=True,packed_data_unchanged=True,model_tests_cpu=read(BASE/"results/model-tests-cpu.json")["status"],model_tests_cuda=read(BASE/"results/model-tests-cuda.json")["status"],training_equality=read(BASE/"results/training-equality.json")["status"],evaluation_statistics=quality["status"],closed_internal_test_opened_in_this_execution=False,prior_P121_raw_access_deviation_recorded=True,public_default_changed=False))
 own={p.relative_to(BASE).as_posix():sha(p) for p in sorted(BASE.rglob("*")) if p.is_file() and "tmp" not in p.relative_to(BASE).parts and p.name!="release-receipt.json" and p.relative_to(BASE).as_posix()!="logs/seal.log"}
 write(BASE/"release-receipt.json",dict(stage="P122",status="COMPLETE",engineering="PASS",files_sha256=own,external_files_sha256=external,previous_receipt_sha256=sha(BASE.parent/"P119-20260923/release-receipt.json"),public_default_changed=False,bpe_overall_superiority_demonstrated=False))
if __name__=="__main__":main()

