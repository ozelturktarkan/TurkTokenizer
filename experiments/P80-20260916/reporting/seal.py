import sys,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from p80_common import *
def seal():
 verify();v2=read(BASE/"protocol-v2.json")
 assert sha(BASE/"protocol-v1.json")==v2["previous_protocol_sha256"]
 for n,h in v2["files_sha256"].items():assert sha(BASE/n)==h,n
 checks=protected()
 import p80_native
 checks.update(p80_native.verify_old());p80_native.verify_protocol()
 s=read(BASE/"summary.json");assert s["status"]=="PASS" and s["all_nine_classifiers_bitwise_reproduced"]
 samples=list((BASE/"results").glob("benchmark-*.json"));assert len(samples)==12
 assert sum(read(p)["roundtrip_calls"] for p in samples)==504
 for p in samples:
  r=read(p);assert r["status"]=="PASS"
  if r["arm"]=="p78":assert r["native_checkpoints"][-1]["counters"]["forbidden_python_rule_calls"]==0
 lengths=read(BASE/"results/lengths-v1.json")
 assert lengths["native"]["counters"]["forbidden_python_rule_calls"]==0
 assert lengths["native_final"]["returncode"]==0
 assert not list((BASE/"tmp").iterdir()),"temporary files remain"
 assert not list(BASE.rglob("__pycache__")),"bytecode files found"
 note=SOURCE/"DEVAM-NOKTASI-P80.md";assert note.exists()
 assert "Durum: tamamlandı" in note.read_text(encoding="utf-8-sig")
 paths=[p for p in sorted(BASE.rglob("*")) if p.is_file() and p.name!="release-receipt.json"]
 write(BASE/"release-receipt.json",dict(stage="P80",status="PASS",created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
  files_sha256={str(p.relative_to(BASE)).replace("\\","/"):sha(p) for p in paths},files=len(paths),total_bytes=sum(p.stat().st_size for p in paths),
  continuation_sha256={str(note):sha(note)},protected_counts=checks,previous_receipts_sha256={str(p):sha(p) for p in [P78/"closure-receipt.json",P79/"release-receipt.json",P56/"release-receipt.json"]},
  p78_binary_sha256=sha(P78/"bin/a1_rules_v1.exe"),raw_f32_sha256=sha(BASE.parent/"P71-20260915/data/weights-f32.bin"),
  fresh_roundtrip_timed_calls=504,fresh_panel_documents=84,fresh_classifier_trainings=9,cached_review_tokenizations=2000,closed_test_used=False,public_default_changed=False,temporary_files=0))
 print("P80 SEALED",len(paths),"files",sum(p.stat().st_size for p in paths),"bytes",flush=True)
if __name__=="__main__":seal()
