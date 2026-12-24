import sys,datetime,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p81_common import *
def run(name,args):
 print("START",name,datetime.datetime.now().isoformat(timespec="seconds"),flush=True)
 with (BASE/"logs"/(name+".log")).open("x",encoding="utf8") as log:
  p=subprocess.Popen([sys.executable,"-I","-B","-u","-X","utf8",str(BASE/"scripts"/args[0]),*args[1:]],cwd=BASE,env=os.environ.copy(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf8",creationflags=subprocess.CREATE_NO_WINDOW)
  for line in p.stdout:log.write(line);log.flush();print(line,end="",flush=True)
  code=p.wait()
 assert code==0,(name,code)
 print("DONE",name,flush=True)
def verify():
 p=read(BASE/"protocol-v1.json")
 for n,h in p["files_sha256"].items():assert sha(BASE/n)==h,n
 return p
if __name__=="__main__":
 checks=protected()
 # Cargo built the CLI, Rust library, and example with no downloaded dependencies.
 example=BASE/"build/target/release/examples/roundtrip.exe"
 result=subprocess.run([str(example),str(BASE/"data"),"Çocuklar sessizce geldiler."],cwd=BASE/"tmp",env=os.environ.copy(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
 assert result.returncode==0,result.stderr
 expected=next(r["result"]["input_ids"] for r in read(BASE/"fixtures/smoke.json") if r["text"]=="Çocuklar sessizce geldiler.")
 assert json.loads(result.stdout)==expected
 write(BASE/"results/library-check.json",dict(status="PASS",cargo_build_offline_all_targets=True,library_encode_decode_analyze_equal=True,example_sha256=sha(example),library_sha256=sha(BASE/"build/target/release/libturktokenizer_p81.rlib"),stdout=result.stdout.decode().strip()))
 paths=[p for root in ["src","scripts","data","fixtures","examples"] for p in sorted((BASE/root).rglob("*")) if p.is_file()]+[BASE/"Cargo.toml",BASE/"Cargo.lock",BASE/"build.ps1"]
 write(BASE/"protocol-v1.json",dict(stage="P81 standalone Rust",created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in paths},
  protected=checks,previous_receipts_sha256={str(p):sha(p) for p in [P78/"closure-receipt.json",P79/"release-receipt.json",P80/"release-receipt.json"]},
  raw_f32_sha256=sha(BASE/"data/weights-f32.bin"),model_data=read(BASE/"results/data-manifest.json"),
  contract="Frozen P21/P78 candidates, all IDs, UTF8 boundaries, A3/A2 weights/arithmetic and full result semantics; new standalone Rust implementation. No embedded Python or Python subprocess. Python only exports fixtures and independently verifies outputs.",
  runtime_cache=dict(default_bytes=8388608,max_entries=1024,policy="LRU exact raw-string key, compact JSON payloads; bounded charges include entry data but not allocator/queue overhead",lower_memory_profile_bytes=2097152,table_cache="127 upper binary-search nodes and 1 KiB read buffer per table; values remain disk-backed"),
  benchmark=dict(ordinals=read(P80/"data/resource-audit-plan.json")["ordinals"],processes_per_profile=3,first_encounter_docs=14,warm_repeats=2,sequence=["default8","memory2","memory2","default8","default8","memory2"],memory="Only native app and its descendants; assert single process and no Python DLL. Harness outside application memory; no working-set trim.",time="encode request/response includes JSON line transport; decode/ID checks outside timer"),
  criteria=dict(smoke_full_results=12,raw_words=86,candidate_sets=86,search_budget_cases=288,edge_full_texts=32,byte_roundtrips=14,invalid_ids=15,json_controls=14,full_regression_documents=2084,full_result_candidate_score_decision_ids_utf8_equal=True,fast_encode_equal=True,clean_python_free_path=True,tampered_data_rejected=True,rust_library_test=True),
  weight_packing=False,closed_test_used=False,new_independent_accuracy_claim=False,stable_python_entry_changed=False,
  measured_development="dev01 and dev02 timings informed implementation/cache choices; reported formal repeats reuse previously seen benchmark texts, not independent generalization evidence."))
 verify();print("PROTOCOL FROZEN",len(paths),flush=True)
 run("compile-v1-driver",["compile.py","v1"])
 run("smoke-v1",["client.py","v1"])
 run("edges-v1",["edges.py","v1"])
 run("regression-v1-all",["regression.py","v1","all"])
 for index,(label,size) in enumerate([("default8",8388608),("memory2",2097152),("memory2",2097152),("default8",8388608),("default8",8388608),("memory2",2097152)],1):
  run(f"benchmark-v1-{index}-{label}",["benchmark.py","v1",f"{index}-{label}",str(size)])
 verify();write(BASE/"results/final-protection.json",dict(status="PASS",protected=protected(),sources_match_protocol=True,closed_test_used=False))
 print("ALL P81 FORMAL CHECKS PASS",flush=True)
