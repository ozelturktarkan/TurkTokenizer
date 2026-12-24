from common import *
root=BASE/'src/profile'
profile=r'''
use std::{cell::Cell,time::Instant};
use crate::{json::{V,s,n,f},obj};
const N:usize=18;
thread_local!{static TIMES:Cell<[u128;N]>=const{Cell::new([0;N])};static CALLS:Cell<[u64;N]>=const{Cell::new([0;N])};}
pub struct Timer{slot:usize,start:Instant}
impl Timer{pub fn start(slot:usize)->Self{CALLS.with(|m|{let mut a=m.get();a[slot]+=1;m.set(a);});Self{slot,start:Instant::now()}}}
impl Drop for Timer{fn drop(&mut self){let ns=self.start.elapsed().as_nanos();TIMES.with(|m|{let mut a=m.get();a[self.slot]+=ns;m.set(a);});}}
pub fn reset(){TIMES.with(|m|m.set([0;N]));CALLS.with(|m|m.set([0;N]));}
pub fn snapshot()->V{
 let times=TIMES.with(Cell::get);let calls=CALLS.with(Cell::get);
 let names=["rules_apply_total","transition","surface_changed","surface_prefix","next_constraint","build_context","check_record","unicode_lower","node_out_clone","surface_row_copy","state_node_copy","provider_candidates","search","replay","annotation","search_result_json_parse","native_paths","project"];
 V::Array((0..N).map(|i|obj!("name":s(names[i]),"calls":n(calls[i]as usize),"seconds":f(times[i]as f64/1e9))).collect())
}
'''
(root/'profile.rs').write_text(profile,encoding='utf8')
p=root/'lib.rs';p.write_text(p.read_text(encoding='utf8')+'\npub mod profile;\n',encoding='utf8')
def edit(file,before,after):
 p=root/file;s=p.read_text(encoding='utf8');assert s.count(before)==1,(file,before,s.count(before));p.write_text(s.replace(before,after),encoding='utf8')
edit('rules.rs','a[0]+=1;let Some(out)=transition(n,e,&ROWS[rid],mid,lex)?else','let _total_timer=crate::profile::Timer::start(0);a[0]+=1;let measured_out={let _timer=crate::profile::Timer::start(1);transition(n,e,&ROWS[rid],mid,lex)?};let Some(out)=measured_out else')
edit('rules.rs','let(stem,trace)=surface::changed(cfg,sn,e,&sr,mid)?;','let(stem,trace)={let _timer=crate::profile::Timer::start(2);surface::changed(cfg,sn,e,&sr,mid)?};')
edit('rules.rs','if !surface::prefix(cfg,sn,e,&sr,mid,&text,target)?','if !{let _timer=crate::profile::Timer::start(3);surface::prefix(cfg,sn,e,&sr,mid,&text,target)?}')
edit('rules.rs','if !rule_context::next_ok(n,row,mid)?','if !{let _timer=crate::profile::Timer::start(4);rule_context::next_ok(n,row,mid)?}')
edit('rules.rs','let mut context=rule_context::context(n,e,row,mid,&stem,target)?;','let mut context={let _timer=crate::profile::Timer::start(5);rule_context::context(n,e,row,mid,&stem,target)?};')
edit('rules.rs','if !rule_context::check_record(row,&context,true)?.is_empty()','if !{let _timer=crate::profile::Timer::start(6);rule_context::check_record(row,&context,true)?}.is_empty()')
edit('unicode.rs','pub fn lower(raw:&str)->String {','pub fn lower(raw:&str)->String {let _timer=crate::profile::Timer::start(7);')
edit('rule_values.rs','pub fn out(&self)->Out{Out{','pub fn out(&self)->Out{let _timer=crate::profile::Timer::start(8);Out{')
edit('rule_data.rs','pub fn surface_row(&self)->crate::surface::Row{crate::surface::Row{','pub fn surface_row(&self)->crate::surface::Row{let _timer=crate::profile::Timer::start(9);crate::surface::Row{')
edit('search_state.rs','pub fn node(&self)->Node{','pub fn node(&self)->Node{let _timer=crate::profile::Timer::start(10);')
edit('projection.rs','pub fn candidates(&mut self,raw:&str)->io::Result<V> {','pub fn candidates(&mut self,raw:&str)->io::Result<V> {let _timer=crate::profile::Timer::start(11);')
edit('search.rs','pub fn search(raw:&str,limits:[u32;3],lex:&mut Store,cfg:&mut surface::Config)->io::Result<(String,String)>{','pub fn search(raw:&str,limits:[u32;3],lex:&mut Store,cfg:&mut surface::Config)->io::Result<(String,String)>{let _timer=crate::profile::Timer::start(12);')
edit('search.rs','pub fn replay(raw:&str,id:&str,final_pos:&str,inherited:bool,ids:&[usize],mids:&[String],features:&Ctx,lex:&mut Store,cfg:&mut surface::Config)->io::Result<(String,String)>{','pub fn replay(raw:&str,id:&str,final_pos:&str,inherited:bool,ids:&[usize],mids:&[String],features:&Ctx,lex:&mut Store,cfg:&mut surface::Config)->io::Result<(String,String)>{let _timer=crate::profile::Timer::start(13);')
edit('projection.rs','fn annotation(&mut self,kind:&str,id:&str)->io::Result<V>{','fn annotation(&mut self,kind:&str,id:&str)->io::Result<V>{let _timer=crate::profile::Timer::start(14);')
edit('projection.rs','let output=json::parse(&output)?;','let output={let _timer=crate::profile::Timer::start(15);json::parse(&output)?};')
edit('projection.rs','fn native_paths(a:&V,raw:&str,row_map:&BTreeMap<&str,usize>)->io::Result<Vec<V>> {','fn native_paths(a:&V,raw:&str,row_map:&BTreeMap<&str,usize>)->io::Result<Vec<V>> {let _timer=crate::profile::Timer::start(16);')
edit('projection.rs','fn project(a:&V,raw:&str)->Option<Vec<V>> {','fn project(a:&V,raw:&str)->Option<Vec<V>> {let _timer=crate::profile::Timer::start(17);')
p=BASE/'src/main.rs';s=p.read_text(encoding='utf8').replace('"candidate_cache":r.cache_info(),','"deep_profile":p82::profile::snapshot(),"candidate_cache":r.cache_info(),').replace('"reset_profile"=>{','"reset_profile"=>{p82::profile::reset();');(BASE/'src/profile_main.rs').write_text(s,encoding='utf8')
print('P88 diagnostic instrumentation only; timers are nested, do not sum them')