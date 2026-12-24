import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p81_common import *
def table(path,mapping):
 rows=sorted(mapping.items());offset=16+len(rows)*8;records=[];offsets=[]
 for k,v in rows:
  kb=k.encode();vb=json.dumps(v,ensure_ascii=False,separators=(",",":"),sort_keys=True).encode();row=struct.pack("<I",len(kb))+kb+struct.pack("<I",len(vb))+vb
  offsets.append(offset);records.append(row);offset+=len(row)
 with path.open("xb") as f:
  f.write(b"P73TAB1\0"+struct.pack("<Q",len(rows)))
  for v in offsets:f.write(struct.pack("<Q",v))
  for v in records:f.write(v)
checks=protected();sources={}
for oldstage,newdir in [(73,"freq"),(74,"codec"),(76,"lex"),(77,"surface")]:
 for p in sorted((BASE.parent/f"P{oldstage}-20260915/data").glob("*.bin")):
  q=BASE/"data"/newdir/p.name;shutil.copyfile(p,q);assert sha(p)==sha(q);sources[str(q.relative_to(BASE))]=dict(source=str(p),sha256=sha(p))
p=BASE.parent/"P71-20260915/data/weights-f32.bin";q=BASE/"data/weights-f32.bin";shutil.copyfile(p,q);assert sha(p)==sha(q);sources[str(q.relative_to(BASE))]=dict(source=str(p),sha256=sha(p))
import optimized_p68
m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));provider=m._provider._provider
try:
 metadata={kind+"\0"+key:value for kind in ["compounds","compound_stems","spelling_aliases","name_readings"] for key,value in getattr(provider,kind).items()}
 table(BASE/"data/projection.bin",metadata)
 counts={kind:len(getattr(provider,kind)) for kind in ["compounds","compound_stems","spelling_aliases","name_readings"]}
 sys.path.insert(0,str(SOURCE/"training_controls/architecture_p59"))
 import p59_support
 docs=p59_support.corpus();write(BASE/"fixtures/corpus.json",docs)
 texts=["","Merhaba dünya.","Çocuklar sessizce geldiler.","Ankara'ya geldim.","İstanbul’un güzel sokakları.","Zeytinyağlı yemeklerimizi seviyorum.","Ankara'daki çocuklar kitaplarını okuyor.","DR. ALİ 12.30'da geldi; https://example.com/x?q=1", "Film çok güzeldi ama sonu kötüydü.", "I İ ı i â î û 😀\r\n\t", "evlerimizden", "yapamayacakmışsınız"]
 fixtures=[]
 for text in texts:
  result=m.analyze_sentence(text);fixtures.append(dict(text=text,result=result))
 write(BASE/"fixtures/smoke.json",fixtures)
 assert m.verify_integrity()
finally:m.close()
shutil.copyfile(P80/"data/reference-results.json",BASE/"fixtures/reference-results.json")
write(BASE/"data/setup.json",dict(stage="P81 standalone Rust runtime",created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),protected=checks,copied_tables=sources,metadata_counts=counts,projection_sha256=sha(BASE/"data/projection.bin"),
 user_direction="All inference/runtime Python functionality to Rust; no Python runtime in deliverable; preserve P78/P21 exact behavior; unchanged f32 weights",previous_p79_use="Reuse correctness-verified native search/replay as implementation material, not a performance claim or selection of its old binary",build_and_test_python_only=True,
 acceptance="Fresh full 2084-document result/candidate-score/ID/UTF8 equality plus edge controls; native-only process/module check; standalone cold/warm RSS and time measurements; preserve prior receipts and frozen P21 models",closed_test_used=False))
print("SETUP PASS",counts,"documents",len(docs),flush=True)
