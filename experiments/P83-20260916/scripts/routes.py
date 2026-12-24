from common import *
import gzip,collections
expected={d["id"]:d for d in read(P82/"fixtures/corpus.json")[:84]};counts=collections.Counter();spancount=collections.Counter();seen=set()
for name in ["predictions.jsonl.gz","predictions-tail.jsonl.gz"]:
 with gzip.open(ROOT/"results_architecture_p55"/name,"rt",encoding="utf8") as f:
  for line in f:
   row=json.loads(line)
   if row["id"] not in expected:continue
   assert row["id"] not in seen;seen.add(row["id"]);r=row["result"];assert r["input_ids"]==expected[row["id"]]["expected"]
   for sp in r["spans"]:
    if sp["route"]=="MORPH":kind="accepted_morphology"
    elif sp["raw"].isspace():kind="whitespace"
    elif all(not c.isalnum() and not c.isspace() for c in sp["raw"]):kind="punctuation_or_symbols"
    else:kind="other_BPE_including_rejected_words_and_protected_spans"
    counts[kind]+=len(sp["input_ids"]);spancount[kind]+=1
assert len(seen)==84 and sum(counts.values())==33173
write(BASE/"results/panel-routes.json",dict(tokens=dict(counts),spans=dict(spancount),documents=len(seen),sources={name:sha(ROOT/"results_architecture_p55"/name) for name in ["predictions.jsonl.gz","predictions-tail.jsonl.gz"]},
 note="Read-only P55 full spans, exact IDs verified against sealed P82 fixture. Whitespace/symbol subdivision based on raw span characters, not new morphology labels."))
print(dict(counts),flush=True)
