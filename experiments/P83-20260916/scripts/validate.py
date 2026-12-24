from common import *
import random,collections
def run():
 kinds=(BASE/"data/kinds.bin").read_bytes();docs=read(P82/"fixtures/corpus.json")
 native=Native();start=time.perf_counter();rows=[]
 try:
  for j,d in enumerate(docs):
   packed=native.call("pack",ids=d["expected"]);assert bytes.fromhex(packed["wire"])==wire(d["expected"],kinds)
   assert native.call("unpack",wire=packed["wire"])==d["expected"]
   assert native.call("decode",wire=packed["wire"])==d["text"]
   rows.append(dict(id=d["id"],ids=True,utf8=True,python_wire_equal=True))
   if (j+1)%500==0:print("NATIVE ROUNDTRIP",j+1,flush=True)
  examples=[]
  for text in ["evlerimizden","Evlerimizden geldik.","kitaplarımızdan","Kitaplarımızdan birini seçtim.","Ankara'dakilerden misiniz?","İIıi\t🙂\r\nhttps://örnek.com","gelmediklerimizdenmişsiniz",""]:
   r=native.call("analyze",text=text);original=r["p82"];assert native.call("decode",wire=r["wire"])==text
   spans=[]
   for sp in original["spans"]:
    keep={k:sp[k] for k in ["raw","route","input_ids"]}
    if sp["route"]=="MORPH":keep["parts"]=sp["accepted_path"]["parts"]
    spans.append(keep)
   examples.append(dict(text=text,positions=r["positions"],old_positions=len(original["input_ids"]),wire=r["wire"],spans=spans))
  # Random arbitrary valid streams, including long repeated affix chains.
  rng=random.Random(83);affix=[i for i,k in enumerate(kinds) if k==2];rejected=0
  for size in [0,1,2,3,4,6,7,16,64,129]:
   for _ in range(5):
    ids=[rng.choice(affix) for _ in range(size)]
    r=native.call("pack",ids=ids);assert native.call("unpack",wire=r["wire"])==ids
    for bad in [r["wire"]+"00",r["wire"][:-2],"00"+r["wire"][2:]]:
     try:native.call("unpack",wire=bad)
     except ValueError:rejected+=1
     else:raise AssertionError("malformed accepted")
  bench=native.call("bench",documents=[d["expected"] for d in docs[:84]],repeats=1000)
  write(BASE/"results/native-validation.json",dict(status="PASS",documents=len(rows),all_ids_utf8_python_wire_equal=True,random_streams=50,malformed_rejected=rejected,examples=examples,seconds=time.perf_counter()-start,packing_benchmark=bench,binary_sha256=sha(BASE/"bin/template.exe")))
  print("NATIVE PASS",len(rows),"pack benchmark",bench,flush=True)
 finally:native.close()
if __name__=="__main__":run()
