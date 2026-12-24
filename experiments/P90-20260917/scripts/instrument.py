from common import *
root=BASE/'src/profile'
profile=r"""use std::{cell::Cell,time::Instant};
use crate::{json::{V,n,f,s},obj};
const LABELS:[&str;19]=["candidate_cache_parse","candidate_provider","candidate_serialization","candidate_build","codec_encodable","ranking","context_prepare","canonical_path_parse","feature_extract","descriptor_build","local_crc","context_crc","feature_sort_unique","weight_lookup_sum","competition_evidence","gate","encode_path","decode","physical_bpe"];
thread_local!{static NS:Cell<[u128;19]>=const{Cell::new([0;19])};static CALLS:Cell<[u64;19]>=const{Cell::new([0;19])};}
pub struct Timer{index:usize,start:Instant}
impl Timer{pub fn start(index:usize)->Self{Self{index,start:Instant::now()}}}
impl Drop for Timer{fn drop(&mut self){let elapsed=self.start.elapsed().as_nanos();NS.with(|c|{let mut x=c.get();x[self.index]+=elapsed;c.set(x);});CALLS.with(|c|{let mut x=c.get();x[self.index]+=1;c.set(x);});}}
pub fn reset(){NS.with(|c|c.set([0;19]));CALLS.with(|c|c.set([0;19]));}
pub fn snapshot()->V{let ns=NS.with(Cell::get);let calls=CALLS.with(Cell::get);V::Array((0..19).map(|i|obj!("name":s(LABELS[i]),"calls":n(calls[i]as usize),"seconds":f(ns[i]as f64/1e9))).collect())}
"""
(root/'profile.rs').write_text(profile,encoding='utf8')
def edit(file,before,after):
 p=root/file;s=p.read_text(encoding='utf8');assert s.count(before)==1,(file,before,s.count(before));p.write_text(s.replace(before,after),encoding='utf8')
p=root/'lib.rs';p.write_text(p.read_text(encoding='utf8')+'\npub mod profile;\n',encoding='utf8')
edit('runtime.rs','let result=json::parse(&cached.serialized)?;','let result={let _t=crate::profile::Timer::start(0);json::parse(&cached.serialized)?};')
edit('runtime.rs','let result=self.provider.candidates(raw)?;','let result={let _t=crate::profile::Timer::start(1);self.provider.candidates(raw)?};')
edit('runtime.rs','let serialized=result.dump().into_boxed_str();','let serialized={let _t=crate::profile::Timer::start(2);result.dump().into_boxed_str()};')
edit('runtime.rs','let paths=native.get("paths").array();let mut candidates','let paths=native.get("paths").array();let candidate_timer=crate::profile::Timer::start(3);let mut candidates')
edit('runtime.rs','let ranked=ranking::rank(','drop(candidate_timer);let ranked=ranking::rank(')
edit('codec.rs','pub fn encodable(&mut self,parts:&[Part])->io::Result<bool>{','pub fn encodable(&mut self,parts:&[Part])->io::Result<bool>{let _t=crate::profile::Timer::start(4);')
edit('ranking.rs','pub fn rank(words:&[String],index:usize,candidates:&[Candidate],codec:bool,weights:&[f32])->io::Result<Ranked>{','pub fn rank(words:&[String],index:usize,candidates:&[Candidate],codec:bool,weights:&[f32])->io::Result<Ranked>{let _t=crate::profile::Timer::start(5);')
edit('features.rs','pub fn prepare(words:&[String],i:usize)->io::Result<Prepared>{','pub fn prepare(words:&[String],i:usize)->io::Result<Prepared>{let _t=crate::profile::Timer::start(6);')
edit('features.rs','pub fn path(key:&str)->io::Result<(String,String,Vec<(String,String)>,String)>{','pub fn path(key:&str)->io::Result<(String,String,Vec<(String,String)>,String)>{let _t=crate::profile::Timer::start(7);')
edit('features.rs','pub fn extract_prepared(prepared:&Prepared,parsed:&(String,String,Vec<(String,String)>,String))->io::Result<(Vec<u32>,Vec<u32>,Vec<u32>)>{','pub fn extract_prepared(prepared:&Prepared,parsed:&(String,String,Vec<(String,String)>,String))->io::Result<(Vec<u32>,Vec<u32>,Vec<u32>)>{let _t=crate::profile::Timer::start(8);let descriptor_timer=crate::profile::Timer::start(9);')
edit('features.rs',' let mut local:Vec<u32>=ds.iter()',' drop(descriptor_timer);let local_timer=crate::profile::Timer::start(10);\n let mut local:Vec<u32>=ds.iter()')
edit('features.rs',' let mut context=Vec::new();',' drop(local_timer);let context_timer=crate::profile::Timer::start(11);\n let mut context=Vec::new();')
edit('features.rs',' let local=unique(local);',' drop(context_timer);let _sort_timer=crate::profile::Timer::start(12);\n let local=unique(local);')
edit('ranking.rs','let values:Vec<f32>=ids.iter()','let _weight_timer=crate::profile::Timer::start(13);let values:Vec<f32>=ids.iter()')
edit('ranking.rs','fn evidence(paths:&[Parsed],scores:&[[f64;3]],selected:usize)->FeatureMap{','fn evidence(paths:&[Parsed],scores:&[[f64;3]],selected:usize)->FeatureMap{let _t=crate::profile::Timer::start(14);')
# Gate signature is deliberately matched from its own source, not guessed.
p=root/'gate.rs';s=p.read_text(encoding='utf8');at=s.index('pub fn decide(');body=s.index('{',at);s=s[:body+1]+'let _t=crate::profile::Timer::start(15);'+s[body+1:];p.write_text(s,encoding='utf8')
edit('codec.rs','pub fn encode_path(&mut self,parts:&[Part],raw:&[u8])->io::Result<Result<Vec<u32>,u32>>{','pub fn encode_path(&mut self,parts:&[Part],raw:&[u8])->io::Result<Result<Vec<u32>,u32>>{let _t=crate::profile::Timer::start(16);')
edit('codec.rs','pub fn decode(&mut self,ids:&[u32])->io::Result<Option<Vec<u8>>>{','pub fn decode(&mut self,ids:&[u32])->io::Result<Option<Vec<u8>>>{let _t=crate::profile::Timer::start(17);')
edit('codec.rs','pub fn encode(raw:&[u8])->Vec<u32>{','pub fn encode(raw:&[u8])->Vec<u32>{let _t=crate::profile::Timer::start(18);')
s=(BASE/'src/main.rs').read_text(encoding='utf8').replace('"candidate_cache":r.cache_info(),','"deep_profile":p82::profile::snapshot(),"candidate_cache":r.cache_info(),').replace('"reset_profile"=>{','"reset_profile"=>{p82::profile::reset();');(BASE/'src/profile_main.rs').write_text(s,encoding='utf8')
print('P90 warm-path diagnostic instrumentation prepared; not run during P89 timings')
