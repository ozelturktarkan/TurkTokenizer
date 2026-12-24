"""Build and exhaustively verify a derived, read-only P21 data image on V:."""
from p70_common import *
import pickle,sqlite3,time
import optimized_p68
started=time.perf_counter()
prior=read(PRIOR/"source-protection.json")
for name,sha in prior.items():assert digest(SOURCE/name)==sha,name
previous=read(PRIOR/"release-receipt.json")["experiment_files_sha256"]
previous["release-receipt.json"]=digest(PRIOR/"release-receipt.json")
for name,sha in previous.items():assert digest(PRIOR/name)==sha,name
write(BASE/"source-protection.json",dict(c_source=prior,p69=previous))
model=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0))
p=model._provider._provider;lex=p.lexicon;gate=model._engine.gate
metadata={
    "provider_small":{k:v for k,v in vars(p).items() if k not in ("lexicon","name_readings","replay_lexemes","_cache") and not callable(v)},
    "lexicon_small":{k:v for k,v in vars(lex).items() if k not in ("entries","by_stem","seed_index")},
    "frequencies_small":{k:v for k,v in gate.frequencies.items() if not isinstance(v,dict)},
}
tables={"metadata":metadata,"lex_entries":{str(i):v for i,v in enumerate(lex.entries)},
    "lex_by_stem":lex.by_stem,"lex_seed_index":lex.seed_index,
    "replay_lexemes":p.replay_lexemes,"name_readings":p.name_readings}
frequency_maps=[k for k,v in gate.frequencies.items() if isinstance(v,dict)]
for k in frequency_maps:tables["freq_"+k]=gate.frequencies[k]
path=BASE/"data"/"tables.sqlite3"
assert not path.exists()
db=sqlite3.connect(path)
db.execute("PRAGMA page_size=4096")
db.execute("PRAGMA cache_size=-2048")
db.execute("CREATE TABLE records(table_name TEXT NOT NULL,key TEXT NOT NULL,position INTEGER NOT NULL,payload BLOB NOT NULL,PRIMARY KEY(table_name,key)) WITHOUT ROWID")
counts={}
for table,values in tables.items():
    rows=((table,k,i,pickle.dumps(v,protocol=5)) for i,(k,v) in enumerate(values.items()))
    assert all(type(k) is str for k in values)
    db.executemany("INSERT INTO records VALUES(?,?,?,?)",rows)
    counts[table]=len(values)
    print("BUILT",table,len(values),flush=True)
db.execute("CREATE UNIQUE INDEX record_order ON records(table_name,position)")
db.commit()
assert db.execute("PRAGMA integrity_check").fetchone()==("ok",)
# Compare each rebuilt value, nested type and insertion order; no table omission.
def exact(a,b):
    if type(a) is not type(b):return False
    if isinstance(a,dict):return list(a)==list(b) and all(exact(a[k],b[k]) for k in a)
    if isinstance(a,(list,tuple)):return len(a)==len(b) and all(exact(x,y) for x,y in zip(a,b))
    if isinstance(a,float):return a.hex()==b.hex()
    return a==b
checked=0
for table,values in tables.items():
    cursor=db.execute("SELECT key,payload FROM records WHERE table_name=? ORDER BY position",(table,))
    for (key,blob),(expected_key,expected_value) in zip(cursor,values.items(),strict=True):
        assert key==expected_key and exact(expected_value,pickle.loads(blob)),(table,key)
        checked+=1
    print("EXACT",table,len(values),flush=True)
db.close()
class_record=lambda x:dict(module=type(x).__module__,qualname=type(x).__qualname__)
manifest=dict(format="P70-EXACT-PAGED-TABLES-1",binary="tables.sqlite3",binary_sha256=digest(path),
    tables=counts,provider_class=class_record(p),lexicon_class=class_record(lex),
    frequency_maps=frequency_maps,frequency_fields=list(gate.frequencies),
    constructor_sources=model._p63_constructor_sources,sources_sha256=prior,
    original_provider_manifest=p.manifest(),source_runtime_contract_id=model.info()["runtime_contract_id"],
    pickle_scope="Trusted local data image verified against pinned SHA-256 before deserialization.",
    all_records_checked=checked,values_types_orders_unchanged=True)
write(BASE/"data"/"manifest.json",manifest)
source_path=BASE/"scripts"/"optimized_p70.py"
source=source_path.read_text(encoding="utf-8-sig")
assert source.count("P70_IMAGE_NOT_BUILT")==1
source_path.write_text(source.replace("P70_IMAGE_NOT_BUILT",digest(BASE/"data"/"manifest.json")),encoding="utf8")
write(BASE/"results"/"image-build.json",dict(status="PASS",tables=counts,checked_records=checked,binary_bytes=path.stat().st_size,
    manifest_sha256=digest(BASE/"data"/"manifest.json"),elapsed_seconds=time.perf_counter()-started,
    all_values_types_orders_exact=True,source_runtime_contract_id=model.info()["runtime_contract_id"]))
assert model.verify_integrity();model.close();verify_sources()
print("IMAGE PASS",checked,path.stat().st_size,flush=True)

