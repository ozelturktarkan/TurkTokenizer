"""Fixed physical geometry; no model dependency and no labels accepted."""
WIDTH=512;PAD=151643;ARMS=("SF","P0","G0","P0G0")
def make_batch(token_ids,device="cpu"):
 import torch
 assert isinstance(token_ids,list) and 0<len(token_ids)<=WIDTH,"No truncation or dynamic widening"
 assert all(type(x) is int and 0<=x<151936 for x in token_ids)
 ids=torch.full((1,WIDTH),PAD,dtype=torch.long)
 mask=torch.zeros((1,WIDTH),dtype=torch.bool)
 ids[0,:len(token_ids)]=torch.tensor(token_ids,dtype=torch.long);mask[0,:len(token_ids)]=True
 return dict(ids=ids.to(device),mask=mask.to(device))
def shape_identity(b):
 import hashlib
 position=(b["mask"].long().cumsum(-1)-1).clamp_min(0)
 return dict(shape=list(b["ids"].shape),active=int(b["mask"].sum()),pad=PAD,padding_side="right",
  mask_dtype=str(b["mask"].dtype),last_active=int(b["mask"].sum())-1,
  ids_sha256=hashlib.sha256(b["ids"].cpu().numpy().tobytes()).hexdigest(),
  mask_sha256=hashlib.sha256(b["mask"].cpu().numpy().tobytes()).hexdigest(),
  position_sha256=hashlib.sha256(position.cpu().numpy().tobytes()).hexdigest())
def check_shape():
 import torch
 b=make_batch([7,PAD,8]);assert b["mask"].sum()==3 and b["mask"][0,1]
 assert b["ids"].shape==b["mask"].shape==(1,512) and b["mask"].dtype==torch.bool
 assert b["ids"][0,3:].eq(PAD).all() and not b["mask"][0,3:].any()
 p=(b["mask"].long().cumsum(-1)-1).clamp_min(0)
 assert p[0,:4].tolist()==[0,1,2,2]
 saved=shape_identity(b);make_batch([1]*512);assert saved==shape_identity(make_batch([7,PAD,8]))
 for n in (1,511,512):assert make_batch([3]*n)["mask"].sum()==n
 for bad in ([],[1]*513,[-1],[True]):
  try:make_batch(bad)
  except AssertionError:pass
  else:raise AssertionError("Invalid length/token accepted")
 return dict(status="PASS",physical_shape=[1,512],active_pad_id_preserved=True,
  unrelated_row_independence=True,boundaries=[1,511,512],overflow_rejected=True,actual_model_forward=False)
