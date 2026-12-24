
from common import *
import subprocess,time
def execute(name,script,args=(),gpu=False):
 log("START "+name);started=time.perf_counter();env=os.environ.copy()
 env["PYTHONPATH"]=str(ROOT/".deps-s06");env["CUDA_LAUNCH_BLOCKING"]="1"
 with (BASE/"logs"/(name+".log")).open("xb") as f:
  p=subprocess.run([str(PYTHON) if gpu else sys.executable,"-B","-X","utf8",str(BASE/"scripts"/script),*map(str,args)],env=env,cwd=BASE,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 if p.returncode:raise RuntimeError((name,p.returncode))
 log(f"END {name} seconds={time.perf_counter()-started:.1f}")
def main():
 old=BASE.parent/"P120-20260923"
 assert sha(BASE/"controls/protocol.json")==sha(old/"controls/protocol.json")=="0592c2f2d3a5c04e6fede7568227bf01fb99c50a567a928f46e7f4fb6f64cd42"
 frozen={p.name:sha(p) for p in sorted((BASE/"scripts").glob("*.py"))}
 write(BASE/"controls/execution-freeze.json",dict(at=now(),source_sha256=frozen,failed_P120_event_sha256=sha(BASE.parent/"completion-controller-v1/events/P120-20260923.json"),protocol_sha256=sha(BASE/"controls/protocol.json")))
 execute("sources","prepare_data.py",["sources"])
 execute("teacher-tests","teacher_features.py",["--self-test"])
 execute("teacher","teacher_features.py",["--input",BASE/"data/train.json","--output",BASE/"data/teacher.jsonl","--schema",BASE/"data/teacher-schema.json","--summary",BASE/"data/teacher-summary.json"])
 execute("packing","prepare_data.py",["pack"])
 execute("resource-probe","resource_probe.py",gpu=True)
 r=read(BASE/"results/resource-probe.json")
 for name,h in frozen.items():assert sha(BASE/"scripts"/name)==h,name
 ext=read(BASE/"data/external-input-hashes.json")
 prior=BASE.parent/"P119-20260923";receipt=read(prior/"release-receipt.json")
 for rel,h in receipt["files_sha256"].items():assert sha(prior/rel)==h,rel
 for path,h in receipt["external_files_sha256"].items():assert sha(path)==h,path
 for path,h in ext.items():assert sha(path)==h,path
 ext[str(prior/"release-receipt.json")]=sha(prior/"release-receipt.json")
 summary=dict(stage="P121",status="COMPLETE",engineering="PASS",scope="Frozen P120 data preparation and host/CUDA resource diagnosis; no model training or quality evaluation",resource=r,sources=read(BASE/"data/source-summary.json"),teacher=read(BASE/"data/teacher-summary.json"),packing=read(BASE/"data/packing-validation.json"),scientific_protocol_changed=False,quality_outcome=None,general_bpe_superiority_demonstrated=False)
 write(BASE/"summary.json",summary)
 (BASE/"REPORT.md").write_text("# P121 — P120 hazırlığı ve bellek tanısı\n\nP120 GPU geri yayılımında bellek ayıramadı. Eğitim ve doğruluk değerlendirmesi başlamadı; başarısız çalışma kazanım sayılmadı.\n\nBu aşama sabit protokole göre kaynak/örtüşme denetimini, yalnız TRAIN morfoloji hedeflerini ve kayıpsız BPE paketlemesini tamamladı.\n\nGPU kaynak durumu: "+r["status"]+". Model başarımı hakkında sonuç yok.\n\nAyrıntılar summary.json ve data/overlap-audit.json içindedir. Kapalı TEST açılmadı. P21/P119 değiştirilmedi.\n",encoding="utf8")
 own={p.relative_to(BASE).as_posix():sha(p) for p in sorted(BASE.rglob("*")) if p.is_file() and "tmp" not in p.relative_to(BASE).parts and p.name!="release-receipt.json"}
 write(BASE/"release-receipt.json",dict(stage="P121",status="COMPLETE",engineering="PASS",files_sha256=own,external_files_sha256=ext,quality_result=False,public_default_changed=False,bpe_overall_superiority_demonstrated=False))
 log("P121 PREPARATION COMPLETE; quality_result=None")
if __name__=="__main__":
 try:main()
 except Exception as e:
  if not (BASE/"failure.json").exists():write(BASE/"failure.json",dict(at=now(),error=repr(e)))
  raise

