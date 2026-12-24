import sys
from pathlib import Path
BASE=Path("V:/TurkTokenizer/Deneyler/P74-20260915");P73=BASE.parent/"P73-20260915"
def change(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b)
s=(P73/"scripts/p73_support.py").read_text(encoding="utf8")
s=change(s,'P72=BASE.parent/"P72-20260915"','P72=BASE.parent/"P72-20260915";P73=BASE.parent/"P73-20260915"')
s=change(s,'("P72",P72,"files_sha256")]:','("P72",P72,"files_sha256"),("P73",P73,"files_sha256")]:')
s=change(s,'str(BASE/"bin/a23_v1.exe"),str(P71/"data/weights-f32.bin"),str(BASE/"data")','str(BASE/"bin/a23_codec_v1.exe"),str(P71/"data/weights-f32.bin"),str(P73/"data"),str(BASE/"data")')
s=change(s,'b"P73A23v1"','b"P74A23v1"')
s=change(s,'self.calls=dict(rank=0,rank_vectors=0,gate=0,scored_gate=0)','self.calls=dict(rank=0,rank_vectors=0,rank_encodable=0,gate=0,scored_gate=0,bpe=0,surface_ids=0,lookup=0,decode=0,encodable=0,encode_path=0,boundary=0)')
s=change(s,'+uint(bool(codec and encodable(p,codec)))+uint(flags(p))','+parts_blob(parts)+uint(flags(p))')
s=change(s,'self.send(buf);scores={}','''self.send(buf);scores={}
  for p in paths:
   assert bool(self.u32())==bool(codec and encodable(p,codec)),("rank encodable",p["key"])
   self.calls["rank_encodable"]+=1''')
s=change(s,'def uint(n):return struct.pack("<I",n)','''def uint(n):return struct.pack("<I",n)
def raw_blob(b):return uint(len(b))+b
def parts_blob(parts):
 return uint(len(parts))+b"".join(packed(p["kind"])+packed(p.get("key",""))+packed(p.get("surface","")) for p in parts)''')
start=s.index('   scope="Native A3 feature extraction,')
s=s[:start]+s[start:].replace(s[start:s.index('\n',start)],'   scope="Native A3+A2+encodability+BPE+morph ID lookup/surfaces+encode/decode+P20 orthographic boundaries. All 4 MiB A3 weights and disk tables included. Python A1, P19 raw planning/protected spans, JSON preference serialization, result assembly and verifier remain outside; not full tokenizer memory.")',1)
methods=''' def ids(self):return list(struct.unpack("<"+"I"*self.u32(),self.take_ids_body())) 
'''
# Fixed-size response reader avoids evaluation-order ambiguity.
methods=''' def ids(self):
  n=self.u32();return list(struct.unpack("<"+"I"*n,self.take(n*4)))
 def bpe(self,rows):
  self.send(uint(8)+uint(len(rows))+b"".join(raw_blob(b) for b in rows))
  out=[self.ids() for _ in rows];self.calls["bpe"]+=len(rows);return out
 def morph_lookup(self,keys):
  self.send(uint(9)+uint(len(keys))+b"".join(packed(k) for k in keys))
  out=[self.u32() for _ in keys];self.calls["lookup"]+=len(keys);return [None if x==0xffffffff else x for x in out]
 def surfaces(self,ids):
  self.send(uint(10)+uint(len(ids))+b"".join(uint(i) for i in ids))
  out=[self.take(self.u32()) if self.u32() else None for _ in ids];self.calls["surface_ids"]+=len(ids);return out
 def decode_bytes(self,ids):
  self.send(uint(11)+uint(len(ids))+b"".join(uint(i) for i in ids));self.calls["decode"]+=1
  if not self.u32():raise ValueError("UNKNOWN_OR_RESERVED_TOKEN_ID")
  return self.take(self.u32())
 def encodable(self,paths):
  self.send(uint(12)+uint(len(paths))+b"".join(parts_blob(p["parts"]) for p in paths))
  out=[bool(self.u32()) for _ in paths];self.calls["encodable"]+=len(paths);return out
 def encode_path(self,path,raw):
  self.send(uint(13)+parts_blob(path["parts"])+raw_blob(raw.encode("utf8")));self.calls["encode_path"]+=1
  status=self.u32()
  if status:raise ValueError({1:"P11_MORPH_VOCAB_MISS",2:"P11_MORPH_ROUNDTRIP"}[status])
  return self.ids()
 def boundaries(self,plan):
  self.send(uint(14)+packed(plan.text)+uint(len(plan.units))+b"".join(uint(u.start)+uint(u.end)+uint({"WORD":1,"ABBREVIATION":2}.get(u.kind,0)) for u in plan.units))
  out={}
  for _ in range(self.u32()):
   j,reason,lo,hi,n=struct.unpack("<IIIII",self.take(20))
   out[j]=dict(allowed=reason==0,reason=["P20_SINGLE_WORD_BOUNDARY","P20_UNRESOLVED_ORTHOGRAPHIC_GROUP","P20_UNRESOLVED_ABBREVIATION"][reason],group_start=lo,group_end=hi,morph_members=n)
  self.calls["boundary"]+=1;return out
'''
s=change(s,' def close(self):',methods+' def close(self):')
(BASE/"scripts/p74_support.py").write_text(s,encoding="utf8")
s=(BASE/"src/main.rs").read_text(encoding="utf8")
s=change(s,'let r=ranking::rank(&words,index,&candidates,codec,&weights)?;','for p in &candidates{u32_out(&mut out,p.encodable as u32)?;}let r=ranking::rank(&words,index,&candidates,codec,&weights)?;')
(BASE/"src/main.rs").write_text(s,encoding="utf8")
