import sys,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p81_common import *
k=re.search(r"const K:\[u32;64\]=\[(.*?)\];",(BASE/"src/search_json.rs").read_text(encoding="utf-8-sig"),re.S).group(1)
source=r'''//! Streaming verification of the frozen inference files; bounded 64 KiB input buffer.
use std::{fs::File,io::{self,Read},path::Path};
const K:[u32;64]=[__K__];
struct Sha256 {state:[u32;8],buffer:[u8;64],used:usize,bytes:u64}
impl Sha256 {
 fn new()->Self{Self{state:[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],buffer:[0;64],used:0,bytes:0}}
 fn block(&mut self,data:&[u8]){
  let mut w=[0u32;64];for (i,c) in data.chunks_exact(4).enumerate(){w[i]=u32::from_be_bytes(c.try_into().unwrap());}
  for i in 16..64{let x=w[i-15];let y=w[i-2];w[i]=w[i-16].wrapping_add(x.rotate_right(7)^x.rotate_right(18)^(x>>3)).wrapping_add(w[i-7]).wrapping_add(y.rotate_right(17)^y.rotate_right(19)^(y>>10));}
  let [mut a,mut b,mut c,mut d,mut e,mut f,mut g,mut h]=self.state;
  for i in 0..64{
   let t1=h.wrapping_add(e.rotate_right(6)^e.rotate_right(11)^e.rotate_right(25)).wrapping_add((e&f)^(!e&g)).wrapping_add(K[i]).wrapping_add(w[i]);
   let t2=(a.rotate_right(2)^a.rotate_right(13)^a.rotate_right(22)).wrapping_add((a&b)^(a&c)^(b&c));
   h=g;g=f;f=e;e=d.wrapping_add(t1);d=c;c=b;b=a;a=t1.wrapping_add(t2);
  }
  for (v,x) in self.state.iter_mut().zip([a,b,c,d,e,f,g,h]){*v=v.wrapping_add(x);}
 }
 fn update(&mut self,mut data:&[u8]){
  self.bytes+=data.len() as u64;
  if self.used>0{let take=(64-self.used).min(data.len());self.buffer[self.used..self.used+take].copy_from_slice(&data[..take]);self.used+=take;data=&data[take..];if self.used==64{let block=self.buffer;self.block(&block);self.used=0;}}
  while data.len()>=64{self.block(&data[..64]);data=&data[64..];}
  if !data.is_empty(){self.buffer[..data.len()].copy_from_slice(data);self.used=data.len();}
 }
 fn finish(mut self)->String{
  let bits=self.bytes*8;let mut pad=[0u8;128];pad[0]=0x80;let padding=if self.used<56{56-self.used}else{120-self.used};self.update(&pad[..padding]);self.update(&bits.to_be_bytes());
  assert_eq!(self.used,0);self.state.iter().map(|v|format!("{v:08x}")).collect()
 }
}
pub fn file_sha256(path:&Path)->io::Result<String>{
 let mut file=File::open(path)?;let mut hash=Sha256::new();let mut buffer=[0u8;65536];
 loop{let count=file.read(&mut buffer)?;if count==0{break;}hash.update(&buffer[..count]);}Ok(hash.finish())
}
mod expected {include!("data_manifest.rs");}
pub fn verify(data:&Path)->io::Result<usize>{
 for (name,expected) in expected::FILES{if file_sha256(&data.join(name))?!=*expected{return Err(io::Error::new(io::ErrorKind::InvalidData,format!("frozen data changed: {name}")));}}
 Ok(expected::FILES.len())
}
'''.replace("__K__",k)
(BASE/"src/integrity.rs").write_text(source,encoding="utf8")
files={p.relative_to(BASE/"data").as_posix():sha(p) for p in sorted((BASE/"data").rglob("*.bin"))}
lines=["pub const FILES:&[(&str,&str)]=&["]+[f"({json.dumps(n)},{json.dumps(h)})," for n,h in files.items()]+["];\n"]
(BASE/"src/data_manifest.rs").write_text("\n".join(lines),encoding="utf8")
write(BASE/"results/data-manifest.json",dict(files_sha256=files,count=len(files),bytes=sum((BASE/"data"/p).stat().st_size for p in files)))
p=BASE/"src/runtime.rs";text=p.read_text(encoding="utf-8-sig").replace('let started=Instant::now();let mut file=', 'let started=Instant::now();crate::integrity::verify(data)?;let mut file=');p.write_text(text,encoding="utf8")
p=BASE/"src/main.rs";text=p.read_text(encoding="utf-8-sig").replace('mod json;mod projection;mod runtime;','mod json;mod projection;mod runtime;mod integrity;');p.write_text(text,encoding="utf8")
print("STREAMING INTEGRITY ADDED",len(files),"files",flush=True)
