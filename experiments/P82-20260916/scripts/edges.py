import sys,time,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p82_common import *
from client import Client,first_difference
from benchmark import inventory
from p60_support import object_digest
label=sys.argv[1];fixture=read(BASE/"fixtures/edges.json");c=Client(label);counts={};start=time.perf_counter()
try:
 for group,operation in [("raws","raw_analysis"),("candidates","candidates"),("budgets","raw_analysis")]:
  for row in fixture[group]:
   args=dict(text=row["text"])
   if "limits" in row:args["limits"]=row["limits"]
   result=c.call(operation,**args);actual=object_digest(result)
   if actual!=row["sha256"]:
    write(BASE/"results"/f"edges-{label}-failure.json",dict(group=group,fixture=row,result=result,actual=actual));raise AssertionError((group,row["text"],row.get("limits")))
  counts[group]=len(fixture[group]);print("EDGE",group,counts[group],flush=True)
 for row in fixture["texts"]:
  result=c.call("analyze",text=row["text"]);assert first_difference(row["result"],result) is None,first_difference(row["result"],result)
  assert c.call("encode",text=row["text"])==result["input_ids"]
  assert c.call("decode",ids=result["input_ids"])==row["text"]
 counts["full_sentence_results"]=len(fixture["texts"])
 rng=random.Random(810916);byte_cases=[b"",bytes(range(256)),bytes(range(255,-1,-1))]
 byte_cases += [bytes(rng.randrange(256) for _ in range(n)) for n in [1,2,127,128,255,256,257,511,512,513,4096]]
 for raw in byte_cases:
  ids=c.call("encode_bytes",hex=raw.hex());assert bytes.fromhex(c.call("decode_bytes",ids=ids))==raw;assert all(8<=i<2312 for i in ids)
 counts["arbitrary_byte_roundtrip"]=len(byte_cases)
 invalid_ids=[[i] for i in range(8)]+[[-1],[345127],[2**40],[True],[8.5],"abc",None]
 for ids in invalid_ids:assert not c.request(dict(op="decode",ids=ids))["ok"],ids
 counts["invalid_id_rejections"]=len(invalid_ids)
 # Valid Unicode escapes, empty containers and JSON errors are checked through the public parser.
 good=['{"op":"info","unused":"\\uD83D\\uDE00\\u0130\\u0000"}','{"op":"info","unused":[{},[],true,false,null,-1,1.25,1e-9]}']
 bad=['','{','[]','{"op":null}','{"op":3}','{"op":"unknown"}','{"op":"info","x":"\\uD800"}','{"op":"info","x":"\\x"}','{"op":"info","op":"info"}','{"op":"info","x":01}','{"op":"info"} garbage','{"op":"info","x":1e400}']
 for text,ok in [(s,True) for s in good]+[(s,False) for s in bad]:
  c.p.stdin.write((text+"\n").encode());c.p.stdin.flush();response=json.loads(c.p.stdout.readline());assert response["ok"] is ok,(text,response)
 counts["json_boundary_controls"]=len(good)+len(bad)
 c.call("clear_cache");assert c.call("info")["cache"]["payload_bytes"]==0
 proof=inventory(c.p.pid);info=c.call("info")
finally:c.close()
exe=BASE/"bin"/f"turktokenizer-{label}.exe"
env=os.environ.copy();env["PATH"]=str(Path(os.environ["SystemRoot"])/"System32");env.pop("PYTHONPATH",None);env["PYTHONHOME"]=str(BASE/"tmp/no-python-here")
clean=subprocess.run([str(exe),"--data",str(DATA),"--cache-bytes","0","--info"],cwd=BASE/"tmp",env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
assert clean.returncode==0,clean.stderr;assert json.loads(clean.stdout)["python_required"] is False
first=next(iter(read(BASE/"results/data-manifest.json")["files_sha256"]));fault=BASE/"fixtures"/("tampered-data-"+label);(fault/first).parent.mkdir(parents=True,exist_ok=True);(fault/first).write_bytes(b"deliberately invalid fixture")
reject=subprocess.run([str(exe),"--data",str(DATA),"--data",str(fault),"--info"],cwd=BASE/"tmp",env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
assert reject.returncode==2 and b"frozen data changed" in reject.stderr,(reject.returncode,reject.stderr)
# Direct command line paths and non-BMP text use the same inference core.
text="İstanbul’un güzel sokakları. 😀"
cli=subprocess.run([str(exe),"--data",str(DATA),"--encode",text],cwd=BASE/"tmp",env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW);assert cli.returncode==0,cli.stderr
ids=json.loads(cli.stdout);back=subprocess.run([str(exe),"--data",str(DATA),"--decode",json.dumps(ids)],cwd=BASE/"tmp",env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW);assert back.returncode==0 and json.loads(back.stdout)==text
write(BASE/"results"/f"edges-{label}.json",dict(status="PASS",counts=counts,seconds=time.perf_counter()-start,final=info,inventory=proof,clean_path_without_python=True,tampered_data_rejected=True,cli_unicode_roundtrip=True,binary_sha256=sha(exe)))
print("ALL EDGE CONTROLS PASS",counts,flush=True)
