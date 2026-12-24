from common import *
from run import protect
import datetime,math,collections,shutil
def run():
 pre=read(BASE/"pre-training-freeze.json")
 for rel,wanted in pre["files_sha256"].items():assert sha(BASE/rel)==wanted,("pretraining changed",rel)
 for name,wanted in pre["external_files_sha256"].items():assert sha(Path(name))==wanted,("external changed",name)
 counts=protect()
 assert read(BASE/"results/native-validation.json")["status"]=="PASS"
 assert read(BASE/"results/integration.json")["status"]=="PASS"
 cs=read(BASE/"results/classification-summary.json");assert len(cs["reloaded_models"])==12
 # Independent confusion/F1 check from every stored matched prediction.
 probchecks=[]
 for seed in [8301,8302,8303]:
  r=read(BASE/"results"/f"neural-{seed}.json");y=r["labels"]
  for arm in ["bpe","p82","opaque","structured"]:
   path=BASE/"models"/f"{arm}-{seed}.npz";assert sha(path)==r["results"][arm]["model_sha256"]
   for mode in ["fixed","matched"]:
    p=r["probabilities"][arm+"_"+mode];cm=[[0,0],[0,0]]
    for gold,pr in zip(y,p):cm[int(gold)][int(pr>=.5)]+=1
    f1=sum(2*cm[k][k]/(sum(cm[k])+cm[0][k]+cm[1][k]) for k in [0,1])/2
    expected=r["results"][arm][mode]["metrics"]["macro_f1"];assert abs(f1-expected)<1e-12
    probchecks.append(dict(seed=seed,arm=arm,mode=mode,macro_f1=f1))
 # Complete embedding-key inventory, including atoms inside structured packets.
 from neural import bucket
 kinds=(BASE/"data/kinds.bin").read_bytes();docs={d["id"]:d for d in read(P82/"fixtures/corpus.json")}
 task=read(P80/"data/task-train.json")+read(P80/"data/task-eval.json");cache=read(P80/"data/verified-task-ids.json")["bpe32k"]
 collision={}
 for label,rows in [("train",task[:1600]),("all",task)]:
  keys={a:set() for a in ["bpe","p82","opaque","structured"]}
  for d in rows:
   ids=docs[d["id"]]["expected"]
   keys["bpe"].update(("bpe",i) for i in cache[d["id"]]["ids"])
   keys["p82"].update(("physical",i) for i in ids);keys["structured"].update(("physical",i) for i in ids)
   for b in blocks(ids,kinds):
    keys["opaque"].add(("template",packet(b).hex()) if kinds[b[0]]==2 else ("physical",b[0]))
  collision[label]={}
  for arm,ks in keys.items():
   occ=collections.Counter(bucket(ns,val) for ns,val in ks)
   collision[label][arm]=dict(distinct_keys=len(ks),occupied_buckets=len(occ),merged_keys=len(ks)-len(occ),max_keys_in_one_bucket=max(occ.values()))
 write(BASE/"results/embedding-collision-audit.json",dict(inventory=collision,note="Complete hashed E-table inventory including all recurrent atoms. Original neural-*.json collision_summary describes outer-position keys only; use this audit for total E-table collisions. Structured S-table is a separate exact 753-row lookup without hashing."))
 audit=dict(status="PASS",created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pretraining_files_verified=len(pre["files_sha256"]),external_inputs_verified=len(pre["external_files_sha256"]),protected=counts,independent_probability_checks=probchecks,temporary_files=[str(p.relative_to(BASE)) for p in (BASE/"tmp").rglob("*") if p.is_file()],free_v_mib=shutil.disk_usage(BASE).free/2**20)
 write(BASE/"results/final-audit.json",audit)
 note=ROOT/"DEVAM-NOKTASI-P83.md";assert note.exists()
 files={str(p.relative_to(BASE)).replace("\\","/"):sha(p) for p in sorted(BASE.rglob("*")) if p.is_file() and p.name!="release-receipt.json"}
 external=dict(pre["external_files_sha256"]);external[str(note)]=sha(note)
 # Explicit shared data hash manifest, without copying any model payload.
 for p in sorted(DATA.rglob("*")):
  if p.is_file():external[str(p)]=sha(p)
 write(BASE/"release-receipt.json",dict(stage="P83",status="COMPLETE",engineering="PASS",bpe_superiority_demonstrated=False,
  created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256=files,external_files_sha256=external,
  preserved_receipts=counts,public_default_changed=False,new_independent_accuracy_claim=False,closed_test_used=False))
 receipt=read(BASE/"release-receipt.json")
 for rel,wanted in receipt["files_sha256"].items():assert sha(BASE/rel)==wanted,rel
 for name,wanted in receipt["external_files_sha256"].items():assert sha(Path(name))==wanted,name
 print(json.dumps(dict(status="PASS",receipt_sha256=sha(BASE/"release-receipt.json"),files=len(files),external=len(external),total_bytes=sum(p.stat().st_size for p in BASE.rglob("*") if p.is_file()),free_v_mib=shutil.disk_usage(BASE).free/2**20,protected=counts),indent=2),flush=True)
if __name__=="__main__":run()
