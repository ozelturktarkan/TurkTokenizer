import sys,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p82_common import *
assert read(BASE/"summary.json")["accepted"]
protocol=read(BASE/"protocol-v1.json")
for n,h in protocol["files_sha256"].items():assert sha(BASE/n)==h,n
for n,h in protocol["shared_data"]["files_sha256"].items():assert sha(DATA/n)==h,n
counts=protected()
p56=SOURCE/"results_architecture_p56";r=read(p56/"release-receipt.json")
for key,root in [("source_sha256",SOURCE),("artifact_sha256",p56),("documentation_sha256",SOURCE)]:
 for n,h in r[key].items():assert sha(root/n)==h,("P56",n)
counts["P56"]=sum(len(r[k]) for k in ["source_sha256","artifact_sha256","documentation_sha256"])
package=BASE/"release/TurkTokenizer-P82"
for n,h in read(package/"manifest.json")["files_sha256"].items():assert sha(package/n)==h,n
write(BASE/"results/closure-protection.json",dict(status="PASS",protected=counts,protocol_unchanged=True,shared_models_unchanged=True,package_hashes_equal=True,closed_test_used=False))
paths=[p for folder in ["src","baseline-src","profile-src","paged-profile-src","scripts","fixtures","examples","bin","logs","results","reporting","release"] for p in sorted((BASE/folder).rglob("*")) if p.is_file()]
paths += [BASE/n for n in ["Cargo.toml","Cargo.lock","build.ps1","build-p82.ps1","setup.json","protocol-v1.json","summary.json","README.md","REPORT.md"]]
note=SOURCE/"DEVAM-NOKTASI-P82.md"
write(BASE/"release-receipt.json",dict(stage="P82",status="PASS",created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in paths},file_count=len(paths),sealed_bytes=sum(p.stat().st_size for p in paths),external_files_sha256={str(note):sha(note)},shared_model_data=dict(root=str(DATA),**read(BASE/"results/data-manifest.json")),P81_reference_receipt_sha256=sha(P81/"release-receipt.json"),protected=counts,excluded=["tmp/ scratch and unit-test data","build/ and build-native/ reproducible local build output if created","release-receipt.json itself"],binary_sha256=sha(BASE/"bin/turktokenizer-v1.exe"),scope="Bounded page reader plus exact-length candidate cache. Frozen behavior and raw f32 unchanged. No Python in runtime. Shared existing model data to fit V disk; no earlier files removed."))
print("SEALED",len(paths),"FILES",counts,flush=True)
