from common import *
import collections
kinds=(BASE/"data/kinds.bin").read_bytes();docs=read(P82/"fixtures/corpus.json")
trainids={d["id"] for d in read(P80/"data/task-train.json")};evalids={d["id"] for d in read(P80/"data/task-eval.json")}
report={}
for name,select in [("panel",docs[:84]),("train",[d for d in docs if d["id"] in trainids]),("evaluation",[d for d in docs if d["id"] in evalids])]:
 counts=collections.Counter();hist=collections.Counter();rawbytes=0
 for d in select:
  rawbytes+=len(d["text"].encode())
  for i in d["expected"]:counts[["bpe_layout_or_fallback","root","affix"][kinds[i]]]+=1
  for b in blocks(d["expected"],kinds):
   if kinds[b[0]]==2:hist[len(b)]+=1
 report[name]=dict(raw_utf8_bytes=rawbytes,position_types=dict(counts),affix_chain_lengths=dict(sorted(hist.items())),
  optimistic_positions_if_all_affixes_folded_into_roots=counts["bpe_layout_or_fallback"]+counts["root"],
  bound_scope="Keeps the P82 root positions and every fallback/layout/punctuation position. Assigns ZERO additional positions to all affix information; optimistic bound, not implemented model.")
write(BASE/"results/position-diagnostics.json",report);print(json.dumps(report,indent=2))
