"""Final immutable receipt, only after report and continuation note are complete."""
import sys,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p81_common import *
assert read(BASE/"summary.json")["status"]=="PASS"
assert read(BASE/"results/packaged-runtime.json")["status"]=="PASS"
assert read(BASE/"results/powershell-usage.json")["status"]=="PASS"
p=read(BASE/"protocol-v1.json")
for n,h in p["files_sha256"].items():assert sha(BASE/n)==h,n
counts=protected()
p56=SOURCE/"results_architecture_p56"
r=read(p56/"release-receipt.json")
for key,root in [("source_sha256",SOURCE),("artifact_sha256",p56),("documentation_sha256",SOURCE)]:
 for n,h in r[key].items():assert sha(root/n)==h,("P56",n)
counts["P56"]=sum(len(r[k]) for k in ["source_sha256","artifact_sha256","documentation_sha256"])
package=BASE/"release/TurkTokenizer-P81"
for n,h in read(package/"manifest.json")["files_sha256"].items():assert sha(package/n)==h,n
write(BASE/"results/closure-protection.json",dict(status="PASS",protected=counts,protocol_files_equal=True,package_files_equal=True,closed_test_used=False))
paths=[p for root in ["src","scripts","data","fixtures","examples","bin","logs","results","reporting","release"] for p in sorted((BASE/root).rglob("*")) if p.is_file()]
paths += [BASE/n for n in ["Cargo.toml","Cargo.lock","build.ps1","protocol-v1.json","summary.json","README.md","REPORT.md"]]
note=SOURCE/"DEVAM-NOKTASI-P81.md"
write(BASE/"release-receipt.json",dict(stage="P81",status="PASS",created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in paths},file_count=len(paths),sealed_bytes=sum(p.stat().st_size for p in paths),external_files_sha256={str(note):sha(note)},previous_receipts_sha256={str(p):sha(p) for p in [P78/"closure-receipt.json",P79/"release-receipt.json",P80/"release-receipt.json",p56/"release-receipt.json"]},protected=counts,excluded=["build/ (rebuildable Cargo cache/artifacts; tested library/example hashes recorded in results/library-check.json)","tmp/ (scratch)","inherited-src/ (unused empty preparation directory)","release-receipt.json (this receipt)"],scope="Full standalone inference migration. Frozen P21/P78 behavior, no Python interpreter/library/subprocess at runtime. Python export/validation tools preserved separately. No f32 packing or quantization. No closed TEST or new independent accuracy claim.",protocol_sha256=sha(BASE/"protocol-v1.json"),binary_sha256=sha(BASE/"bin/turktokenizer-v1.exe")))
print("SEALED",len(paths),"FILES",sum(p.stat().st_size for p in paths),"BYTES",counts,flush=True)
