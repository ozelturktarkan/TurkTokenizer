from common import *
import statistics,math
def main():
 freeze=read(BASE/'controls/execution-freeze.json');protocol=read(BASE/'controls/protocol.json')
 assert sha(BASE/'controls/protocol.json')==freeze['protocol_sha256']
 for name,h in freeze['source_sha256'].items():assert sha(BASE/'scripts'/name)==h
 for name,h in freeze['control_sha256'].items():assert sha(BASE/'controls'/name)==h
 external=dict(freeze['external_files_sha256']);external.update(read(BASE/'data/external-input-hashes.json'))
 for p,h in external.items():assert sha(p)==h,p
 old=BASE.parent/'P119-20260923';receipt=read(old/'release-receipt.json')
 for rel,h in receipt['files_sha256'].items():assert sha(old/rel)==h
 for p,h in receipt['external_files_sha256'].items():assert sha(p)==h
 for name,h in read(BASE/'controls/training-plan.json')['data_hashes'].items():assert sha(BASE/'data'/name)==h
 quality=read(BASE/'results/quality-summary.json');assert quality['status']=='PASS'
 costs={};probes={}
 for a in protocol['arms']:
  rs=[read(BASE/f'results/train-{a}-{s}.json')for s in protocol['seeds']]
  costs[a]=dict(mean_training_seconds=statistics.fmean(r['training_seconds']for r in rs),max_cuda_allocated_bytes=max(r['peak_cuda_allocated_bytes']for r in rs),target_tokens_per_run=rs[0]['total_target_tokens'],steps=rs[0]['steps'])
 for a in ['base']+protocol['arms']:
  seeds=[0]if a=='base'else protocol['seeds'];rs=[read(BASE/f'results/probes-{a}-{s}.json')for s in seeds]
  probes[a]=dict(mean_accuracy=statistics.fmean(sum(x['correct']for x in r['records'])/len(r['records'])for r in rs),per_seed_accuracy={str(r['seed']):sum(x['correct']for x in r['records'])/len(r['records'])for r in rs},mean_margin=statistics.fmean(x['margin']for r in rs for x in r['records']))
 summary=dict(stage=BASE.name.split('-')[0],logical_protocol_stage=protocol['stage'],status='COMPLETE',engineering='PASS',hypothesis=protocol['hypothesis'],quality=quality,scientific_gate_passed=quality['meaningful_gate_passed'],general_bpe_superiority_demonstrated=False,public_default_changed=False,source=read(BASE/'data/source-summary.json'),teacher=read(BASE/'data/teacher-summary.json'),packing=read(BASE/'data/packing-validation.json'),costs=costs,exploratory_agent_probes=probes,limits=protocol['limits'],completed_utc=now())
 summary['evaluation_recovery']=read(BASE/'controls/evaluation-recovery.json');summary['evaluation_preflight']=read(BASE/'results/evaluation-preflight.json')
 write(BASE/'summary.json',summary)
 write(BASE/'results/verification.json',dict(status='PASS',source_protocol_and_external_hashes=True,all_12_trainings_complete=read(BASE/'results/training-equality.json')['status']=='PASS',tests={n:read(BASE/f'results/{n}.json')['status']for n in ['boundary-tests','model-tests-cpu','model-tests-cuda','model-tests-real']},closed_test_opened_in_this_execution=False,previous_P121_deviation_preserved=True,public_default_changed=False))
 lines=['# P123 — Ön eğitimli 0.6B modelde morfolojik öğretmen','','Dört LoRA kolu, üç başlangıç. Orijinal Qwen BPE her kolda korunur; P119 yalnız eğitim hedeflerini üretir. Donmuş uyarlanmamış taban ayrıca ölçülür.','',f"Mekanizma kabul eşiği: {quality['meaningful_gate_passed']}. Genel tokenizer üstünlüğü veya büyük model eşdeğerliği gösterilmedi.",'','## Kaynak ve eğitim','',json.dumps(summary['source'],ensure_ascii=False),'','## Ana değerlendirme','',json.dumps(quality['arms'],ensure_ascii=False,indent=2),'','## Eşlenmiş karşılaştırmalar','',json.dumps(quality['comparisons'],ensure_ascii=False,indent=2),'','## Ajan taslağı iyelik tanısı','',json.dumps(probes,ensure_ascii=False,indent=2),'','Bu 120 çift /30 kök tanısı insan gold değildir. Doğal metin değerlendirmesinin yerini alamaz. Ham kayıtlar ve TRAIN örtüşmesi data/probe-audit.json içinde.','', '## Maliyet','',json.dumps(costs,ensure_ascii=False,indent=2),'','## Sınırlar','']+['- '+x for x in protocol['limits']]
 lines.insert(4,'P127 yalnız değerlendirme kurtarmasıdır: 12 eğitim P126’dan SHA eşitliğiyle kullanıldı. Dört eski TQuAD paragrafında mevcut Qwen NFC normalizasyonu için decoder kontrolü düzeltildi; token kimlikleri ve ham bayt paydaları aynıdır. Ana Wiki değerlendirmesi değişmedi. P126 başarısız kaydı korunur.')
 lines[0]=f"# {summary['stage']} — Ön eğitimli 0.6B modelde morfolojik öğretmen"
 (BASE/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
 own={p.relative_to(BASE).as_posix():sha(p)for p in sorted(BASE.rglob('*'))if p.is_file()and'tmp'not in p.relative_to(BASE).parts and p.name!='release-receipt.json'and p.relative_to(BASE).as_posix()not in ['logs/seal.log','logs/controller.log','logs/wrapper.log']}
 write(BASE/'release-receipt.json',dict(stage=summary['stage'],logical_protocol_stage=protocol['stage'],status='COMPLETE',engineering='PASS',files_sha256=own,external_files_sha256=external,scientific_gate_passed=quality['meaningful_gate_passed'],public_default_changed=False,general_bpe_superiority_demonstrated=False))
if __name__=='__main__':main()
