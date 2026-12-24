"""Frozen P72 v1: verify exact native features, then existing full regression."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from p72_common_v2 import *
import itertools,random,time,unicodedata as ud
def compile_core():
    old=verify_old()
    args=[str(RUST),str(BASE/"src/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(BASE/"bin/features_v1.exe")]
    files=[*sorted((BASE/"src").glob("*.rs")),*sorted((BASE/"scripts").glob("*.py")),BASE/"data/unicode-generation.json"]
    write(BASE/"protocol-v1.json",dict(stage="P72",files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in files},
        previous_receipts={s:sha(b/"release-receipt.json") for s,b in (("P70",P70),("P71",P71))},raw_weights_sha256=sha(P71/"data/weights-f32.bin"),
        a1_contract_id=read(P70/"summary.json")["a1_contract_id"],a2_model_sha256=read(P70/"summary.json")["a2_model_sha256"],a3_manifest_sha256=read(P70/"summary.json")["a3_model_manifest_sha256"],
        protected_files=old,unicode=ud.unidata_version,python=sys.version,compiler=args,rust=subprocess.check_output([str(RUST),"--version","--verbose"],text=True),
        criteria="Exact Unicode/Turkish lower and first-character uppercase, full local/context CRC32 arrays, split feature indices, and all three score bits. Then 2084 old regression documents / 67594 candidate calls, full result/decision/ID/UTF8 hashes.",
        scope="Native A3 feature+sum component. The complete tokenizer remains Python-backed and is not claimed below 10 MiB.",closed_test_used=False,new_accuracy_claim=False,stable_selection_changed=False,no_working_set_trim=True))
    with (BASE/"logs/compile-v1.log").open("x",encoding="utf8") as f:
        r=subprocess.run(args,cwd=BASE,env=os.environ,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    assert r.returncode==0,"preserved compile-v1.log"
    print("COMPILE PASS",flush=True)
def unicode_cases():
    # Exhaust every Unicode scalar in isolation and both final-sigma contexts.
    for cp in range(0x110000):
        if 0xD800<=cp<=0xDFFF:continue
        c=chr(cp)
        yield c
        yield "AΣ"+c+"A"
        yield "A"+c+"Σ"
    for cp in range(0x110000):
        if 0xD800<=cp<=0xDFFF:continue
        d=ud.decomposition(chr(cp))
        if d and not d.startswith("<"):yield "".join(chr(int(x,16)) for x in d.split())
    for cp in range(0xAC00,0xD7A4):yield ud.normalize("NFD",chr(cp))
    for n in (0,1,2,3,4,8,16):
        yield "I\u0307İIıi"+"AΣ\u0301" * n
    marks=["\u0300","\u0301","\u0307","\u0323","\u0345","\u0315","\u0334"]
    for seq in itertools.permutations(marks,3):
        for prefix in ("A","I","İ","", "Σ"):yield prefix+"".join(seq)+"Σ"
    rng=random.Random(72);alphabet=list("IİıiAaΣσς가각Åǅǰͅ")+marks+["\U0001d400","\U0001f600","'"," ","\u200d"]
    for _ in range(10000):yield "".join(rng.choices(alphabet,k=rng.randrange(0,40)))
def normalization():
    from r5.lexicon import lower
    c=Client();count=0;digest=hashlib.sha256();iterator=iter(unicode_cases())
    while batch:=list(itertools.islice(iterator,256)):
        actual=c.norm(batch)
        for s,row in zip(batch,actual):
            expected=(lower(s),s[:1].isupper())
            if row!=expected:
                write(BASE/"results/unicode-failure.json",dict(input=s,actual=row,expected=expected,index=count))
                raise AssertionError("Unicode mismatch preserved")
            digest.update(packed(s));digest.update(packed(row[0]));digest.update(bytes([row[1]]));count+=1
        if count%131072==0:print("UNICODE",count,flush=True)
    result=dict(status="PASS",cases=count,validation_sha256=digest.hexdigest(),memory=c.close(),unicode=ud.unidata_version)
    write(BASE/"results/unicode-v1.json",result);print("UNICODE PASS",count,flush=True)
def native_scores(model,client,counter):
    ranker=model._engine.ranker;original=ranker.score
    groups=model._p68_scopes[1]["feature_groups"];indices_fn=model._p68_scopes[1]["features"]
    def score(words,index,paths):
        expected=original(words,index,paths)
        actual=client.features(words,index,[p["key"] for p in paths]);out=[];evidence={}
        for path,row,total in zip(paths,actual,expected):
            local,context,indices,score_bits=row
            assert (local,context)==groups(words,index,path),"feature groups"
            assert indices==indices_fn(words,index,path,ranker.layout),"feature indices"
            e=ranker._evidence_scores[path["key"]]
            assert score_bits==[bits(v) for v in e] and score_bits[0]==bits(total),"score bits"
            values=tuple(struct.unpack("<f",struct.pack("<I",b))[0] for b in score_bits)
            out.append(values[0]);evidence[path["key"]]=values
            counter["candidate_vectors"]+=1;counter["feature_indices"]+=len(indices)
        ranker._evidence_scores=evidence
        return out
    ranker.score=score
    return original
def pilot():
    from p60_support import CASES,object_digest
    import optimized_p68
    m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));c=Client();counter=dict(candidate_vectors=0,feature_indices=0)
    original=native_scores(m,c,counter);rows=[]
    expected=read(P71/"results/reference-cases.json")
    for text,e in zip(CASES,expected):
        r=m.analyze_sentence(text);assert object_digest(r)==e["result_sha256"]
        assert m.decode(r["input_ids"])==text
        rows.append(dict(text=text,result_sha256=object_digest(r)))
    m._engine.ranker.score=original;assert m.verify_integrity();m.close()
    # Exercise JSON escapes and wider context independently of the corpus.
    from path_ranker_p21 import feature_groups,features
    synthetic=0
    roots=["İzmir","😀","a\"b\\c\n","AΣ\u0301","\u0000","", "e\u0301"]
    for root in roots:
        events=[["CASE_LOC","NOUN"],["POSS_3SG","NOUN"],["AGR_3SG","VERB"],["PART_X","ADJ"],["CONV_X","ADV"],["DERIV_X","NOUN"]]
        for ascii_json in (False,True):
            key=json.dumps([root,"NOUN",events,"VERB"],ensure_ascii=ascii_json)
            for stop in (".",";","!","?",",","—"):
                words=["İSTANBUL","AΣ","I\u0307","😀","abc",stop,"Son"]*4
                for index in (0,3,12,20,27):
                    local,context,ids,_=c.features(words,index,[key])[0]
                    assert (local,context)==feature_groups(words,index,{"key":key})
                    assert ids==features(words,index,{"key":key})
                    synthetic+=1
    write(BASE/"results/pilot-v1.json",dict(status="PASS",cases=rows,counters=counter,synthetic_vectors=synthetic,memory=c.close()))
    print("PILOT PASS",counter,synthetic,flush=True)
def regression():
    from p60_support import corpus,reference_rows,Trace,object_digest
    import optimized_p68
    docs=corpus();expected=reference_rows();m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0))
    c=Client();counter=dict(candidate_vectors=0,feature_indices=0);original_score=native_scores(m,c,counter)
    analyzer=m._engine.analyzer;ranker=m._engine.ranker;original_candidates=analyzer.candidates;original_choose=ranker.choose;t=Trace(m)
    calls=0;started=time.perf_counter()
    with (BASE/"results/regression-v1.jsonl").open("x",encoding="utf8") as f:
        for i,d in enumerate(docs,1):
            t.reset();r=m.analyze_sentence(d["text"]);e=expected[d["id"]]
            assert r["input_ids"]==d["expected"] and m.decode(r["input_ids"]).encode("utf8")==d["text"].encode("utf8")
            result_sha=object_digest(r);trace_sha=object_digest(t.rows)
            assert result_sha==e["result_sha256"] and trace_sha==e["candidate_scores_sha256"],d["id"]
            assert len(t.rows)==e["occurrences"];calls+=len(t.rows)
            f.write(json.dumps(dict(id=d["id"],result_sha256=result_sha,candidate_scores_sha256=trace_sha,occurrences=len(t.rows),native_vectors=counter["candidate_vectors"],ids_equal=True,utf8_equal=True))+"\n")
            if i%100==0 or i==len(docs):f.flush();print("REGRESSION",i,"calls",calls,"vectors",counter["candidate_vectors"],flush=True)
    assert calls==67594
    analyzer.candidates=original_candidates;ranker.choose=original_choose;ranker.score=original_score
    assert m.verify_integrity();m.close()
    write(BASE/"results/regression-v1.json",dict(status="PASS",documents=len(docs),candidate_calls=calls,counters=counter,memory=c.close(),validation_elapsed_seconds=time.perf_counter()-started,not_a_speed_benchmark=True,closed_test_used=False,all_outputs_exact=True))
    print("REGRESSION PASS",calls,flush=True)
if __name__=="__main__":
    supplement=read(BASE/"protocol-harness-v2.json")
    assert sha(BASE/"protocol-v1.json")==supplement["prior_protocol_sha256"]
    assert sha(BASE/"bin/features_v1.exe")==supplement["binary_sha256"]
    for name,value in supplement["harness_files_sha256"].items():assert sha(BASE/name)==value,name
    mode=sys.argv[1]
    assert mode!="compile","Reuse verified native v1; this revision only fixes the Python module name collision."
    if mode=="compile":compile_core()
    else:
        verify_protocol()
        globals()[mode]()
