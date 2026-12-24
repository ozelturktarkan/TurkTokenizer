"""P70 edge cases, table access, output isolation and private instances."""
from p70_common import *
from concurrent.futures import ThreadPoolExecutor
import optimized_p70 as runtime
import optimized_p68
def candidate():
    return runtime.load(limits=runtime.CacheLimits(entries=128,candidate_bytes=262144,raw_bytes=65536),
                        feature_limits=runtime.FeatureCacheLimits(128,128,0))
before=memory();new=candidate();loaded=memory()
print("P70 LOADED RSS MiB",loaded["working_set_bytes"]/2**20,flush=True)
base=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0))
originals=[(m._engine.analyzer.candidates,m._engine.ranker.choose) for m in (base,new)]
traces=[Trace(m) for m in (base,new)]
calls=0
for text in CASES:
    outputs=[];trace_hashes=[]
    for m,t in zip((base,new),traces):
        t.reset();out=m.analyze_sentence(text)
        assert m.decode(out["input_ids"]).encode("utf8")==text.encode("utf8")
        outputs.append(object_digest(out));trace_hashes.append(object_digest(t.rows));calls+=len(t.rows)
    assert len(set(outputs))==len(set(trace_hashes))==1,text
for m,(candidates,choose) in zip((base,new),originals):
    m._engine.analyzer.candidates=candidates;m._engine.ranker.choose=choose
    assert m.verify_integrity()
# Check exact value/order access, missing keys and finite sequence operations.
lex=new._provider._provider.lexicon;original=base._provider._provider.lexicon
for i in [0,1,len(lex.entries)//2,-1]:
    assert lex.entries[i]==original.entries[i]
assert lex.entries[5:10]==original.entries[5:10]
assert len(lex.entries)==len(original.entries)==118647
for name in ("by_stem","seed_index"):
    left=getattr(original,name);right=getattr(lex,name)
    assert list(left)==list(right)
    for key in ("ev","git","__P70_missing_key__"):
        assert left.get(key,())==right.get(key,())
    try:right[[]]
    except TypeError:pass
    else:raise AssertionError("unhashable map key accepted")
# Concurrent reads use the existing per-instance lock; separate image handles.
other=candidate()
text=CASES[4];expected=object_digest(base.analyze_sentence(text))
with ThreadPoolExecutor(max_workers=3) as pool:
    outputs=list(pool.map(new.analyze_sentence,[text]*3))
assert all(object_digest(o)==expected for o in outputs)
outputs[0]["input_ids"].clear()
assert object_digest(new.analyze_sentence(text))==expected
snapshot=other.info();new.clear_caches();assert other.info()==snapshot
assert new.verify_integrity() and other.verify_integrity()
store=new._p70_store;image=new._engine.codec._p63_image.map;surface=new._surface_table.map
new.close();new.close()
assert store.closed and image.closed and surface.closed
try:new.encode(text)
except RuntimeError:pass
else:raise AssertionError("closed tokenizer reused")
assert object_digest(other.analyze_sentence(text))==expected
other.close();base.close()
write(BASE/"results"/"pilot.json",dict(status="PASS",cases=len(CASES),trace_calls_both_engines=calls,
    full_results_candidates_all_score_bits_equal=True,table_order_missing_keys_slices=True,
    threaded_calls=True,output_isolation=True,instance_isolation=True,repeated_close=True,
    sqlite_and_mmaps_closed=True,before=before,p70_loaded_before_reference=loaded))
print("P70 PILOT PASS",flush=True)

