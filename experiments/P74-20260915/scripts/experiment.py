import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p74_support import *
from bridge import install,NativeCodec
import itertools,random,time,unicodedata
def compile_core():
 old=verify_old()
 args=[str(RUST),str(BASE/"src/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(BASE/"bin/a23_codec_v1.exe")]
 for name in ("wire.rs","math.rs","tables.rs","ranking.rs","gate.rs","gate_model.rs","unicode.rs","unicode14_data.rs","features.rs","numeric.rs"):
  assert (BASE/"src"/name).read_bytes()==(P73/"src"/name).read_bytes(),name
 paths=[*sorted((BASE/"src").glob("*.rs")),*sorted((BASE/"scripts").glob("*.py")),*sorted((BASE/"data").glob("*"))]
 m=read(P73/"summary.json")
 write(BASE/"protocol-v1.json",dict(stage="P74",files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in paths},
  prior_receipts={s:sha(b/"release-receipt.json") for s,b in [("P70",P70),("P71",P71),("P72",P72),("P73",P73)]},protected_files=old,
  a1_contract_id=m["a1_contract_id"],a2_model_sha256=m["a2_model_sha256"],a3_manifest_sha256=m["a3_manifest_sha256"],
  raw_weights_sha256=sha(P71/"data/weights-f32.bin"),frequency_files_sha256={n:sha(P73/"data"/n) for n in ("words.bin","paths.bin")},
  python=sys.version,rust=subprocess.check_output([str(RUST),"--version","--verbose"],text=True),compiler_arguments=args,
  ucrt_sha256=sha(Path("C:/Windows/System32/ucrtbase.dll")),python_math_sha256=sha(Path(sys.base_prefix)/"python311.dll"),
  criteria="All 345127 ID surfaces,342815 morph lookup IDs,all byte pairs and BPE pieces,chunk-edge/random BPE,Unicode14 properties/casefold,orthographic edge cases,path errors,full 2084 regression outputs/candidate scores/IDs; native codec and boundaries are used in inference.",
  scope="Combined native A3+A2+codec+P20 orthographic boundaries. Python still supplies frozen A1 candidates,P19 raw plan/protected spans,JSON preference serialization,and result assembly. This is not full tokenizer memory.",
  closed_test_used=False,new_accuracy_claim=False,model_changed=False,stable_selection_changed=False,no_working_set_trim=True))
 with (BASE/"logs/compile-v1.log").open("x",encoding="utf8") as f:
  result=subprocess.run(args,cwd=BASE,env=os.environ,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 assert result.returncode==0,"preserved logs/compile-v1.log"
 write(BASE/"binary-v1.json",dict(sha256=sha(BASE/"bin/a23_codec_v1.exe")))
 print("COMPILE PASS",flush=True)
def reference_codec():
 import compact_codec_p63,optimized_p63,codec_p21
 return compact_codec_p63.make_codec(codec_p21.Tokenizer,SOURCE,optimized_p63.DEFAULT_MANIFEST,optimized_p63.MANIFEST_SHA256)
def batches(it,n=128):
 it=iter(it)
 while b:=list(itertools.islice(it,n)):yield b
def raw_cases(reference):
 yield b""
 for b in range(256):yield bytes([b])
 for a in range(256):
  for b in range(256):yield bytes([a,b])
 yield from reference.bpe.pieces
 rng=random.Random(74)
 seeds=[b"a",b"evlerde","İstanbul'dan çocuklar".encode(),bytes(range(256)),b"\0\xff"]
 for n in [1,2,3,31,127,128,129,254,255,256,257,258,510,511,512,513,767,768,769,1024,4096,16384]:
  yield rng.randbytes(n)
  for pattern in seeds:yield (pattern*((n+len(pattern)-1)//len(pattern)))[:n]
 for _ in range(1500):yield rng.randbytes(rng.randrange(0,1025))
def outcome(fn):
 try:return ("OK",fn())
 except (TypeError,ValueError,KeyError,UnicodeDecodeError) as e:return (type(e).__name__,str(e))
def basics():
 from candidates_p21 import encodable,encode_path
 from context_p21 import prepare_text,Unit,Context
 from boundary_p21 import boundaries
 c=Client();ref=reference_codec();image=ref._p63_image;phases=[]
 surface_hash=hashlib.sha256()
 for ids in batches(range(image.count),256):
  actual=c.surfaces(ids)
  for i,b in zip(ids,actual):assert b==image.surface(i),i;surface_hash.update(uint(i)+raw_blob(b))
 print("SURFACE PASS",image.count,flush=True);phases.append(dict(phase="surfaces",memory=c.checkpoint()))
 count=0;lookup_hash=hashlib.sha256()
 def lookup_rows():
  for i in range(image.count):
   kind=image.schema(i)["kind"]
   if kind in ("ROOT","AFFIX"):yield (kind+"\0"+image.key(i),i)
 for rows in batches(lookup_rows()):
  actual=c.morph_lookup([k for k,_ in rows])
  for (k,i),v in zip(rows,actual):assert v==i,(k,i,v);lookup_hash.update(packed(k)+uint(v));count+=1
 assert count==342815
 assert c.morph_lookup(["","ROOT\0P74_NONEXISTENT_KEY","AFFIX\0","LAYOUT\0","ROOT\0İ\0"])==[None]*5
 assert c.surfaces([345127,0xffffffff])==[None,None]
 print("LOOKUP PASS",count,flush=True);phases.append(dict(phase="lookup",memory=c.checkpoint()))
 bpe_count=0;bpe_hash=hashlib.sha256()
 for rows in batches(raw_cases(ref),32):
  actual=c.bpe(rows)
  for raw,ids in zip(rows,actual):
   assert ids==ref.encode_bytes(raw),("BPE",raw.hex())
   assert c.decode_bytes(ids)==raw,("BPE roundtrip",raw.hex())
   bpe_hash.update(raw_blob(raw)+uint(len(ids))+b"".join(uint(i) for i in ids));bpe_count+=1
 print("BPE PASS",bpe_count,flush=True);phases.append(dict(phase="BPE",memory=c.checkpoint()))
 chars=0;props_hash=hashlib.sha256()
 for cps in batches((cp for cp in range(0x110000) if not 0xD800<=cp<=0xDFFF),512):
  c.send(uint(15)+uint(len(cps))+b"".join(uint(cp) for cp in cps))
  for cp in cps:
   ch=chr(cp);flags=c.u32();fold=c.text()
   assert flags==(int(ch.isalpha())|int(ch.isalnum())*2|int(ch.isspace())*4),cp
   assert fold==ch.casefold(),cp
   props_hash.update(uint(cp)+uint(flags)+packed(fold));chars+=1
 print("UNICODE PROPERTIES/CASEFOLD PASS",chars,flush=True);phases.append(dict(phase="Unicode",memory=c.checkpoint()))
 texts=[""," ","\r\n","ev","(ev)","ev,iş","ev1","ev_","Dr.","dr.","ſ.","Prof.","HZ.","A.","ǅ.","İ.","١ev","ev١","ev²","evⅧ","ev\u0307","ev\u200b","\u2028ev\u2029iş","https://ornek.com",chr(96)+"ev"+chr(96),"ev-iş","3. ev","İstanbul'un","İstanbul'un, evi","a\u001cb"]
 spaces=[chr(cp) for cp in range(0x110000) if chr(cp).isspace()]
 for sp in spaces:
  for raw in ["(ev)","Dr.","ev,iş","A.","ſ.","ev_","ev²","ev\u200b"]:texts.append("ev"+sp+raw+sp+"iş")
 for raw in ["Prof","PROF","proF","dr","DR","Hz","bkz","km","vb","vs","gr","yy","ſ","K","İ","ı","i","ǅ","e"]:
  for tail in [".",",","...",".ev","_","١"]:texts.append(raw+tail)
 boundary_count=0;boundary_units=0
 for text in texts:
  plan=prepare_text(text);actual=c.boundaries(plan);expected=boundaries(plan)
  identical(actual,expected,"boundary "+repr(text));boundary_count+=1;boundary_units+=len(actual)
 plan=Context("Dr.",(Unit(0,2,"ABBREVIATION",0,0),Unit(2,3,"PUNCTUATION",0,1)),(("Dr","."),))
 identical(c.boundaries(plan),boundaries(plan));boundary_count+=1;boundary_units+=1
 print("BOUNDARY PASS",boundary_count,boundary_units,flush=True)
 proxy=NativeCodec(c,ref);errors=[]
 for ids in [[],[8],[8,9],[7],[0],[345127],[0xffffffff],[True],[8.0],[-1],[8,7],[8,345127]]:
  actual=outcome(lambda:proxy.decode_bytes(ids));expected=outcome(lambda:ref.decode_bytes(ids))
  identical(actual,expected,"decode error");errors.append(dict(ids=repr(ids),outcome=actual[0]))
 for ids in ([0],[7],[345127],[0xffffffff],[8,7],[8,345127]):
  identical(outcome(lambda:c.decode_bytes(ids)),outcome(lambda:ref.decode_bytes(ids)),"native decode rejection")
 for ids in ([],[8],[8,9],[ord("e")+8,ord("v")+8]):
  identical(outcome(lambda:proxy.decode_bytes(iter(ids))),outcome(lambda:ref.decode_bytes(iter(ids))),"generator behavior")
 for ids in ([255+8],[195+8],[ord("e")+8,255+8]):
  identical(outcome(lambda:proxy.decode(ids)),outcome(lambda:ref.decode(ids)),"UTF8 decode error")
 for raw in ("ev",bytearray(b"ev"),memoryview(b"ev"),None):
  identical(outcome(lambda:proxy.encode_bytes(raw)),outcome(lambda:ref.encode_bytes(raw)),"BPE type error")
 root_id=next(i for i in range(image.count) if image.schema(i)["kind"]=="ROOT")
 root=dict(kind="ROOT",key=image.key(root_id),surface=image.surface(root_id).decode())
 paths=[
  (dict(parts=[]),""),
  (dict(parts=[]),"ev"),
  (dict(parts=[dict(kind="LAYOUT",surface="İ"+("a"*255)),dict(kind="LAYOUT",surface="a"*257)]),"İ"+("a"*512)),
  (dict(parts=[root]),root["surface"]),
  (dict(parts=[root]),root["surface"]+"x"),
  (dict(parts=[dict(kind="ROOT",key="P74_MISSING",surface="ev")]),"ev"),
  (dict(parts=[dict(kind="AFFIX",key="P74_MISSING",surface="x")]),"x"),
  (dict(parts=[dict(kind="UNKNOWN",key="x",surface="x")]),"x"),
 ]
 for path,raw in paths:
  assert c.encodable([path])[0]==encodable(path,ref)
  identical(outcome(lambda:c.encode_path(path,raw)),outcome(lambda:encode_path(path,ref,raw)),"path error")
 assert proxy.lookup[("ROOT",root["key"])]==root_id
 assert proxy.lookup.get(("ROOT","P74_MISSING")) is None
 image.close()
 write(BASE/"results/basics-v1.json",dict(status="PASS",surface_ids=345127,lookup_ids=count,bpe_cases=bpe_count,unicode_scalars=chars,
  boundary_cases=boundary_count,boundary_units=boundary_units,path_cases=len(paths),decode_cases=errors,
  hashes=dict(surfaces=surface_hash.hexdigest(),lookup=lookup_hash.hexdigest(),bpe=bpe_hash.hexdigest(),unicode=props_hash.hexdigest()),checkpoints=phases,memory=c.close()))
 print("BASICS PASS",flush=True)
def pilot():
 from p60_support import CASES,object_digest
 import optimized_p68
 m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));c=Client()
 restore,counter=install(m,c);rows=[]
 for text,e in zip(CASES,read(P71/"results/reference-cases.json")):
  r=m.analyze_sentence(text);assert object_digest(r)==e["result_sha256"] and m.decode(r["input_ids"])==text
  rows.append(dict(text=text,result_sha256=object_digest(r)))
 restore();assert m.verify_integrity();m.close()
 write(BASE/"results/pilot-v1.json",dict(status="PASS",cases=rows,counters=counter,memory=c.close()))
 print("PILOT PASS",counter,flush=True)
def regression():
 from p60_support import corpus,reference_rows,Trace,object_digest
 import optimized_p68
 docs=corpus();expected=reference_rows();m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));c=Client()
 restore,counter=install(m,c);analyzer=m._engine.analyzer;ranker=m._engine.ranker;old_candidates=analyzer.candidates;old_choose=ranker.choose;t=Trace(m)
 calls=0;start=time.perf_counter();checkpoints=[]
 with (BASE/"results/regression-v1.jsonl").open("x",encoding="utf8") as f:
  for i,d in enumerate(docs,1):
   t.reset();r=m.analyze_sentence(d["text"]);e=expected[d["id"]]
   assert r["input_ids"]==d["expected"] and m.decode(r["input_ids"]).encode("utf8")==d["text"].encode("utf8")
   result_sha=object_digest(r);trace_sha=object_digest(t.rows)
   assert result_sha==e["result_sha256"] and trace_sha==e["candidate_scores_sha256"],d["id"]
   assert len(t.rows)==e["occurrences"];calls+=len(t.rows)
   f.write(json.dumps(dict(id=d["id"],result_sha256=result_sha,candidate_scores_sha256=trace_sha,occurrences=len(t.rows),native_calls=dict(c.calls),ids_equal=True,utf8_equal=True))+"\n")
   if i%100==0 or i==len(docs):
    f.flush();mem=c.checkpoint();checkpoints.append(dict(documents=i,memory=mem))
    print("REGRESSION",i,"candidate calls",calls,"native vectors",c.calls["rank_vectors"],"RSS",round(mem["rss_bytes"]/2**20,3),flush=True)
 assert calls==67594 and c.calls["rank_vectors"]==193977
 analyzer.candidates=old_candidates;ranker.choose=old_choose;restore();assert m.verify_integrity();m.close()
 write(BASE/"results/regression-v1.json",dict(status="PASS",documents=len(docs),candidate_calls=calls,counters=counter,checkpoints=checkpoints,memory=c.close(),
  validation_seconds=time.perf_counter()-start,not_a_speed_benchmark=True,all_outputs_exact=True,closed_test_used=False))
 print("REGRESSION PASS",calls,flush=True)
if __name__=="__main__":
 mode=sys.argv[1]
 if mode=="compile":compile_core()
 else:
  verify_protocol();assert sha(BASE/"bin/a23_codec_v1.exe")==read(BASE/"binary-v1.json")["sha256"]
  try:globals()[mode]()
  except BaseException as e:
   target=BASE/"results"/(mode+"-failure-v1.json")
   if not target.exists():write(target,dict(status="FAIL",error=repr(e)))
   raise
