from common import *
view=r'''
// A rejected transition need not clone every field of its input node.
// Each modified field becomes owned explicitly; accepted output owns all data.
struct View<'a>{pos:Cow<'a,str>,phase:Cow<'a,str>,feats:Cow<'a,Ctx>,par:Cow<'a,str>,num:Cow<'a,str>,poss:Cow<'a,str>,cop:u32,deriv:u32}
impl<'a> View<'a>{
 fn new(n:&'a Node)->Self{Self{pos:Cow::Borrowed(&n.pos),phase:Cow::Borrowed(&n.phase),feats:Cow::Borrowed(&n.feats),par:Cow::Borrowed(&n.par),num:Cow::Borrowed(&n.num),poss:Cow::Borrowed(&n.poss),cop:n.cop,deriv:n.deriv}}
 fn into_out(self)->Out{Out{pos:self.pos.into_owned(),phase:self.phase.into_owned(),feats:self.feats.into_owned(),par:self.par.into_owned(),num:self.num.into_owned(),poss:self.poss.into_owned(),cop:self.cop,deriv:self.deriv}}
}
'''
for arm in ['state','rows','fast']:
 dest=BASE/'src'/('engine_'+arm);dest.mkdir(exist_ok=False)
 for p in (P87/'src/engine').glob('*.rs'):(dest/p.name).write_bytes(p.read_bytes())
 if arm in ['state','fast']:
  p=dest/'rule_transition.rs';s=p.read_text(encoding='utf8');a=s.index('fn base(');b=s.index('\nfn r1(',a);block=s[a:b];assert block.count('let mut o=n.out();')==1
  block=block.replace('let mut o=n.out();','let mut o=View::new(n);').replace('&mut o.feats','o.feats.to_mut()').replace('o.feats.clear()','o.feats.to_mut().clear()').replace('o.poss.clear()','o.poss.to_mut().clear()').replace('o.feats.clone()','o.feats.as_ref().clone()').replace('"N",o.feats,','"N",o.feats.into_owned(),').replace('Ok(Some(vec![o]))','Ok(Some(vec![o.into_out()]))')
  p.write_text(s[:a]+view+block+s[b:],encoding='utf8')
 if arm in ['rows','fast']:
  p=dest/'surface.rs';s=p.read_text(encoding='utf8').replace('use std::path::Path;','use std::path::Path;\nuse std::borrow::Cow;').replace('pub struct Row {pub id:String,pub suffix:String,pub class:String,',"pub struct Row<'a> {pub id:Cow<'a,str>,pub suffix:Cow<'a,str>,pub class:Cow<'a,str>,").replace('impl Row {',"impl Row<'_> {").replace('id:text_in(r)?,suffix:text_in(r)?,class:text_in(r)?,','id:text_in(r)?.into(),suffix:text_in(r)?.into(),class:text_in(r)?.into(),');p.write_text(s,encoding='utf8')
  p=dest/'rule_data.rs';s=p.read_text(encoding='utf8').replace('pub fn surface_row(&self)->crate::surface::Row{',"pub fn surface_row(&self)->crate::surface::Row<'_>{");p.write_text(s,encoding='utf8')
 print(arm,[p.name for p in dest.glob('*.rs') if sha(p)!=sha(P87/'src/engine'/p.name)])
write(BASE/'profile-guided-plan.json',dict(status='FROZEN_BEFORE_OPTIMIZED_TIMING',arms={'state':'Borrow node output until its fields are changed or returned','rows':'Borrow immutable static surface-rule strings','fast':'Combined state and rows'},rationale='Profile: 1.407 million Node.out clones and 846153 surface-row copies on first 14 comments. Candidate order, limits, errors and audit counters remain computed through same branches.',not_chosen=['ASCII fast path: smaller measured lower cost','Search JSON metadata pruning: smaller measured cost'],weights_and_rules_unchanged=True))