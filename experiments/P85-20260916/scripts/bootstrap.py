from pathlib import Path
BASE=Path(__file__).resolve().parents[1];P84=BASE.parent/'P84-20260916'
s=(P84/'scripts/common.py').read_text(encoding='utf8').replace('DATA=P81/"data"','P84=BASE.parent/"P84-20260916"\nDATA=P81/"data"').replace('gzip.open(BASE/"data/prepared.json.gz"','gzip.open(P84/"data/prepared.json.gz"').replace('str(BASE/"bin/hybrid.exe")','str(BASE/"bin/word.exe")').replace('str(BASE/"data/bpe.bin")','str(P84/"data/bpe.bin")')
s=s.replace('def wire(bb):','def base_wire(bb):').replace('def unwire(data):','def base_unwire(data):').replace('wire(out)==data','base_wire(out)==data')
s+='''

def fuse(bb):
 out=[];i=0
 while i<len(bb):
  b=bb[i]
  if b[0]==1 and i+1<len(bb) and bb[i+1][0]==2:
   out.append([3,b[1],b[2],bb[i+1][1]]);i+=2
  else:out.append(b);i+=1
 return out

def unfuse(bb):
 out=[]
 for b in bb:
  if b[0]==3:out.extend([[1,b[1],b[2]],[2,b[3]]])
  else:out.append(b)
 return out

def wire(bb):
 out=bytearray(b"P85WRD1\\0")+varint(len(bb))
 for b in bb:
  out.append(b[0])
  if b[0]==0:out+=varint(b[1])
  elif b[0] in [1,3]:
   out+=varint(b[1]);out.append(b[2])
   if b[0]==3:p=template(b[3]);out+=varint(len(p))+p
  else:
   assert b[0]==2;p=template(b[1]);out+=varint(len(p))+p
 return bytes(out)

def unwire(data):
 assert data[:8]==b"P85WRD1\\0";at=8
 def number():
  nonlocal at
  n=s=0
  while True:
   x=data[at];at+=1;n|=(x&127)<<s
   if x<128:return n
   s+=7
 out=[]
 for _ in range(number()):
  tag=data[at];at+=1
  if tag==0:out.append([0,number()])
  elif tag in [1,3]:
   root=number();prefix=data[at];at+=1;b=[tag,root,prefix]
   if tag==3:n=number();b.append(expand(data[at:at+n]));at+=n
   out.append(b)
  else:
   assert tag==2;n=number();out.append([2,expand(data[at:at+n])]);at+=n
 assert at==len(data) and wire(out)==data
 return out
'''
(BASE/'scripts/common.py').write_text(s,encoding='utf8')
# Existing codec implementations are referenced in place; no data/model copy.
s=(P84/'src/main.rs').read_text(encoding='utf8')
s=s.replace('mod bpe;mod hybrid;#[allow(dead_code)]mod packet;', '#[path="../../P84-20260916/src/bpe.rs"]mod bpe;\n#[path="../../P84-20260916/src/hybrid.rs"]mod hybrid;\n#[path="../../P84-20260916/src/packet.rs"]#[allow(dead_code)]mod packet;\nmod word;')
s=s.replace('use hybrid::Block;','use word::Block;')
s=s.replace('Block::Affix(xs)=>V::Array(vec![n(2),iv(xs)])','Block::Affix(xs)=>V::Array(vec![n(2),iv(xs)]),Block::Word(i,p,xs)=>V::Array(vec![n(3),n(*i as usize),n(*p as usize),iv(xs)])')
s=s.replace('let bb=hybrid::transform(&original,v.get("fold").boolean(),kinds,surface,bpe)?;let w=hybrid::pack(&bb)?;', 'let old=hybrid::transform(&original,true,kinds,surface,bpe)?;let bb=word::fuse(&old);let w=word::pack(&bb)?;')
s=s.replace('"p82_positions":n(original.len()),','"p82_positions":n(original.len()),"p84_positions":n(old.len()),')
s=s.replace('"decode"|"unpack"=>','"decode"|"unpack"|"unfuse"=>').replace('hybrid::unpack(&w,kinds,bpe)?','word::unpack(&w,kinds,bpe)?')
s=s.replace('else{Ok(s(String::from_utf8(hybrid::decode(&bb,surface,bpe)?)','else if op=="unfuse"{Ok(s(hex(&hybrid::pack(&word::unfuse(&bb))?)))}else{Ok(s(String::from_utf8(hybrid::decode(&word::unfuse(&bb),surface,bpe)?)')
s=s.replace('usage: hybrid.exe','usage: word.exe')
(BASE/'src/main.rs').write_text(s,encoding='utf8')
print('P85 initial files ready')