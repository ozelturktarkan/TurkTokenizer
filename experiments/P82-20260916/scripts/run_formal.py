import sys,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p82_common import *
def run(name,args):
 print("START",name,datetime.datetime.now().isoformat(timespec="seconds"),flush=True)
 with (BASE/"logs"/(name+".log")).open("x",encoding="utf8") as log:
  p=subprocess.Popen([sys.executable,"-I","-B","-u","-X","utf8",str(BASE/"scripts"/args[0]),*args[1:]],cwd=BASE,env=os.environ.copy(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf8",creationflags=subprocess.CREATE_NO_WINDOW)
  for line in p.stdout:log.write(line);log.flush();print(line,end="",flush=True)
  code=p.wait()
 assert code==0,(name,code)
 print("DONE",name,flush=True)
def verify():
 protocol=read(BASE/"protocol-v1.json")
 for n,h in protocol["files_sha256"].items():assert sha(BASE/n)==h,n
 for n,h in protocol["shared_data"]["files_sha256"].items():assert sha(DATA/n)==h,n
 return protocol
if __name__=="__main__":
 checks=protected()
 paths=[p for root in ["src","scripts","fixtures","examples"] for p in sorted((BASE/root).rglob("*")) if p.is_file()]+[BASE/n for n in ["Cargo.toml","Cargo.lock","build.ps1"]]
 manifest=read(BASE/"results/data-manifest.json")
 write(BASE/"protocol-v1.json",dict(stage="P82",created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in paths},protected=checks,P81_receipt_sha256=sha(P81/"release-receipt.json"),shared_data=dict(root=str(DATA),**manifest),
  hypothesis="Avoid repeated small OS reads with an immutable bounded page cache; discard unused String capacity using Box<str> without changing bytes.",
  runtime=dict(candidate_cache_bytes=4194304,max_entries=1024,page_bytes=4096,pages_per_file=8,model_files_using_paged_reader=13,page_payload_cap_bytes=425984,weights_unchanged=True,weights_packed=False,python_in_runtime=False),
  benchmark=dict(documents=14,runs_per_arm=3,order=["p81","v1","v1","p81","p81","v1"],P81_cache_bytes=8388608,P82_cache_bytes=4194304,first_pass="fresh application, OS disk cache not flushed",warm_passes=2,encoding_includes_transport=True,decode_checks_excluded_from_timing=True,memory="native application and descendants; assert one process/no Python DLL; no working set trim"),
  acceptance=dict(full_regression_documents=2084,exact_full_results_candidates_scores_decisions_ids_utf8=True,all_old_edge_controls=True,random_file_read_cases=12000,full_encode_documents=2084,rust_library=True,speed_and_rss_medians_improve_over_fresh_P81=True),
  closed_test_used=False,new_independent_accuracy_claim=False,public_python_loader_changed=False))
 verify();print("PROTOCOL FROZEN",len(paths),flush=True)
 run("compile-v1-driver",["compile.py","v1"])
 # Unit executable uses exactly the frozen page-cache source.
 args=[str(RUST),"--edition=2021","--test","-C","opt-level=3","-C","strip=symbols",str(BASE/"src/paged_file.rs"),"-o",str(BASE/"bin/paged-reader-v1-tests.exe")]
 env=os.environ.copy();env["P82_TEST_DIR"]=str(BASE/"tmp")
 with (BASE/"logs/page-reader-v1.log").open("x",encoding="utf8") as log:
  result=subprocess.run(args,cwd=BASE,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);assert result.returncode==0
  result=subprocess.run([str(BASE/"bin/paged-reader-v1-tests.exe"),"--nocapture"],cwd=BASE,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);assert result.returncode==0
 write(BASE/"results/page-reader-v1.json",dict(status="PASS",random_and_boundary_reads=12000,eviction_eof_seek_overflow_and_empty_read=True,source_sha256=sha(BASE/"src/paged_file.rs")))
 run("smoke-v1",["client.py","v1"])
 run("edges-v1",["edges.py","v1"])
 for i,label in enumerate(["p81","v1","v1","p81","p81","v1"],1):
  run(f"benchmark-{i}-{label}",["benchmark.py",label,str(i),"8388608" if label=="p81" else "4194304"])
 run("regression-v1-all",["regression.py","v1","all"])
 run("encode-v1-all",["long_encode.py","v1"])
 run("library-v1-driver",["library_check.py"])
 verify();write(BASE/"results/final-protection.json",dict(status="PASS",protected=protected(),sources_match_protocol=True,shared_model_data_unchanged=True,closed_test_used=False))
 print("ALL P82 FORMAL CHECKS PASS",flush=True)
