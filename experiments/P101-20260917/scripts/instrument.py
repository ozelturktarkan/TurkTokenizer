from common import *
root=BASE/'src/profile'
profile=r"""use std::{cell::Cell,time::Instant};
use crate::{json::{V,n,f,s},obj};
const LABELS:[&str;31]=["candidate_cache_parse","candidate_provider","candidate_serialization","candidate_build","codec_encodable","ranking","context_prepare","canonical_path_parse","feature_extract","signature_build","local_crc","context_crc","feature_sort_unique","weight_lookup_sum","competition_evidence","gate","encode_path","decode","physical_bpe","group_prepare","search","replay","native_paths","annotation","provider_json_parse","replay_json_parse","candidate_preference_dump","gate_frequency","search_expansion","search_analysis","lexicon_seeds"];
thread_local!{static NS:Cell<[u128;31]>=const{Cell::new([0;31])};static CALLS:Cell<[u64;31]>=const{Cell::new([0;31])};}
pub struct Timer{index:usize,start:Instant}
impl Timer{pub fn start(index:usize)->Self{Self{index,start:Instant::now()}}}
impl Drop for Timer{fn drop(&mut self){let elapsed=self.start.elapsed().as_nanos();NS.with(|c|{let mut x=c.get();x[self.index]+=elapsed;c.set(x);});CALLS.with(|c|{let mut x=c.get();x[self.index]+=1;c.set(x);});}}
pub fn reset(){NS.with(|c|c.set([0;31]));CALLS.with(|c|c.set([0;31]));}
pub fn snapshot()->V{let ns=NS.with(Cell::get);let calls=CALLS.with(Cell::get);V::Array((0..31).map(|i|obj!("name":s(LABELS[i]),"calls":n(calls[i]as usize),"seconds":f(ns[i]as f64/1e9))).collect())}
"""
(root/'profile.rs').write_text(profile,encoding='utf8')
def edit(file,before,after):
 p=root/file;s=p.read_text(encoding='utf8');assert s.count(before)==1,(file,before,s.count(before));p.write_text(s.replace(before,after),encoding='utf8')
p=root/'lib.rs';p.write_text(p.read_text(encoding='utf8')+'\npub mod profile;\n',encoding='utf8')
edit('runtime.rs','let result=json::parse(&cached.serialized)?;','let result={let _t=crate::profile::Timer::start(0);json::parse(&cached.serialized)?};')
edit('runtime.rs','let result=self.provider.candidates(raw)?;','let result={let _t=crate::profile::Timer::start(1);self.provider.candidates(raw)?};')
edit('runtime.rs','let serialized=result.dump().into_boxed_str();','let serialized={let _t=crate::profile::Timer::start(2);result.dump().into_boxed_str()};')
edit('runtime.rs','fn prepared_candidates(&mut self,raw:&str,paths:&[V],search_complete:bool)->io::Result<Arc<Prepared>>{','fn prepared_candidates(&mut self,raw:&str,paths:&[V],search_complete:bool)->io::Result<Arc<Prepared>>{let _t=crate::profile::Timer::start(3);')
edit('codec.rs','pub fn encodable(&mut self,parts:&[Part])->io::Result<bool>{','pub fn encodable(&mut self,parts:&[Part])->io::Result<bool>{let _t=crate::profile::Timer::start(4);')
edit('ranking.rs','fn rank_impl(words:&[String],index:usize,candidates:&[Candidate],codec:bool,weights:&[f32],group:Option<&features::Group>)->io::Result<Ranked>{','fn rank_impl(words:&[String],index:usize,candidates:&[Candidate],codec:bool,weights:&[f32],group:Option<&features::Group>)->io::Result<Ranked>{let _t=crate::profile::Timer::start(5);')
edit('features.rs','pub fn prepare_group_at(group:&Group,i:usize)->io::Result<Prepared>{','pub fn prepare_group_at(group:&Group,i:usize)->io::Result<Prepared>{let _t=crate::profile::Timer::start(6);')
edit('features.rs','pub fn path(key:&str)->io::Result<(String,String,Vec<(String,String)>,String)>{','pub fn path(key:&str)->io::Result<(String,String,Vec<(String,String)>,String)>{let _t=crate::profile::Timer::start(7);')
edit('ranking.rs','let values:Vec<f32>=ids.iter()','let _weight_timer=crate::profile::Timer::start(13);let values:Vec<f32>=ids.iter()')
edit('ranking.rs','fn evidence(paths:&[Parsed],scores:&[[f64;3]],selected:usize)->FeatureMap{','fn evidence(paths:&[Parsed],scores:&[[f64;3]],selected:usize)->FeatureMap{let _t=crate::profile::Timer::start(14);')
# Gate signature is deliberately matched from its own source, not guessed.
p=root/'gate.rs';s=p.read_text(encoding='utf8');at=s.index('pub fn decide(');body=s.index('{',at);s=s[:body+1]+'let _t=crate::profile::Timer::start(15);'+s[body+1:];p.write_text(s,encoding='utf8')
edit('codec.rs','pub fn encode_path(&mut self,parts:&[Part],raw:&[u8])->io::Result<Result<Vec<u32>,u32>>{','pub fn encode_path(&mut self,parts:&[Part],raw:&[u8])->io::Result<Result<Vec<u32>,u32>>{let _t=crate::profile::Timer::start(16);')
edit('codec.rs','pub fn decode(&mut self,ids:&[u32])->io::Result<Option<Vec<u8>>>{','pub fn decode(&mut self,ids:&[u32])->io::Result<Option<Vec<u8>>>{let _t=crate::profile::Timer::start(17);')
edit('codec.rs','pub fn encode(raw:&[u8])->Vec<u32>{','pub fn encode(raw:&[u8])->Vec<u32>{let _t=crate::profile::Timer::start(18);')
s=(BASE/'src/main.rs').read_text(encoding='utf8').replace('"candidate_cache":r.cache_info(),','"deep_profile":p82::profile::snapshot(),"candidate_cache":r.cache_info(),').replace('"reset_profile"=>{','"reset_profile"=>{p82::profile::reset();');(BASE/'src/profile_main.rs').write_text(s,encoding='utf8')

edit('features.rs','pub fn group(words:&[String])->Group {','pub fn group(words:&[String])->Group {let _t=crate::profile::Timer::start(19);')
edit('search.rs','pub fn search(raw:&str,limits:[u32;3],lex:&mut Store,cfg:&mut surface::Config)->io::Result<(String,String)>{','pub fn search(raw:&str,limits:[u32;3],lex:&mut Store,cfg:&mut surface::Config)->io::Result<(String,String)>{let _t=crate::profile::Timer::start(20);')
edit('search.rs','pub fn replay(raw:&str,id:&str,final_pos:&str,inherited:bool,ids:&[usize],mids:&[String],features:&Ctx,lex:&mut Store,cfg:&mut surface::Config)->io::Result<(String,String)>{','pub fn replay(raw:&str,id:&str,final_pos:&str,inherited:bool,ids:&[usize],mids:&[String],features:&Ctx,lex:&mut Store,cfg:&mut surface::Config)->io::Result<(String,String)>{let _t=crate::profile::Timer::start(21);')
edit('projection.rs','fn native_paths(a:&V,raw:&str,row_map:&BTreeMap<&str,usize>)->io::Result<Vec<V>> {','fn native_paths(a:&V,raw:&str,row_map:&BTreeMap<&str,usize>)->io::Result<Vec<V>> {let _t=crate::profile::Timer::start(22);')
edit('projection.rs','fn annotation(&mut self,kind:&str,id:&str)->io::Result<V>{','fn annotation(&mut self,kind:&str,id:&str)->io::Result<V>{let _t=crate::profile::Timer::start(23);')


edit('features.rs','pub(crate) fn indices_prepared(prepared:&Prepared,parsed:&(String,String,Vec<(String,String)>,String))->io::Result<Vec<u32>>{','pub(crate) fn indices_prepared(prepared:&Prepared,parsed:&(String,String,Vec<(String,String)>,String))->io::Result<Vec<u32>>{let _t=crate::profile::Timer::start(8);')
edit('features.rs','fn raw_prepared(prepared:&Prepared,parsed:&(String,String,Vec<(String,String)>,String))->(Vec<u32>,Vec<u32>){','fn raw_prepared(prepared:&Prepared,parsed:&(String,String,Vec<(String,String)>,String))->(Vec<u32>,Vec<u32>){let signature_timer=crate::profile::Timer::start(9);')
edit('features.rs',' // Hash each descriptor directly from borrowed pieces. Final sort/dedup is unchanged.',' drop(signature_timer);let local_timer=crate::profile::Timer::start(10);\n // Hash each descriptor directly from borrowed pieces. Final sort/dedup is unchanged.')
edit('features.rs',' let mut context=Vec::new();',' drop(local_timer);let context_timer=crate::profile::Timer::start(11);\n let mut context=Vec::new();')
edit('features.rs',' (local,context)\n}',' drop(context_timer);\n (local,context)\n}')
edit('features.rs','pub(crate) fn project_indices(mut local:Vec<u32>,mut context:Vec<u32>)->Vec<u32>{','pub(crate) fn project_indices(mut local:Vec<u32>,mut context:Vec<u32>)->Vec<u32>{let _t=crate::profile::Timer::start(12);')
edit('projection.rs','let output=json::parse(&output)?;','let output={let _t=crate::profile::Timer::start(24);json::parse(&output)?};')
edit('projection.rs','cache.insert(key.clone(),json::parse(&events)?);','cache.insert(key.clone(),{let _t=crate::profile::Timer::start(25);json::parse(&events)?});')
edit('runtime.rs','preference:path.get("parts").dump_with_spaces(true),','preference:{let _t=crate::profile::Timer::start(26);path.get("parts").dump_with_spaces(true)},')
edit('gate.rs','let wc=freq.word(raw)?;','let wc={let _t=crate::profile::Timer::start(27);freq.word(raw)?};')
edit('gate.rs','let global=freq.path(&d.key)?;','let global={let _t=crate::profile::Timer::start(27);freq.path(&d.key)?};')
edit('search.rs','stats.expansions+=1;let sn=n.surface_node();','stats.expansions+=1;let sn=n.surface_node();let _expansion_timer=crate::profile::Timer::start(28);')
edit('search.rs','fn analysis(s:&State,e:&Lexeme,target:&str)->Analysis{','fn analysis(s:&State,e:&Lexeme,target:&str)->Analysis{let _t=crate::profile::Timer::start(29);')
edit('search.rs','let (_,seeds)=lex.seeds(&target)?;','let (_,seeds)={let _t=crate::profile::Timer::start(30);lex.seeds(&target)?};')
changed=sorted(p.name for p in root.glob('*.rs') if p.name!='profile.rs' and sha(p)!=sha(P100/'src/engine'/p.name))
assert changed==['codec.rs','features.rs','gate.rs','lib.rs','projection.rs','ranking.rs','runtime.rs','search.rs']
assert all(sha(p)==sha(P100/'src/engine'/p.name) for p in (BASE/'src/engine').glob('*.rs'))
write(BASE/'results/source-scope.json',dict(status='PASS',production_copy_hash_identical=True,instrumented_changes=changed,new_diagnostic_file='profile.rs',labels=31,public_default_changed=False,arithmetic_and_control_flow='Only scoped Timer creation/drop and diagnostic snapshot/reset; no candidate/score/rule/ID changes intended; paired behavior and cache checks required.'))
print('P101 diagnostic timers prepared; inclusive times cannot be summed or treated as production benchmark')
