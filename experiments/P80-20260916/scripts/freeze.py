import sys,platform,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p80_common import *
def freeze():
 assert not (BASE/"protocol-v1.json").exists()
 checks=protected()
 import p80_native
 checks.update(p80_native.verify_old());p80_native.verify_protocol()
 files={str(p.relative_to(BASE)).replace("\\","/"):sha(p) for root in [BASE/"scripts",BASE/"data"] for p in sorted(root.rglob("*")) if p.is_file()}
 write(BASE/"protocol-v1.json",dict(stage="P80 comparison of unchanged P78",created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
  files_sha256=files,p78_binary_sha256=sha(P78/"bin/a1_rules_v1.exe"),raw_f32_sha256=sha(BASE.parent/"P71-20260915/data/weights-f32.bin"),
  previous_receipts_sha256={str(p):sha(p) for p in [P78/"closure-receipt.json",P79/"release-receipt.json",P56/"release-receipt.json"]},protected_counts=checks,
  benchmark_order=[["legacy_p21","p78","bpe32k","fallback2304"],["fallback2304","bpe32k","p78","legacy_p21"],["bpe32k","legacy_p21","fallback2304","p78"]],
  measurement=dict(processes_per_arm=3,first_encounter_documents=14,warm_repeats=2,ordinals=read(BASE/"data/resource-audit-plan.json")["ordinals"],summary="median of three fresh-process samples",memory="Sum of current working sets of worker and all descendants at phase boundaries; shared pages can be counted more than once; not a simultaneous peak measurement",interpreter_startup_included=False,reference_inference_inside_timing=False),
  validation=dict(fresh_documents=84,full_result_hash_and_ids_vs_P59=True,roundtrip_all_arms=True,review_ids="Reuse P56 cache verified against unchanged P78 by sealed 2084-document regression",classifiers="Freshly train original three seeds for each arm: 1600 train and 400 evaluation reviews; original algorithm/parameters/bootstrap",closed_test=False,new_independent_accuracy_claim=False),
  user_decision="Return to P78; accept native 10.0546875 MiB peak; no f32 packing or quantization; P79 preserved as history",public_default_changed=False,
  runtime=dict(python=sys.version,executable=sys.executable,platform=platform.platform())))
 print("PROTOCOL FROZEN",len(files),checks,flush=True)
if __name__=="__main__":freeze()
