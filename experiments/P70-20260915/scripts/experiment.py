"""Fixed P70 experiments: replicated comparison, full trace, long stream."""
from p70_common import *
import argparse,subprocess,time,statistics
PYTHON=Path("C:/Program Files/Python311/python.exe")
def create(arm):
    import optimized_p68
    if arm=="p68":return optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0))
    import optimized_p70
    return optimized_p70.load(limits=optimized_p70.CacheLimits(128,262144,65536),
                             feature_limits=optimized_p70.FeatureCacheLimits(128,128,0))
def cache_state(m):
    result=dict(provider=m._provider.info(),features={n:f.cache_info()._asdict() for n,f in m._p68_caches.items()},lookup=m._engine.codec.lookup.cache_info())
    for row in (result["provider"]["raw"],result["provider"]["candidates"]):
        assert row["entries"]<=row["max_entries"] and row["charged_bytes"]<=row["max_bytes"]
    assert all(r["currsize"]<=r["maxsize"] for r in result["features"].values())
    return result
def protocol():
    p=read(BASE/"protocol.json")
    for name,sha in p["experiment_sources_sha256"].items():assert digest(BASE/name)==sha,name
    for name,sha in p["input_sources_sha256"].items():assert digest(SOURCE/name)==sha,name
    assert digest(BASE/"data/manifest.json")==p["image_manifest_sha256"]
    return p
def benchmark(arm,trial):
    p=protocol();docs=timed_docs();expected=reference_rows()
    assert object_digest(docs)==p["timed_input_sha256"]
    before=memory();start=time.perf_counter();m=create(arm);load=time.perf_counter()-start;loaded=memory()
    phases=[]
    for turn in (1,2,3):
        analyzed=decoded=0.
        for d in docs:
            start=time.perf_counter();result=m.analyze_sentence(d["text"]);analyzed+=time.perf_counter()-start
            start=time.perf_counter();back=m.decode(result["input_ids"]);decoded+=time.perf_counter()-start
            assert result["input_ids"]==d["expected"] and back.encode("utf8")==d["text"].encode("utf8")
            assert object_digest(result)==expected[d["id"]]["result_sha256"]
            del result,back
        row=dict(turn=turn,analyze_seconds=analyzed,decode_seconds=decoded,memory=memory(),caches=cache_state(m))
        phases.append(row)
        print("BENCH",trial,arm,turn,"RSS MiB",round(row["memory"]["working_set_bytes"]/2**20,2),"analyze",round(analyzed,2),flush=True)
    info=m.info();assert m.verify_integrity();m.close()
    write(BASE/"results"/f"benchmark-{trial}-{arm}.json",dict(status="PASS",arm=arm,trial=trial,documents=142,passes=3,
        before=before,loaded=loaded,load_seconds=load,phases=phases,runtime=info,
        all_results_ids_utf8_exact=True,no_trace_profiler_or_trim_during_measurement=True))
def regression():
    protocol();docs=corpus();expected=reference_rows();m=create("p70");t=Trace(m);count=0
    with (BASE/"results"/"regression.jsonl").open("x",encoding="utf8") as out:
        for i,d in enumerate(docs,1):
            t.reset();r=m.analyze_sentence(d["text"])
            assert r["input_ids"]==d["expected"] and m.decode(r["input_ids"]).encode("utf8")==d["text"].encode("utf8")
            result_sha=object_digest(r);trace_sha=object_digest(t.rows);row=expected[d["id"]]
            assert result_sha==row["result_sha256"] and trace_sha==row["candidate_scores_sha256"],d["id"]
            assert len(t.rows)==row["occurrences"];count+=len(t.rows)
            out.write(json.dumps(dict(id=d["id"],result_sha256=result_sha,candidate_scores_sha256=trace_sha,occurrences=len(t.rows),ids_equal=True,utf8_equal=True))+"\n")
            if i%100==0 or i==len(docs):
                out.flush();print("REGRESSION",i,len(docs),"candidate calls",count,flush=True)
    assert count==67594
    # Trace deliberately wraps methods: discard this worker after its validation.
    m.close()
    write(BASE/"results"/"regression-summary.json",dict(status="PASS",documents=len(docs),candidate_calls=count,
        all_results_candidates_all_scores_ids_utf8_exact=True,memory_is_not_benchmarked_here=True))
def stream():
    protocol();docs=corpus();expected=reference_rows();before=memory();start=time.perf_counter();m=create("p70")
    load=time.perf_counter()-start;loaded=memory();passes=[];calls=0
    with (BASE/"results"/"stream-checkpoints.jsonl").open("x",encoding="utf8") as checkpoints,(BASE/"results"/"stream-validation.jsonl").open("x",encoding="utf8") as journal:
        def checkpoint(turn,n):
            row=dict(turn=turn,documents=n,memory=memory(),caches=cache_state(m))
            checkpoints.write(json.dumps(row)+"\n");checkpoints.flush()
            print("STREAM",turn,n,"RSS MiB",round(row["memory"]["working_set_bytes"]/2**20,2),"private",round(row["memory"]["private_commit_bytes"]/2**20,2),flush=True)
        checkpoint(0,0)
        for turn in (1,2,3):
            start=time.perf_counter();analyzed=decoded=0.
            for i,d in enumerate(docs,1):
                begin=time.perf_counter();result=m.analyze_sentence(d["text"]);analyzed+=time.perf_counter()-begin
                begin=time.perf_counter();back=m.decode(result["input_ids"]);decoded+=time.perf_counter()-begin
                assert result["input_ids"]==d["expected"] and back.encode("utf8")==d["text"].encode("utf8")
                sha=object_digest(result);assert sha==expected[d["id"]]["result_sha256"],d["id"]
                journal.write(json.dumps(dict(turn=turn,id=d["id"],result_sha256=sha,ids_equal=True,utf8_equal=True))+"\n")
                calls+=1;del result,back
                if i%200==0 or i==len(docs):journal.flush();checkpoint(turn,i)
            row=dict(turn=turn,documents=len(docs),analyze_seconds=analyzed,decode_seconds=decoded,
                total_seconds=time.perf_counter()-start,memory=memory(),caches=cache_state(m))
            passes.append(row);write(BASE/"results"/f"stream-pass-{turn}.json",row)
            assert m.verify_integrity()
    info=m.info();store=m._p70_store;image=m._engine.codec._p63_image.map;surface=m._surface_table.map
    m.close();m.close();assert store.closed and image.closed and surface.closed
    write(BASE/"results"/"stream-summary.json",dict(status="PASS",documents_per_pass=len(docs),calls=calls,passes=passes,
        before=before,loaded=loaded,load_seconds=load,runtime=info,all_results_ids_utf8_exact=True,
        all_cache_bounds_respected=True,sqlite_and_mmaps_closed=True,no_working_set_trim=True,
        last_pass_private_growth_mib=(passes[-1]["memory"]["private_commit_bytes"]-passes[-2]["memory"]["private_commit_bytes"])/2**20,
        target_under_10_mib=all(p["memory"]["working_set_bytes"]<10*2**20 for p in passes),
        scope="Direct process with the same retained 2084 inputs and reference hashes as P69. Historical P69 comparison, not a simultaneous replicated long-stream experiment. OS file cache and parent process excluded in both."))
    print("STREAM PASS",calls,flush=True)
def execute(mode,arm=None,trial=None):
    name=mode+(f"-{trial}-{arm}" if arm else "")
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",PYTHONHASHSEED="70",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",
             TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),TOKENIZERS_PARALLELISM="false")
    args=[str(PYTHON),"-s","-B","-u","-X","utf8",str(Path(__file__)),mode]
    if arm:args += ["--arm",arm,"--trial",str(trial)]
    with (BASE/"logs"/(name+".log")).open("x",encoding="utf8") as out:
        p=subprocess.run(args,cwd=BASE,env=env,stdout=out,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    if p.returncode:raise RuntimeError(name+" failed; see preserved log")
    print("COMPLETE",name,flush=True)
def freeze():
    assert read(BASE/"results"/"pilot.json")["status"]=="PASS"
    verify_sources()
    inputs=read(PRIOR/"protocol.json")["input_files_sha256"]
    files={p.relative_to(BASE).as_posix():digest(p) for p in sorted((BASE/"scripts").glob("*.py"))}
    write(BASE/"protocol.json",dict(stage="P70",purpose="Reduce total worker RSS towards <10 MiB while preserving frozen P21 outputs.",
        order=[["p68","p70"],["p70","p68"],["p68","p70"]],timed_documents=142,timed_passes=3,timed_input_sha256=object_digest(timed_docs()),
        regression_documents=2084,regression_candidate_calls=67594,long_stream_passes=3,long_stream_documents=2084,
        image_manifest_sha256=digest(BASE/"data"/"manifest.json"),experiment_sources_sha256=files,input_sources_sha256=inputs,
        candidate=dict(provider_entries=128,candidate_bytes=262144,raw_bytes=65536,identity=128,descriptors=128,hash_feature=0,sqlite_cache_kib=512,sqlite_mmap=0),
        criteria=dict(functional="All table values, candidates, every score bit, decisions, full results, IDs and UTF-8 exact; instance isolation and closure pass.",
            memory="Report matched three-process median final RSS, clean full-stream end and peak working set. Ultimate target <10 MiB; do not call it achieved by subtracting runtime or force-trimming pages.",
            time="Report all per-pass times and three-process median ratio. No user speed acceptance quota was supplied; do not hide tradeoffs.",
            plateau="Report last-pass private memory delta as a finite observation only."),
        no_working_set_trim=True,no_gc_during_benchmark=True,all_experiment_writes_on_v=True,
        closed_test_used=False,independent_accuracy_claim=False,stable_selection_changed=False))
    print("P70 PROTOCOL FROZEN",flush=True)
def run():
    p=protocol()
    for trial,order in enumerate(p["order"]):
        for arm in order:execute("benchmark",arm,trial)
    execute("regression")
    execute("stream")
    write(BASE/"results"/"execution-complete.json",dict(status="PASS"))
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("mode",choices=["freeze","run","benchmark","regression","stream"])
    parser.add_argument("--arm",choices=["p68","p70"]);parser.add_argument("--trial",type=int)
    args=parser.parse_args()
    if args.mode=="benchmark":benchmark(args.arm,args.trial)
    else:globals()[args.mode]()

