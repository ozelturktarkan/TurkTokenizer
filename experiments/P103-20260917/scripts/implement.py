from common import *
p=BASE/'src/engine/search_state.rs';old=p.read_text(encoding='utf8')
assert old==(P102/'src/engine/search_state.rs').read_text(encoding='utf8')
method=r""" // Scratch is owned by one search/replay invocation; no reference escapes it.
 pub fn node_reuse<'a>(&self,slot:&'a mut Option<Node>)->&'a Node{
  #[cfg(node_oracle)] let prior=slot.as_ref().map(|n|n.ids.len());
  match slot{
   Some(out)=>{
    for(dst,src)in [(&mut out.surface,self.surface.as_ref()),(&mut out.pos,self.pos.as_ref()),
     (&mut out.phase,self.phase.as_ref()),(&mut out.par,self.par.as_ref()),
     (&mut out.num,self.num.as_ref()),(&mut out.poss,self.poss.as_ref())]{
     dst.clear();dst.push_str(src);
    }
    let path=self.lineage();
    out.ids.clear();out.ids.extend(path.iter().map(|h|h.rid));
    out.mids.truncate(path.len());out.contexts.truncate(path.len());
    for(i,h)in path.iter().enumerate(){
     if let Some(mid)=out.mids.get_mut(i){mid.clone_from(&h.mid);}else{out.mids.push(h.mid.clone());}
     if let Some(ctx)=out.contexts.get_mut(i){ctx.clone_from(&h.ctx);}else{out.contexts.push(h.ctx.clone());}
    }
    out.feats.clone_from(self.feats.as_ref());
    out.cop=self.cop;out.deriv=self.deriv;
   },
   None=>*slot=Some(self.node()),
  }
  let out=slot.as_ref().unwrap();
  #[cfg(node_oracle)] {
   let expected=self.node();
   macro_rules! same {($($field:ident),+)=>{$(assert_eq!(out.$field,expected.$field,stringify!($field));)+}}
   same!(surface,pos,phase,ids,mids,contexts,feats,par,num,poss,cop,deriv);
   use std::sync::atomic::Ordering::Relaxed;
   NODE_CHECKS[0].fetch_add(1,Relaxed);
   if let Some(depth)=prior{
    NODE_CHECKS[1].fetch_add(1,Relaxed);
    if out.ids.len()>depth{NODE_CHECKS[2].fetch_add(1,Relaxed);}
    if out.ids.len()<depth{NODE_CHECKS[3].fetch_add(1,Relaxed);}
   }
  }
  out
 }
"""
anchor=' pub fn seen(&self)->Seen'
assert old.count(anchor)==1
new=old.replace(anchor,method+anchor)
new+="""
#[cfg(node_oracle)]
static NODE_CHECKS:[std::sync::atomic::AtomicU64;4]=[const{std::sync::atomic::AtomicU64::new(0)};4];
#[cfg(node_oracle)]
pub fn node_checks()->[u64;4]{NODE_CHECKS.each_ref().map(|x|x.load(std::sync::atomic::Ordering::Relaxed))}
"""
p.write_text(new,encoding='utf8',newline='\n')
p=BASE/'src/engine/search.rs';s=p.read_text(encoding='utf8')
assert s==(P102/'src/engine/search.rs').read_text(encoding='utf8')
for before,after,count in [
 (' let possible=crate::suffix_filter::mask(&target);',' let mut node_slot=None;\n let possible=crate::suffix_filter::mask(&target);',1),
 ('let n=s.node();','let n=s.node_reuse(&mut node_slot);',2),
 (' let mut states=vec![(initial(&entry,cfg)?,root,inherited)];',' let mut node_slot=None;\n let mut states=vec![(initial(&entry,cfg)?,root,inherited)];',1),
 ('rule_context::final_ok(&s.node())?','rule_context::final_ok(s.node_reuse(&mut node_slot))?',1)]:
 assert s.count(before)==count,(before,s.count(before));s=s.replace(before,after)
p.write_text(s,encoding='utf8',newline='\n')
p=BASE/'src/engine/lib.rs';s=p.read_text(encoding='utf8')
assert s==(P102/'src/engine/lib.rs').read_text(encoding='utf8')
s+='\n#[cfg(node_oracle)]\npub fn diagnostic_node_reuse_checks()->[u64;4]{search_state::node_checks()}\n'
p.write_text(s,encoding='utf8',newline='\n')
main=(BASE/'src/main.rs').read_text(encoding='utf8')
before='"candidate_cache":r.cache_info(),'
assert main.count(before)==1
main=main.replace(before,before+'"node_reuse_checks":V::Array(p82::diagnostic_node_reuse_checks().iter().map(|x|n(*x as usize)).collect()),')
with (BASE/'src/node_oracle_main.rs').open('x',encoding='utf8') as f:f.write(main)
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P102/'src/engine'/p.name))
assert changed==['lib.rs','search.rs','search_state.rs'],changed
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name not in changed},old_node_function_preserved=True,rule_and_score_sources_unchanged=True,production_main_unchanged=sha(BASE/'src/main.rs')==sha(P102/'src/main.rs'),oracle_checks_cfg_only=True,weights_sha256=sha(DATA/'weights-f32.bin'),search_only_change='Two per-call scratch slots, two visit call sites and replay final-check call site; same rules/order/limits.'))
print('IMPLEMENT PASS',changed,flush=True)
