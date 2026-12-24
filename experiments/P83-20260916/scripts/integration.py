from common import *
native=Native();rows=[]
try:
 for row in read(P82/"fixtures/smoke.json"):
  r=native.call("analyze",text=row["text"]);assert r["p82"]==row["result"]
  assert native.call("unpack",wire=r["wire"])==row["result"]["input_ids"]
  assert native.call("decode",wire=r["wire"])==row["text"]
  rows.append(dict(text=row["text"],full_result_equal=True,utf8_equal=True))
 for d in read(P80/"data/task-eval.json")[:14]:
  r=native.call("encode",text=d["text"])
  expected=read(P80/"data/verified-task-ids.json")["p78"][d["id"]]["ids"]
  assert native.call("unpack",wire=r["wire"])==expected
 write(BASE/"results/integration.json",dict(status="PASS",full_smoke=len(rows),fresh_evaluation_id_checks=14,rows=rows))
 print("INTEGRATION PASS",len(rows),14,flush=True)
finally:native.close()
