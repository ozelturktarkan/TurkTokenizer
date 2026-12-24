// P601 · cevir.py tarafından üretilmiştir. Her işlevin kaynak satırı belirtilir.
#![allow(unused_assignments,unused_variables,unused_mut,unreachable_code,non_snake_case,unused_parens)]
use super::*;
// z601 L68
#[inline(never)]
pub(super) fn z601_select(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_plan=args[0].clone();
let mut v_base=args[1].clone();
let mut v_alternatives=args[2].clone();
let mut v_physical=args[3].clone();
let mut v_words=args[4].clone();
let mut v_archive=D::Nil;
let mut v_base84=D::Nil;
let mut v_before=D::Nil;
let mut v_changes=D::Nil;
let mut v_current=D::Nil;
let mut v_extra=D::Nil;
let mut v_p79=D::Nil;
let mut v_p81=D::Nil;
let mut v_p83=D::Nil;
let mut v_p85=D::Nil;
let mut v_p86=D::Nil;
let mut v_p87=D::Nil;
let mut v_p88=D::Nil;
let mut v_pairs=D::Nil;
let mut v_paths=D::Nil;
let mut v_pending=D::Nil;
let mut v_pool=D::Nil;
let mut v_prior=D::Nil;
let mut v_prior80=D::Nil;
let mut v_sides=D::Nil;
let mut v_split=D::Nil;
let mut v_systems=D::Nil;
let mut v_text=D::Nil;
let mut v_ties=D::Nil;
let mut v_trace=D::Nil;
let mut v_trace96=D::Nil;
let mut v_trace97=D::Nil;
let mut v_weak=D::Nil;

{let tmp=v_plan.clone().field("text");v_text=tmp.clone();}
v_changes=env.changes.clone();
{let tmp=v_base.clone();v_current=tmp.clone();}
{let tmp=z601_first(env,vec![v_plan.clone(),v_base.clone(),v_alternatives.clone(),v_physical.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_prior=parts[0].clone();v_extra=parts[1].clone();}
v_current=env.record(&v_current,ds("P574"),i574_project(env,vec![v_base.clone(),v_prior.clone(),ds("iyelik")]));
v_current=env.record(&v_current,ds("P575"),i574_project(env,vec![v_current.clone(),v_extra.clone(),ds("baglam")]));
{let tmp=i576_proposal_trace(env,vec![v_text.clone(),v_current.clone(),v_prior.clone(),v_physical.clone()]);v_pending=tmp.clone();}
{let tmp=i576_views(env,vec![v_current.clone(),v_pending.clone()]);v_paths=tmp.clone();}
v_current=env.record(&v_current,ds("P576"),v_paths.clone().at(ds("yapisal")));
{let tmp=i577_partition(env,vec![v_text.clone(),v_current.clone(),v_pending.clone()]);v_split=tmp.clone();}
v_current=env.record(&v_current,ds("P577"),i577_views(env,vec![v_paths.clone(),v_split.clone()]).at(ds("ek")));
{let tmp=i578_sentence(env,vec![v_text.clone(),v_current.clone(),v_physical.clone(),dict(vec![]),v_words.clone()]).snapshot();v_pool=tmp.clone();}
{let tmp=i579_inspect(env,vec![v_text.clone(),v_current.clone(),v_pool.clone()]);v_p79=tmp.clone();}
v_current=env.record(&v_current,ds("P579"),i579_views(env,vec![v_current.clone(),v_p79.clone()]).at(ds("baglam")));
{let tmp=i580_inspect(env,vec![v_text.clone(),v_current.clone(),v_pool.clone()]).snapshot();v_weak=tmp.clone();}
{let tmp=i580_views(env,vec![v_current.clone(),v_weak.clone()]);v_prior80=tmp.clone();}
{let tmp=i581_inspect(env,vec![v_text.clone(),v_current.clone(),v_weak.clone()]);v_p81=tmp.clone();}
v_current=env.record(&v_current,ds("P581"),i581_views(env,vec![v_prior80.clone(),v_p81.clone()]).at(ds("kosul")));
{let tmp=i582_inspect(env,vec![v_text.clone(),v_current.clone(),v_pool.clone()]).snapshot();v_ties=tmp.clone();}
{let tmp=i582_views(env,vec![v_current.clone(),v_ties.clone()]);v_sides=tmp.clone();}
v_current=env.record(&v_current,ds("P582"),v_sides.clone().at(ds("dar")));
{let tmp=i583_inspect(env,vec![v_text.clone(),v_sides.clone(),v_ties.clone()]);v_p83=tmp.clone();}
v_current=env.record(&v_current,ds("P583"),i583_views(env,vec![v_sides.clone(),v_p83.clone()]).at(ds("baglam")));
{let tmp=i584_inspect(env,vec![v_text.clone(),v_current.clone(),v_ties.clone(),v_pool.clone()]).snapshot();v_pairs=tmp.clone();}
v_current=env.record(&v_current,ds("P584"),i584_views(env,vec![v_current.clone(),v_pairs.clone()]).at(ds("genis")));v_base84=v_current.clone();
{let tmp=i585_inspect(env,vec![v_text.clone(),v_current.clone(),v_ties.clone(),v_pool.clone(),v_pairs.clone()]);v_p85=tmp.clone();}
v_current=env.record(&v_current,ds("P585"),i585_views(env,vec![v_current.clone(),v_p85.clone()]).at(ds("genis")));
{let tmp=i586_inspect(env,vec![v_text.clone(),v_base84.clone(),v_current.clone(),v_pool.clone()]);v_p86=tmp.clone();}
v_current=env.record(&v_current,ds("P586"),i586_views(env,vec![v_current.clone(),v_p86.clone()]).at(ds("baglam")));
{let tmp=i587_inspect(env,vec![v_text.clone(),v_current.clone(),v_pool.clone()]).snapshot();v_p87=tmp.clone();}
{let tmp=i587_views(env,vec![v_current.clone(),v_p87.clone()]);v_systems=tmp.clone();}
v_current=env.record(&v_current,ds("P587"),v_systems.clone().at(ds("ipucu")));
{let tmp=i588_inspect(env,vec![v_text.clone(),v_systems.clone(),v_p87.clone(),v_pool.clone()]);v_p88=tmp.clone();}
v_current=env.record(&v_current,ds("P588"),i588_views(env,vec![v_current.clone(),v_p88.clone()]).at(ds("ad")));
{let tmp=i589_inspect(env,vec![v_text.clone(),v_current.clone(),v_p87.clone(),v_pool.clone()]).snapshot();v_archive=tmp.clone();}
v_current=env.record(&v_current,ds("P589"),i589_views(env,vec![v_current.clone(),v_archive.clone()]).at(ds("genis")));
{let tmp=i590_inspect(env,vec![v_text.clone(),v_current.clone(),v_archive.clone(),v_pool.clone()]).snapshot();v_trace=tmp.clone();}
{let tmp=v_current.clone();v_before=tmp.clone();}
v_current=env.record(&v_current,ds("P590"),i590_views(env,vec![v_current.clone(),v_trace.clone()]).at(ds("genis")));
if (ds("P590").cmp_to("In",&seq(vec![ds("P592"),ds("P593"),ds("P594")]))){
{let tmp=z601_merge(env,vec![v_archive.clone(),v_trace.clone(),(if (ds("P590").cmp_to("Eq",&ds("P594"))){v_before.clone()}else{D::Nil})]);v_archive=tmp.clone();}
}
{let tmp=i591_inspect(env,vec![v_text.clone(),v_current.clone(),v_archive.clone(),v_pool.clone()]).snapshot();v_trace=tmp.clone();}
{let tmp=v_current.clone();v_before=tmp.clone();}
v_current=env.record(&v_current,ds("P591"),i591_views(env,vec![v_current.clone(),v_trace.clone()]).at(ds("genis")));
if (ds("P591").cmp_to("In",&seq(vec![ds("P592"),ds("P593"),ds("P594")]))){
{let tmp=z601_merge(env,vec![v_archive.clone(),v_trace.clone(),(if (ds("P591").cmp_to("Eq",&ds("P594"))){v_before.clone()}else{D::Nil})]);v_archive=tmp.clone();}
}
{let tmp=i592_inspect(env,vec![v_text.clone(),v_current.clone(),v_archive.clone(),v_pool.clone()]).snapshot();v_trace=tmp.clone();}
{let tmp=v_current.clone();v_before=tmp.clone();}
v_current=env.record(&v_current,ds("P592"),i592_views(env,vec![v_current.clone(),v_trace.clone()]).at(ds("genis")));
if (ds("P592").cmp_to("In",&seq(vec![ds("P592"),ds("P593"),ds("P594")]))){
{let tmp=z601_merge(env,vec![v_archive.clone(),v_trace.clone(),(if (ds("P592").cmp_to("Eq",&ds("P594"))){v_before.clone()}else{D::Nil})]);v_archive=tmp.clone();}
}
{let tmp=i593_inspect(env,vec![v_text.clone(),v_current.clone(),v_archive.clone(),v_pool.clone()]).snapshot();v_trace=tmp.clone();}
{let tmp=v_current.clone();v_before=tmp.clone();}
v_current=env.record(&v_current,ds("P593"),i593_views(env,vec![v_current.clone(),v_trace.clone()]).at(ds("genis")));
if (ds("P593").cmp_to("In",&seq(vec![ds("P592"),ds("P593"),ds("P594")]))){
{let tmp=z601_merge(env,vec![v_archive.clone(),v_trace.clone(),(if (ds("P593").cmp_to("Eq",&ds("P594"))){v_before.clone()}else{D::Nil})]);v_archive=tmp.clone();}
}
{let tmp=i594_inspect(env,vec![v_text.clone(),v_current.clone(),v_archive.clone(),v_pool.clone()]).snapshot();v_trace=tmp.clone();}
{let tmp=v_current.clone();v_before=tmp.clone();}
v_current=env.record(&v_current,ds("P594"),i594_views(env,vec![v_current.clone(),v_trace.clone()]).at(ds("genis")));
if (ds("P594").cmp_to("In",&seq(vec![ds("P592"),ds("P593"),ds("P594")]))){
{let tmp=z601_merge(env,vec![v_archive.clone(),v_trace.clone(),(if (ds("P594").cmp_to("Eq",&ds("P594"))){v_before.clone()}else{D::Nil})]);v_archive=tmp.clone();}
}
{let tmp=i596_inspect(env,vec![v_text.clone(),v_current.clone(),v_archive.clone(),v_pool.clone()]).snapshot();v_trace96=tmp.clone();}
v_current=env.record(&v_current,ds("P596"),i595_views(env,vec![v_current.clone(),v_trace96.clone()]).at(ds("genis")));
{let tmp=i597_inspect(env,vec![v_text.clone(),v_current.clone(),v_trace96.clone(),v_pool.clone(),v_physical.clone(),dict(vec![])]);v_trace97=tmp.clone();}
v_current=env.record(&v_current,ds("P597"),i597_views(env,vec![v_current.clone(),v_trace97.clone()]).at(ds("genis")));
return seq(vec![v_current.clone(),v_changes.clone(),v_pool.clone()]);
D::Nil }

// z601 L35
#[inline(never)]
pub(super) fn z601_first(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_plan=args[0].clone();
let mut v_spans=args[1].clone();
let mut v_alternatives=args[2].clone();
let mut v_physical=args[3].clone();
let mut v_args=D::Nil;
let mut v_arms=D::Nil;
let mut v_extra=D::Nil;
let mut v_family=D::Nil;
let mut v_i=D::Nil;
let mut v_item=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_prior=D::Nil;
let mut v_raw=D::Nil;
let mut v_reason=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_use=D::Nil;
let mut v_v=D::Nil;
let mut v_why=D::Nil;
{let tmp=seq(vec![dict(vec![]),dict(vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_prior=parts[0].clone();v_extra=parts[1].clone();}
for row in v_alternatives.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=v_spans.clone().at(v_i.clone());v_s=tmp.clone();}
if ((v_s.clone().at(ds("route")).cmp_to("NotEq",&ds("MORPH")))||!((v_v.clone().at(ds("alt"))).yes())||!((v_v.clone().at(ds("alt_ids"))).yes())){
continue;
}
{let tmp=v_plan.clone().field("text").cut(v_s.clone().at(ds("start")),v_s.clone().at(ds("end")));v_raw=tmp.clone();}
assert!(((v_s.clone().at(ds("chosen")).cmp_to("Eq",&v_v.clone().at(ds("chosen"))))&&(env.single(v_s.clone(),v_v.clone().at(ds("alt"))).cmp_to("Eq",&v_v.clone().at(ds("alt_ids"))))),"{} {}","z601 L43",v_j.clone().plus(ds(" · P567 rakip yolu")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(i570_neighbors(env,vec![v_plan.clone().field("text"),v_plan.clone().field("units"),v_spans.clone(),v_i.clone(),v_step.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_right=parts[1].clone();}
{let tmp=seq(vec![v_s.clone().at(ds("chosen")),v_v.clone().at(ds("alt")),v_s.clone().at(ds("keys")),v_left.clone(),v_right.clone()]);v_args=tmp.clone();}
{let tmp=k574_proposal(env,{let mut flat=Vec::new();flat.extend(v_args.clone().iter());flat});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_arms=parts[0].clone();v_reason=parts[1].clone();}
{let tmp=dict(vec![(ds("key"),v_s.clone().at(ds("chosen"))),(ds("alt"),v_v.clone().at(ds("alt"))),(ds("ids"),v_v.clone().at(ds("alt_ids"))),(ds("arms"),builtin("list",vec![v_arms.clone()])),(ds("reason"),v_reason.clone())]);v_item=tmp.clone();}
{let tmp=v_item.clone();v_prior.clone().put(v_j.clone(),tmp.clone());}
if ((ds("iyelik").cmp_to("NotIn",&v_arms.clone()))&&(ds("ortak").cmp_to("In",&v_arms.clone()))){
{let tmp=k575_decision(env,{let mut flat=Vec::new();flat.extend(v_args.clone().iter());flat});let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_use=parts[0].clone();v_family=parts[1].clone();v_why=parts[2].clone();}
{let tmp=dict(vec![(D::Nil,v_item.clone()),(ds("arms"),builtin("list",vec![v_use.clone()])),(ds("family"),v_family.clone()),(ds("why"),v_why.clone())]);v_extra.clone().put(v_j.clone(),tmp.clone());}
}
}}
return seq(vec![v_prior.clone(),v_extra.clone()]);
D::Nil }

// i574 L11
#[inline(never)]
pub(super) fn i574_project(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_spans=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_arm=args[2].clone();
let mut v_entry=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_output=D::Nil;
let mut v_s=D::Nil;
{let tmp=builtin("list",vec![v_spans.clone()]);v_output=tmp.clone();}
for row in v_trace.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_entry=parts[1].clone();{
if (v_arm.clone().cmp_to("NotIn",&v_entry.clone().at(ds("arms")))){
continue;
}
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=v_spans.clone().at(v_i.clone());v_s=tmp.clone();}
assert!(((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))&&(v_s.clone().at(ds("chosen")).cmp_to("Eq",&v_entry.clone().at(ds("key"))))&&(v_entry.clone().at(ds("alt")).cmp_to("In",&v_s.clone().at(ds("keys"))))&&(v_entry.clone().at(ds("ids"))).yes()&&(v_entry.clone().at(ds("ids")).cmp_to("NotEq",&v_s.clone().at(ds("ids"))))),"{} {}","i574 L18",ds("P574 gölge aday").txt());
{let tmp=dict(vec![(D::Nil,v_s.clone()),(ds("chosen"),v_entry.clone().at(ds("alt"))),(ds("chosen_ids"),v_entry.clone().at(ds("ids"))),(ds("ids"),v_entry.clone().at(ds("ids"))),(ds("reason"),ds("P574_SHADOW")),(ds("prob"),D::Nil),(ds("risk"),D::Nil)]);v_output.clone().put(v_i.clone(),tmp.clone());}
}}
return v_output.clone();
D::Nil }

// i576 L62
#[inline(never)]
pub(super) fn i576_proposal_trace(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_prior=args[2].clone();
let mut v_physical=args[3].clone();
let mut v_L=D::Nil;
let mut v_R=D::Nil;
let mut v_i=D::Nil;
let mut v_indexes=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_links=D::Nil;
let mut v_pending=D::Nil;
let mut v_repeated=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_same=D::Nil;
let mut v_t=D::Nil;
let mut v_units=D::Nil;
let mut v_use=D::Nil;
let mut v_v=D::Nil;
let mut v_why=D::Nil;
let mut v_words=D::Nil;
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_u=parts[0].clone();let v_s=parts[1].clone();buf.push(i576_word(env,vec![v_text.clone(),v_u.clone(),v_s.clone()]));}seq(buf)});v_words=tmp.clone();}
{let tmp=dict(vec![]);v_pending=tmp.clone();}
{let tmp=builtin("set",vec![]);v_links=tmp.clone();}
for row in v_prior.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=v_words.clone().at(v_i.clone());v_t=tmp.clone();}
{let tmp=v_base.clone().at(v_i.clone());v_s=tmp.clone();}
assert!(((seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]).cmp_to("Eq",&seq(vec![v_units.clone().at(v_i.clone()).field("start"),v_units.clone().at(v_i.clone()).field("end"),v_units.clone().at(v_i.clone()).field("kind")])))&&(v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))&&(v_s.clone().at(ds("ids")).cmp_to("Eq",&v_s.clone().at(ds("chosen_ids"))))&&(v_t.clone().field("key")).yes()),"{} {}","i576 L71",v_j.clone().plus(ds(" P575 yolu")).txt());
if (v_s.clone().at(ds("chosen")).cmp_to("Eq",&v_v.clone().at(ds("alt")))){
assert!((v_s.clone().at(ds("ids")).cmp_to("Eq",&v_v.clone().at(ds("ids")))),"{} {}","i576 L74",v_j.clone().plus(ds(" korunmuş alternatif")).txt());
continue;
}
assert!(((v_s.clone().at(ds("chosen")).cmp_to("Eq",&v_v.clone().at(ds("key"))))&&(v_v.clone().at(ds("ids"))).yes()&&(env.single(v_s.clone(),v_v.clone().at(ds("alt"))).cmp_to("Eq",&v_v.clone().at(ds("ids"))))&&(env.decode.at(v_v.clone().at(ds("ids"))).cmp_to("Eq",&v_t.clone().field("raw")))),"{} {}","i576 L76",v_j.clone().plus(ds(" P21 fiziksel aday")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_k=item;buf.push(i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_k.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_L=parts[0].clone();v_R=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_L.clone().iter(){let v_k=item;buf.push(v_words.clone().at(v_k.clone()));}seq(buf)});v_left=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_R.clone().iter(){let v_k=item;buf.push(v_words.clone().at(v_k.clone()));}seq(buf)});v_right=tmp.clone();}
{let tmp=i576_parallel(env,vec![v_units.clone(),v_words.clone(),v_L.clone(),v_R.clone()]);v_repeated=tmp.clone();}
{let tmp=db((v_s.clone().at(ds("ids")).cmp_to("Eq",&v_v.clone().at(ds("ids")))));v_same=tmp.clone();}
{let tmp=k576_decide(env,vec![v_t.clone(),v_v.clone().at(ds("alt")),v_left.clone(),v_right.clone(),v_same.clone(),v_repeated.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_use=parts[0].clone();v_why=parts[1].clone();}
assert!((!((v_same.clone()).yes())||!((v_use.clone()).yes())),"{} {}","i576 L84",ds("Aynı fiziksel kimlikler ayrı tutulmalı").txt());
if (v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ"))){
for row in seq(vec![v_L.clone(),v_R.clone()]).iter(){v_indexes=row;{
if ((v_indexes.clone()).yes()&&(v_t.clone().field("form").cmp_to("Eq",&v_words.clone().at(v_indexes.clone().at(di(0))).field("form")))){
v_links.clone().method("add",vec![builtin("tuple",vec![seq(vec![v_j.clone(),builtin("str",vec![v_indexes.clone().at(di(0))])]).ordered("normal")])]);
}
}}
}
{let tmp=dict(vec![(ds("key"),v_t.clone().field("key")),(ds("alt"),v_v.clone().at(ds("alt"))),(ds("ids"),v_v.clone().at(ds("ids"))),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("arms"),builtin("list",vec![v_use.clone()])),(ds("why"),v_why.clone()),(ds("same_ids"),v_same.clone()),(ds("parallel"),v_repeated.clone()),(ds("left"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})),(ds("right"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)}))]);v_pending.clone().put(v_j.clone(),tmp.clone());}
}}
i576_require_both(env,vec![v_pending.clone(),v_links.clone()]);
return v_pending.clone();
D::Nil }

// i576 L95
#[inline(never)]
pub(super) fn i576_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_arm=D::Nil;
let mut v_result=D::Nil;
{let tmp=dict(vec![(ds("baglam"),v_base.clone())]);v_result=tmp.clone();}
for row in seq(vec![ds("yapisal"),ds("genis")]).iter(){v_arm=row;{
{let tmp=i574_project(env,vec![v_base.clone(),v_trace.clone(),v_arm.clone()]);v_result.clone().put(v_arm.clone(),tmp.clone());}
}}
return v_result.clone();
D::Nil }

// i577 L22
#[inline(never)]
pub(super) fn i577_partition(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_proposals=args[2].clone();
let mut v_j=D::Nil;
let mut v_policy=D::Nil;
let mut v_raw=D::Nil;
let mut v_s=D::Nil;
let mut v_trace=D::Nil;
let mut v_use=D::Nil;
let mut v_v=D::Nil;
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_proposals.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=v_base.clone().at(builtin("int",vec![v_j.clone()]));v_s=tmp.clone();}
{let tmp=v_text.clone().cut(v_s.clone().at(ds("start")),v_s.clone().at(ds("end")));v_raw=tmp.clone();}
{let tmp=k577_separate(env,vec![v_raw.clone(),v_v.clone().at(ds("key")),v_v.clone().at(ds("alt")),v_v.clone().at(ds("left")),v_v.clone().at(ds("right")),v_v.clone().at(ds("arms")),v_v.clone().at(ds("same_ids"))]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_use=parts[0].clone();v_policy=parts[1].clone();}
if (ds("yapisal").cmp_to("In",&v_v.clone().at(ds("arms")))){
assert!((!((v_use.clone()).yes())&&(v_s.clone().at(ds("chosen")).cmp_to("Eq",&v_v.clone().at(ds("alt"))))&&(v_s.clone().at(ds("ids")).cmp_to("Eq",&v_v.clone().at(ds("ids"))))),"{} {}","i577 L30",v_j.clone().plus(ds(" taban")).txt());
continue;
}
assert!(((v_s.clone().at(ds("chosen")).cmp_to("Eq",&v_v.clone().at(ds("key"))))&&(v_s.clone().at(ds("ids")).cmp_to("Eq",&v_s.clone().at(ds("chosen_ids"))))&&(v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))&&(v_v.clone().at(ds("alt")).cmp_to("In",&v_s.clone().at(ds("keys"))))&&(builtin("len",vec![v_use.clone()]).cmp_to("LtE",&di(1)))&&(builtin("bool",vec![v_use.clone()]).cmp_to("Eq",&db((ds("genis").cmp_to("In",&v_v.clone().at(ds("arms")))))))),"{} {}","i577 L32",v_j.clone().plus(ds(" ayrım")).txt());
{let tmp=dict(vec![(D::Nil,v_v.clone()),(ds("source_arms"),v_v.clone().at(ds("arms"))),(ds("arms"),builtin("list",vec![v_use.clone()])),(ds("policy"),v_policy.clone())]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i577 L39
#[inline(never)]
pub(super) fn i577_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_paths=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_base=D::Nil;
{let tmp=v_paths.clone().at(ds("yapisal"));v_base=tmp.clone();}
return dict(vec![(ds("yapisal"),v_base.clone()),(ds("genis"),v_paths.clone().at(ds("genis"))),(D::Nil,({let mut buf=Vec::new();for item in seq(vec![ds("ek"),ds("ikileme")]).iter(){let v_arm=item;buf.push((v_arm.clone(),i574_project(env,vec![v_base.clone(),v_trace.clone(),v_arm.clone()])));}dict(buf)}))]);
D::Nil }

// i578 L56
#[inline(never)]
pub(super) fn i578_sentence(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_physical=args[2].clone();
let mut v_cache=args[3].clone();
let mut v_words=args[4].clone();
let mut v_candidates=D::Nil;
let mut v_d=D::Nil;
let mut v_hold=D::Nil;
let mut v_i=D::Nil;
let mut v_left=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_t=D::Nil;
let mut v_tokens=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
{let tmp=seq(vec![]);v_tokens=tmp.clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i578 L60",ds("P577 aralığı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){
assert!(((v_u.clone().field("kind").cmp_to("In",&seq(vec![ds("WORD"),ds("ABBREVIATION")])))&&(v_s.clone().at(ds("complete"))).yes()&&(v_s.clone().at(ds("boundary"))).yes()&&(v_s.clone().at(ds("chosen")).cmp_to("In",&v_s.clone().at(ds("keys"))))&&(v_s.clone().at(ds("chosen_ids")).cmp_to("Eq",&v_s.clone().at(ds("ids"))))),"{} {}","i578 L63",v_raw.clone().plus(ds(" P577 kabulü")).txt());
v_tokens.clone().method("append",vec![env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],false)]);
}else{
v_tokens.clone().method("append",vec![env.word(vec![v_raw.clone()],false)]);
}
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in builtin("enumerate",vec![builtin("strict_zip",vec![v_base.clone(),v_tokens.clone()])]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_i=parts[0].clone();let parts_1=parts[1].clone().iter();assert_eq!(parts_1.len(),2);v_s=parts_1[0].clone();v_t=parts_1[1].clone();{
if !((v_t.clone().field("key")).yes()){
continue;
}
{let tmp=env.pool.at(v_s.clone().field("start"));v_candidates=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(({let mut buf=Vec::new();for item in i576_context(env,vec![v_units.clone(),v_tokens.clone(),v_i.clone(),v_step.clone()]).iter(){let v_j=item;buf.push(v_tokens.clone().at(v_j.clone()));}seq(buf)}));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_right=parts[1].clone();}
{let tmp=db((v_s.clone().at(ds("reason")).cmp_to("Eq",&ds("P574_SHADOW"))));v_hold=tmp.clone();}
{let tmp=k578_compare(env,vec![v_t.clone(),v_candidates.clone(),v_left.clone(),v_right.clone(),v_words.clone().method("get",vec![v_t.clone().field("raw"),dict(vec![])]),v_hold.clone()]);v_d=tmp.clone();}
{let tmp=dict(vec![(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("key"),v_t.clone().field("key")),(ds("base_ids"),v_s.clone().at(ds("ids"))),(ds("protected"),v_hold.clone()),(D::Nil,v_d.clone())]);v_trace.clone().put(builtin("str",vec![v_i.clone()]),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i579 L22
#[inline(never)]
pub(super) fn i579_inspect(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_prior=args[2].clone();
let mut v_alt=D::Nil;
let mut v_d=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_proposals=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_v=D::Nil;
let mut v_words=D::Nil;
assert!((v_prior.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i579 L24",ds("P578 kabul kapsamı").txt());
{let tmp=dict(vec![]);v_proposals=tmp.clone();}
for row in v_prior.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=v_base.clone().at(builtin("int",vec![v_j.clone()]));v_s=tmp.clone();}
assert!(((seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("chosen")),v_s.clone().at(ds("ids"))]).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("start")),v_v.clone().at(ds("end")),v_v.clone().at(ds("key")),v_v.clone().at(ds("base_ids"))])))&&(({let mut buf=Vec::new();for item in v_v.clone().at(ds("choices")).iter(){let v_c=item;buf.push(v_c.clone().at(ds("key")));}seq(buf)}).ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))),"{} {}","i579 L29",v_j.clone().plus(ds(" P578 aday hizası")).txt());
if (ds("genis").cmp_to("In",&v_v.clone().at(ds("arms")))){
{let tmp=({let mut buf=Vec::new();for item in v_v.clone().at(ds("choices")).iter(){let v_c=item;if !((v_c.clone().at(ds("key")).cmp_to("Eq",&v_v.clone().at(ds("alt"))))){continue;}buf.push(v_c.clone());}seq(buf)});v_alt=tmp.clone();}
assert!(((builtin("len",vec![v_alt.clone()]).cmp_to("Eq",&di(1)))&&(v_alt.clone().at(di(0)).at(ds("paths")).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("ids"))])))&&!((v_v.clone().at(ds("protected"))).yes())&&(v_v.clone().at(ds("ids"))).yes()&&(v_v.clone().at(ds("ids")).cmp_to("NotEq",&v_s.clone().at(ds("ids"))))),"{} {}","i579 L34",v_j.clone().plus(ds(" tek fiziksel yol")).txt());
{let tmp=v_v.clone();v_proposals.clone().put(v_j.clone(),tmp.clone());}
}
}}
if !((v_proposals.clone()).yes()){
return dict(vec![]);
}
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
{let tmp=seq(vec![]);v_words=tmp.clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i579 L42",ds("P21 metin sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
v_words.clone().method("append",vec![(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],false)}else{env.word(vec![v_raw.clone()],false)})]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_proposals.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=v_units.clone().at(v_i.clone());v_u=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(({let mut buf=Vec::new();for item in i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]).iter(){let v_n=item;buf.push(v_words.clone().at(v_n.clone()));}seq(buf)}));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_right=parts[1].clone();}
{let tmp=k579_decide(env,vec![v_v.clone().at(ds("key")),v_v.clone().at(ds("alt")),v_left.clone(),v_right.clone(),v_text.clone().cut(D::Nil,v_u.clone().field("start")),v_text.clone().cut(v_u.clone().field("end"),D::Nil)]);v_d=tmp.clone();}
assert!((builtin("set",vec![v_d.clone().at(ds("arms"))]).cmp_to("LtE",&builtin("set",vec![seq(vec![ds("baglam"),ds("soru")])]))),"{} {}","i579 L51",v_j.clone().plus(ds(" P579 kol kimliği")).txt());
{let tmp=dict(vec![(D::Nil,v_d.clone()),(ds("start"),v_u.clone().field("start")),(ds("end"),v_u.clone().field("end")),(ds("key"),v_v.clone().at(ds("key"))),(ds("alt"),v_v.clone().at(ds("alt"))),(ds("ids"),v_v.clone().at(ds("ids"))),(ds("arms"),seq({let mut flat=Vec::new();flat.push(ds("genis"));flat.extend(v_d.clone().at(ds("arms")).iter());flat})),(ds("prior_reason"),v_v.clone().at(ds("why"))),(ds("left"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})),(ds("right"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)}))]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i579 L17
#[inline(never)]
pub(super) fn i579_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
return dict(vec![(ds("ek"),v_base.clone()),(ds("genis"),i574_project(env,vec![v_base.clone(),v_trace.clone(),ds("genis")])),(D::Nil,({let mut buf=Vec::new();for item in seq(vec![ds("baglam"),ds("soru")]).iter(){let v_k=item;buf.push((v_k.clone(),i574_project(env,vec![v_base.clone(),v_trace.clone(),v_k.clone()])));}dict(buf)}))]);
D::Nil }

// i580 L35
#[inline(never)]
pub(super) fn i580_inspect(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_pool=args[2].clone();
let mut v_best=D::Nil;
let mut v_choices=D::Nil;
let mut v_current=D::Nil;
let mut v_d=D::Nil;
let mut v_grades=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_pending=D::Nil;
let mut v_q=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_stable=D::Nil;
let mut v_t=D::Nil;
let mut v_top=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_v=D::Nil;
let mut v_words=D::Nil;
assert!((v_pool.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i580 L36",ds("P579 kabul kapsamı").txt());
{let tmp=dict(vec![]);v_pending=tmp.clone();}
for row in v_pool.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=v_base.clone().at(builtin("int",vec![v_j.clone()]));v_s=tmp.clone();}
assert!(((seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("start")),v_v.clone().at(ds("end"))])))&&(({let mut buf=Vec::new();for item in v_v.clone().at(ds("choices")).iter(){let v_x=item;buf.push(v_x.clone().at(ds("key")));}seq(buf)}).ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))),"{} {}","i580 L40",v_j.clone().plus(ds(" aday sınırı")).txt());
if ((seq(vec![v_v.clone().at(ds("grade")),v_v.clone().at(ds("tied")),v_v.clone().at(ds("base_grade"))]).cmp_to("NotEq",&seq(vec![di(1),di(1),di(0)])))||(v_v.clone().at(ds("protected"))).yes()){
continue;
}
assert!((!((v_v.clone().at(ds("arms"))).yes())&&(seq(vec![v_s.clone().at(ds("chosen")),v_s.clone().at(ds("ids"))]).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("key")),v_v.clone().at(ds("base_ids"))])))),"{} {}","i580 L44",v_j.clone().plus(ds(" zayıf aday tabanı")).txt());
{let tmp=v_v.clone();v_pending.clone().put(v_j.clone(),tmp.clone());}
}}
if !((v_pending.clone()).yes()){
return dict(vec![]);
}
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
{let tmp=seq(vec![]);v_words=tmp.clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i580 L52",ds("P21 metin sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
v_words.clone().method("append",vec![(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],false)}else{env.word(vec![v_raw.clone()],false)})]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_pending.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_units.clone().at(v_i.clone()),v_words.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_t=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(({let mut buf=Vec::new();for item in i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]).iter(){let v_n=item;buf.push(v_words.clone().at(v_n.clone()));}seq(buf)}));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_right=parts[1].clone();}
if (db(({let mut found=false;'search:loop{for item in seq(vec![v_left.clone(),v_right.clone()]).iter(){let v_side=item;if ((v_side.clone()).yes()&&(v_side.clone().at(di(0)).field("form").cmp_to("Eq",&v_t.clone().field("form"))))==true{found=true;break 'search;}}break;}found}))).yes(){
continue;
}
{let tmp=v_v.clone().at(ds("choices"));v_choices=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_c=item;if !((v_c.clone().at(ds("grade")).cmp_to("Eq",&di(1)))){continue;}buf.push(v_c.clone());}seq(buf)});v_top=tmp.clone();}
assert!(((builtin("len",vec![v_top.clone()]).cmp_to("Eq",&di(1)))&&(builtin("max",vec![({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_c=item;buf.push(v_c.clone().at(ds("grade")));}seq(buf)})]).cmp_to("Eq",&di(1)))&&(v_top.clone().at(di(0)).at(ds("key")).cmp_to("NotEq",&v_t.clone().field("key")))),"{} {}","i580 L64",v_j.clone().plus(ds(" kayıtlı tek lider")).txt());
{let tmp=v_top.clone().at(di(0));v_best=tmp.clone();}
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_x=item;if !((v_x.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))){continue;}buf.push(v_x.clone());}seq(buf)})]);v_current=tmp.clone();}
assert!((v_base.clone().at(v_i.clone()).at(ds("ids")).cmp_to("In",&v_current.clone().at(ds("paths")))),"{} {}","i580 L68",v_j.clone().plus(ds(" taban fiziksel yol")).txt());
{let tmp=env.word(vec![v_t.clone().field("raw"),v_best.clone().at(ds("key")),v_t.clone().field("keys")],false);v_q=tmp.clone();}
{let tmp=k580_decision(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone(),v_text.clone().cut(D::Nil,v_u.clone().field("start")),v_text.clone().cut(v_u.clone().field("end"),D::Nil),v_best.clone().at(ds("paths")),v_current.clone().at(ds("paths"))]);v_d=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_t.clone().field("keys").iter(){let v_k=item;buf.push((v_k.clone(),k578_evidence(env,vec![v_t.clone(),v_k.clone(),v_left.clone(),v_right.clone()]).at(di(0))));}dict(buf)});v_grades=tmp.clone();}
{let tmp=({let lhs=db((v_grades.clone().at(v_q.clone().field("key")).cmp_to("Eq",&di(1))));if !lhs.yes(){lhs}else{db(({let mut found=true;'search:loop{for item in v_grades.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_k=parts[0].clone();let v_value=parts[1].clone();if !((v_k.clone().cmp_to("NotEq",&v_q.clone().field("key")))){continue;}if (v_value.clone().cmp_to("Eq",&di(0)))==false{found=false;break 'search;}}break;}found}))}});v_stable=tmp.clone();}
if !((v_stable.clone()).yes()){
v_d.clone().extend_by(vec![(ds("arms"),seq(vec![])),(ds("mode"),ds("sıralama değişti"))]);
}
assert!((!((v_d.clone().at(ds("arms"))).yes())||((v_stable.clone()).yes()&&(v_d.clone().at(ds("ids"))).yes()&&!((v_d.clone().at(ds("same_ids"))).yes())&&(v_d.clone().at(ds("ids")).cmp_to("NotEq",&v_base.clone().at(v_i.clone()).at(ds("ids")))))),"{} {}","i580 L76",v_j.clone().plus(ds(" fiziksel ayrım")).txt());
{let tmp=dict(vec![(D::Nil,v_d.clone()),(ds("start"),v_u.clone().field("start")),(ds("end"),v_u.clone().field("end")),(ds("key"),v_t.clone().field("key")),(ds("alt"),v_q.clone().field("key")),(ds("stable"),v_stable.clone()),(ds("previous"),v_best.clone().at(ds("reason"))),(ds("left"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})),(ds("right"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)}))]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i580 L25
#[inline(never)]
pub(super) fn i580_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
return dict(vec![(ds("baglam"),v_base.clone()),(D::Nil,({let mut buf=Vec::new();for item in seq(vec![ds("dar"),ds("genis")]).iter(){let v_k=item;buf.push((v_k.clone(),i574_project(env,vec![v_base.clone(),v_trace.clone(),v_k.clone()])));}dict(buf)}))]);
D::Nil }

// i581 L34
#[inline(never)]
pub(super) fn i581_inspect(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_trace=args[2].clone();
let mut v_alt=D::Nil;
let mut v_complete=D::Nil;
let mut v_d=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_narrow=D::Nil;
let mut v_out=D::Nil;
let mut v_proposals=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_t=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_words=D::Nil;
let mut v_x=D::Nil;
{let tmp=({let mut buf=Vec::new();for item in v_trace.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_x=parts[1].clone();if !((v_x.clone().at(ds("arms"))).yes()){continue;}buf.push((v_j.clone(),v_x.clone()));}dict(buf)});v_proposals=tmp.clone();}
if !((v_proposals.clone()).yes()){
return dict(vec![]);
}
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
{let tmp=seq(vec![]);v_words=tmp.clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i581 L41",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
v_words.clone().method("append",vec![(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],false)}else{env.word(vec![v_raw.clone()],false)})]);
}}
{let tmp=dict(vec![]);v_out=tmp.clone();}
for row in v_proposals.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_x=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_t=parts[0].clone();v_s=parts[1].clone();}
assert!(((v_x.clone().at(ds("mode")).cmp_to("Eq",&ds("öneri")))&&(v_x.clone().at(ds("stable"))).yes()&&!((v_x.clone().at(ds("same_ids"))).yes())&&(v_x.clone().at(ds("ids"))).yes()&&(v_x.clone().at(ds("arms")).cmp_to("In",&seq(vec![seq(vec![ds("dar"),ds("genis")]),seq(vec![ds("genis")])])))&&(v_x.clone().at(ds("ids")).cmp_to("NotEq",&v_s.clone().at(ds("ids"))))&&(seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_t.clone().field("key")]).cmp_to("Eq",&seq(vec![v_x.clone().at(ds("start")),v_x.clone().at(ds("end")),v_x.clone().at(ds("key"))])))&&(v_x.clone().at(ds("alt")).cmp_to("In",&v_t.clone().field("keys")))&&(v_x.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))),"{} {}","i581 L48",v_j.clone().plus(ds(" P580 aday kimliği")).txt());
{let tmp=env.word(vec![v_t.clone().field("raw"),v_x.clone().at(ds("alt")),v_t.clone().field("keys")],false);v_alt=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(({let mut buf=Vec::new();for item in i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]).iter(){let v_n=item;buf.push(v_words.clone().at(v_n.clone()));}seq(buf)}));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_right=parts[1].clone();}
assert!(((({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)}).cmp_to("Eq",&v_x.clone().at(ds("left"))))&&(({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)}).cmp_to("Eq",&v_x.clone().at(ds("right"))))),"{} {}","i581 L54",v_j.clone().plus(ds(" P580 bağlamı")).txt());
{let tmp=({let lhs=db((builtin("len",vec![v_right.clone()]).cmp_to("Lt",&di(7))));if lhs.yes(){lhs}else{db((v_right.clone().at(di(-di(1).num())).field("raw").cmp_to("In",&unique(vec![ds("."),ds("!"),ds("?"),ds("…")]))))}});v_complete=tmp.clone();}
{let tmp=db((ds("dar").cmp_to("In",&v_x.clone().at(ds("arms")))));v_narrow=tmp.clone();}
{let tmp=k581_decide(env,vec![v_t.clone(),v_alt.clone(),v_left.clone(),v_right.clone(),v_narrow.clone(),v_complete.clone()]);v_d=tmp.clone();}
assert!(((!((v_d.clone().at(ds("arms"))).yes())||(v_narrow.clone()).yes())&&(builtin("set",vec![v_d.clone().at(ds("arms"))]).cmp_to("LtE",&builtin("set",vec![seq(vec![ds("ertele"),ds("kosul")])])))),"{} {}","i581 L59",v_j.clone().plus(ds(" dar kol sınırı")).txt());
{let tmp=dict(vec![(D::Nil,v_d.clone()),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("key"),v_t.clone().field("key")),(ds("alt"),v_alt.clone().field("key")),(ds("ids"),v_x.clone().at(ds("ids"))),(ds("narrow"),v_narrow.clone()),(ds("right_keys"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_w=item;buf.push(v_w.clone().field("key"));}seq(buf)}))]);v_out.clone().put(v_j.clone(),tmp.clone());}
}}
return v_out.clone();
D::Nil }

// i581 L24
#[inline(never)]
pub(super) fn i581_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_prior=args[0].clone();
let mut v_trace=args[1].clone();
return dict(vec![(D::Nil,v_prior.clone()),(D::Nil,({let mut buf=Vec::new();for item in seq(vec![ds("ertele"),ds("kosul")]).iter(){let v_k=item;buf.push((v_k.clone(),i574_project(env,vec![v_prior.clone().at(ds("baglam")),v_trace.clone(),v_k.clone()])));}dict(buf)}))]);
D::Nil }

// i582 L35
#[inline(never)]
pub(super) fn i582_inspect(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_pool=args[2].clone();
let mut v_best=D::Nil;
let mut v_d=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_lock=D::Nil;
let mut v_pending=D::Nil;
let mut v_ranked=D::Nil;
let mut v_raw=D::Nil;
let mut v_repeated=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_t=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_v=D::Nil;
let mut v_words=D::Nil;
assert!((v_pool.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i582 L36",ds("P581 kabul birimleri").txt());
{let tmp=dict(vec![]);v_pending=tmp.clone();}
for row in v_pool.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=v_base.clone().at(builtin("int",vec![v_j.clone()]));v_s=tmp.clone();}
assert!(((seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("start")),v_v.clone().at(ds("end"))])))&&(({let mut buf=Vec::new();for item in v_v.clone().at(ds("choices")).iter(){let v_x=item;buf.push(v_x.clone().at(ds("key")));}seq(buf)}).ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))),"{} {}","i582 L40",v_j.clone().plus(ds(" aday ve aralık")).txt());
if (v_v.clone().at(ds("tied")).cmp_to("Lt",&di(2))){
continue;
}
assert!((!((v_v.clone().at(ds("arms"))).yes())&&(seq(vec![v_s.clone().at(ds("chosen")),v_s.clone().at(ds("ids"))]).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("key")),v_v.clone().at(ds("base_ids"))])))),"{} {}","i582 L44",v_j.clone().plus(ds(" eşitlik tabanı")).txt());
{let tmp=v_v.clone();v_pending.clone().put(v_j.clone(),tmp.clone());}
}}
if !((v_pending.clone()).yes()){
return dict(vec![]);
}
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
{let tmp=seq(vec![]);v_words=tmp.clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i582 L52",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
v_words.clone().method("append",vec![(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],false)}else{env.word(vec![v_raw.clone()],false)})]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_pending.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=v_words.clone().at(v_i.clone());v_t=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(({let mut buf=Vec::new();for item in i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]).iter(){let v_n=item;buf.push(v_words.clone().at(v_n.clone()));}seq(buf)}));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_right=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_v.clone().at(ds("choices")).iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone()));}dict(buf)});v_ranked=tmp.clone();}
assert!(((builtin("len",vec![v_ranked.clone()]).cmp_to("Eq",&builtin("len",vec![v_t.clone().field("keys")])))&&(v_v.clone().at(ds("base_ids")).cmp_to("In",&v_ranked.clone().at(v_t.clone().field("key")).at(ds("paths"))))),"{} {}","i582 L61",v_j.clone().plus(ds(" P581 fiziksel yol")).txt());
{let tmp=db(({let mut found=false;'search:loop{for item in seq(vec![v_left.clone(),v_right.clone()]).iter(){let v_side=item;if ((v_side.clone()).yes()&&(v_side.clone().at(di(0)).field("form").cmp_to("Eq",&v_t.clone().field("form"))))==true{found=true;break 'search;}}break;}found}));v_repeated=tmp.clone();}
{let tmp=(if (v_v.clone().at(ds("protected"))).yes(){ds("önceki ek seçim sabit")}else{(if (v_repeated.clone()).yes(){ds("bitişik ikileme ayrı kontrol")}else{ds("")})});v_lock=tmp.clone();}
assert!((v_v.clone().at(ds("why")).cmp_to("Eq",&({let lhs=v_lock.clone();if lhs.yes(){lhs}else{ds("eşit kanıt")}}))),"{} {}","i582 L64",v_j.clone().plus(ds(" P578 tekrar ve önceki seçim")).txt());
{let tmp=k582_decide(env,vec![v_t.clone(),v_v.clone().at(ds("choices")),v_left.clone(),v_right.clone(),v_lock.clone()]);v_d=tmp.clone();}
assert!(((v_d.clone().at(ds("tied")).cmp_to("Eq",&v_v.clone().at(ds("tied"))))&&(v_d.clone().at(ds("level")).cmp_to("Eq",&v_v.clone().at(ds("grade"))))),"{} {}","i582 L66",v_j.clone().plus(ds(" P578 eşitliği")).txt());
if (v_d.clone().at(ds("arms"))).yes(){
{let tmp=v_ranked.clone().at(v_d.clone().at(ds("alt")));v_best=tmp.clone();}
assert!(((v_best.clone().at(ds("grade")).cmp_to("Eq",&v_v.clone().at(ds("grade"))))&&(v_best.clone().at(ds("paths")).cmp_to("Eq",&seq(vec![v_d.clone().at(ds("ids"))])))&&(v_d.clone().at(ds("stable"))).yes()&&(v_d.clone().at(ds("ids")).cmp_to("NotIn",&v_ranked.clone().at(v_t.clone().field("key")).at(ds("paths"))))&&(v_d.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))),"{} {}","i582 L69",v_j.clone().plus(ds(" seçim sınırı")).txt());
}
{let tmp=dict(vec![(D::Nil,v_d.clone()),(ds("start"),v_v.clone().at(ds("start"))),(ds("end"),v_v.clone().at(ds("end"))),(ds("key"),v_t.clone().field("key")),(ds("left"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})),(ds("right"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)}))]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i582 L25
#[inline(never)]
pub(super) fn i582_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
return dict(vec![(ds("kosul"),v_base.clone()),(D::Nil,({let mut buf=Vec::new();for item in seq(vec![ds("dar"),ds("genis")]).iter(){let v_k=item;buf.push((v_k.clone(),i574_project(env,vec![v_base.clone(),v_trace.clone(),v_k.clone()])));}dict(buf)}))]);
D::Nil }

// i583 L34
#[inline(never)]
pub(super) fn i583_inspect(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_prior=args[1].clone();
let mut v_saved=args[2].clone();
let mut v_base=D::Nil;
let mut v_d=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_out=D::Nil;
let mut v_pending=D::Nil;
let mut v_q=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_scores=D::Nil;
let mut v_t=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_w=D::Nil;
let mut v_words=D::Nil;
let mut v_x=D::Nil;
{let tmp=({let mut buf=Vec::new();for item in v_saved.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_d=parts[1].clone();if !((v_d.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![ds("genis")])))){continue;}buf.push((v_j.clone(),v_d.clone()));}dict(buf)});v_pending=tmp.clone();}
if !((v_pending.clone()).yes()){
return dict(vec![]);
}
{let tmp=v_prior.clone().at(ds("dar"));v_base=tmp.clone();}
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
{let tmp=seq(vec![]);v_words=tmp.clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i583 L42",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
v_words.clone().method("append",vec![(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],false)}else{env.word(vec![v_raw.clone()],false)})]);
}}
{let tmp=dict(vec![]);v_out=tmp.clone();}
for row in v_pending.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_x=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone()),v_prior.clone().at(ds("genis")).at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_t=parts[0].clone();v_s=parts[1].clone();v_w=parts[2].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_x.clone().at(ds("scores")).iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone()));}dict(buf)});v_scores=tmp.clone();}
assert!(((v_x.clone().at(ds("mode")).cmp_to("Eq",&ds("öneri")))&&(v_x.clone().at(ds("stable"))).yes()&&!((v_x.clone().at(ds("lock"))).yes())&&(v_x.clone().at(ds("ids"))).yes()&&(seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_t.clone().field("key")]).cmp_to("Eq",&seq(vec![v_x.clone().at(ds("start")),v_x.clone().at(ds("end")),v_x.clone().at(ds("key"))])))&&(seq(vec![v_w.clone().at(ds("chosen")),v_w.clone().at(ds("ids"))]).cmp_to("Eq",&seq(vec![v_x.clone().at(ds("alt")),v_x.clone().at(ds("ids"))])))&&(v_s.clone().at(ds("ids")).cmp_to("NotEq",&v_w.clone().at(ds("ids"))))&&(v_x.clone().at(ds("alt")).cmp_to("In",&v_t.clone().field("keys")))&&(v_x.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))&&(v_scores.clone().at(v_x.clone().at(ds("alt"))).at(ds("paths")).cmp_to("Eq",&seq(vec![v_w.clone().at(ds("ids"))])))),"{} {}","i583 L50",v_j.clone().plus(ds(" P582 fiziksel alternatif")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(({let mut buf=Vec::new();for item in i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]).iter(){let v_n=item;buf.push(v_words.clone().at(v_n.clone()));}seq(buf)}));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_right=parts[1].clone();}
assert!(((({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_v=item;buf.push(v_v.clone().field("raw"));}seq(buf)}).cmp_to("Eq",&v_x.clone().at(ds("left"))))&&(({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_v=item;buf.push(v_v.clone().field("raw"));}seq(buf)}).cmp_to("Eq",&v_x.clone().at(ds("right"))))),"{} {}","i583 L56",v_j.clone().plus(ds(" P582 bağlamı")).txt());
{let tmp=env.word(vec![v_t.clone().field("raw"),v_x.clone().at(ds("alt")),v_t.clone().field("keys")],false);v_q=tmp.clone();}
{let tmp=k583_decide(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone()]);v_d=tmp.clone();}
assert!((builtin("set",vec![v_d.clone().at(ds("arms"))]).cmp_to("LtE",&builtin("set",vec![seq(vec![ds("ertele"),ds("baglam")])]))),"{} {}","i583 L59",v_j.clone().plus(ds(" kol")).txt());
{let tmp=dict(vec![(D::Nil,v_d.clone()),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("key"),v_t.clone().field("key")),(ds("alt"),v_q.clone().field("key")),(ds("ids"),v_w.clone().at(ds("ids"))),(ds("left_keys"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_v=item;buf.push(v_v.clone().field("key"));}seq(buf)})),(ds("right_keys"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_v=item;buf.push(v_v.clone().field("key"));}seq(buf)}))]);v_out.clone().put(v_j.clone(),tmp.clone());}
}}
return v_out.clone();
D::Nil }

// i583 L24
#[inline(never)]
pub(super) fn i583_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_prior=args[0].clone();
let mut v_trace=args[1].clone();
return dict(vec![(D::Nil,v_prior.clone()),(D::Nil,({let mut buf=Vec::new();for item in seq(vec![ds("ertele"),ds("baglam")]).iter(){let v_k=item;buf.push((v_k.clone(),i574_project(env,vec![v_prior.clone().at(ds("dar")),v_trace.clone(),v_k.clone()])));}dict(buf)}))]);
D::Nil }

// i584 L35
#[inline(never)]
pub(super) fn i584_inspect(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_ties=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_L=D::Nil;
let mut v_R=D::Nil;
let mut v_beyond=D::Nil;
let mut v_choices=D::Nil;
let mut v_d=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_p=D::Nil;
let mut v_parallel=D::Nil;
let mut v_pending=D::Nil;
let mut v_ranked=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_t=D::Nil;
let mut v_top=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_words=D::Nil;
let mut v_x=D::Nil;
{let tmp=({let mut buf=Vec::new();for item in v_ties.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_x=parts[1].clone();if !((v_x.clone().at(ds("tied")).cmp_to("Eq",&di(2)))){continue;}buf.push((v_j.clone(),v_x.clone()));}dict(buf)});v_pending=tmp.clone();}
if !((v_pending.clone()).yes()){
return dict(vec![]);
}
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
{let tmp=seq(vec![]);v_words=tmp.clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i584 L42",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
v_words.clone().method("append",vec![(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],false)}else{env.word(vec![v_raw.clone()],false)})]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_pending.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_x=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone()),v_pool.clone().at(v_j.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_t=parts[0].clone();v_s=parts[1].clone();v_p=parts[2].clone();}
{let tmp=v_p.clone().at(ds("choices"));v_choices=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone()));}dict(buf)});v_ranked=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_x.clone().at(ds("scores")).iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)});v_top=tmp.clone();}
assert!(((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))&&(v_ranked.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_ranked.clone().at(v_t.clone().field("key")).at(ds("paths"))))&&(seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_x.clone().at(ds("start")),v_x.clone().at(ds("end"))]))&&seq(vec![v_x.clone().at(ds("start")),v_x.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_p.clone().at(ds("start")),v_p.clone().at(ds("end"))])))&&(v_x.clone().at(ds("level")).cmp_to("Eq",&v_p.clone().at(ds("grade"))))&&(builtin("len",vec![v_top.clone()]).cmp_to("Eq",&builtin("len",vec![v_x.clone().at(ds("scores"))]))&&builtin("len",vec![v_x.clone().at(ds("scores"))]).cmp_to("Eq",&v_p.clone().at(ds("tied")))&&v_p.clone().at(ds("tied")).cmp_to("Eq",&di(2)))&&(v_top.clone().cmp_to("Eq",&({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_z=item;if !((v_z.clone().at(ds("grade")).cmp_to("Eq",&v_p.clone().at(ds("grade"))))){continue;}buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)})))),"{} {}","i584 L52",v_j.clone().plus(ds(" P578 yolları ve P582 liderleri")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_L=parts[0].clone();v_R=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![v_L.clone(),v_R.clone()]).iter(){let v_side=item;buf.push(({let mut buf=Vec::new();for item in v_side.clone().iter(){let v_n=item;buf.push(v_words.clone().at(v_n.clone()));}seq(buf)}));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_right=parts[1].clone();}
assert!(((({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_v=item;buf.push(v_v.clone().field("raw"));}seq(buf)}).cmp_to("Eq",&v_x.clone().at(ds("left"))))&&(({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_v=item;buf.push(v_v.clone().field("raw"));}seq(buf)}).cmp_to("Eq",&v_x.clone().at(ds("right"))))),"{} {}","i584 L59",v_j.clone().plus(ds(" P582 bağlamı")).txt());
{let tmp=(if ((builtin("len",vec![v_L.clone()]).cmp_to("GtE",&di(2)))&&(v_left.clone().at(di(1)).field("raw").cmp_to("Eq",&ds(",")))){i576_context(env,vec![v_units.clone(),v_words.clone(),v_L.clone().at(di(1)),di(-di(1).num())])}else{seq(vec![])});v_beyond=tmp.clone();}
{let tmp=builtin("bool",vec![({let lhs=v_beyond.clone();if !lhs.yes(){lhs}else{({let lhs=v_words.clone().at(v_beyond.clone().at(di(0))).method("has",vec![ds("POSS_2_SING")]);if !lhs.yes(){lhs}else{v_words.clone().at(v_beyond.clone().at(di(0))).method("has",vec![ds("CASE_DAT")])}})}})]);v_parallel=tmp.clone();}
{let tmp=k584_decide(env,vec![v_t.clone(),v_x.clone(),v_choices.clone(),v_left.clone(),v_right.clone(),v_text.clone().cut(D::Nil,v_s.clone().at(ds("start"))),v_parallel.clone()]);v_d=tmp.clone();}
assert!((v_d.clone().at(ds("arms")).cmp_to("In",&seq(vec![seq(vec![]),seq(vec![ds("genis")]),builtin("list",vec![seq(vec![ds("dar"),ds("genis")])])]))),"{} {}","i584 L63",v_j.clone().plus(ds(" kol kapsamı")).txt());
if (v_d.clone().at(ds("arms"))).yes(){
assert!((!((v_d.clone().at(ds("hold"))).yes())&&(v_x.clone().at(ds("stable"))).yes()&&(v_x.clone().at(ds("mode")).cmp_to("Eq",&ds("erteleme")))&&!((v_x.clone().at(ds("lock"))).yes())&&(v_top.clone().at(v_d.clone().at(ds("alt"))).cmp_to("Eq",&seq(vec![v_d.clone().at(ds("ids"))])))&&(v_d.clone().at(ds("ids")).cmp_to("NotIn",&v_ranked.clone().at(v_t.clone().field("key")).at(ds("paths"))))&&(v_d.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))),"{} {}","i584 L65",v_j.clone().plus(ds(" fiziksel seçim sınırı")).txt());
}
{let tmp=dict(vec![(D::Nil,v_d.clone()),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("key"),v_t.clone().field("key")),(ds("left"),v_x.clone().at(ds("left"))),(ds("right"),v_x.clone().at(ds("right"))),(ds("parallel"),v_parallel.clone()),(ds("left_keys"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_v=item;buf.push(v_v.clone().field("key"));}seq(buf)})),(ds("right_keys"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_v=item;buf.push(v_v.clone().field("key"));}seq(buf)}))]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i584 L25
#[inline(never)]
pub(super) fn i584_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
return dict(vec![(ds("baglam"),v_base.clone()),(D::Nil,({let mut buf=Vec::new();for item in seq(vec![ds("dar"),ds("genis")]).iter(){let v_k=item;buf.push((v_k.clone(),i574_project(env,vec![v_base.clone(),v_trace.clone(),v_k.clone()])));}dict(buf)}))]);
D::Nil }

// i585 L35
#[inline(never)]
pub(super) fn i585_inspect(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_ties=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_prior=args[4].clone();
let mut v_L=D::Nil;
let mut v_R=D::Nil;
let mut v_choices=D::Nil;
let mut v_d=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_p=D::Nil;
let mut v_ranked=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_t=D::Nil;
let mut v_top=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_words=D::Nil;
let mut v_x=D::Nil;
if !((v_ties.clone()).yes()){
return dict(vec![]);
}
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
{let tmp=seq(vec![]);v_words=tmp.clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i585 L41",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
v_words.clone().method("append",vec![(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],false)}else{env.word(vec![v_raw.clone()],false)})]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_ties.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_x=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone()),v_pool.clone().at(v_j.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_t=parts[0].clone();v_s=parts[1].clone();v_p=parts[2].clone();}
{let tmp=v_p.clone().at(ds("choices"));v_choices=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone()));}dict(buf)});v_ranked=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_x.clone().at(ds("scores")).iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)});v_top=tmp.clone();}
assert!(((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))&&(v_ranked.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_ranked.clone().at(v_t.clone().field("key")).at(ds("paths"))))&&(seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_x.clone().at(ds("start")),v_x.clone().at(ds("end"))]))&&seq(vec![v_x.clone().at(ds("start")),v_x.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_p.clone().at(ds("start")),v_p.clone().at(ds("end"))])))&&(v_x.clone().at(ds("level")).cmp_to("Eq",&v_p.clone().at(ds("grade"))))&&(builtin("len",vec![v_top.clone()]).cmp_to("Eq",&builtin("len",vec![v_x.clone().at(ds("scores"))]))&&builtin("len",vec![v_x.clone().at(ds("scores"))]).cmp_to("Eq",&v_p.clone().at(ds("tied")))&&v_p.clone().at(ds("tied")).cmp_to("Eq",&v_x.clone().at(ds("tied")))&&v_x.clone().at(ds("tied")).cmp_to("GtE",&di(2)))&&(v_top.clone().cmp_to("Eq",&({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_z=item;if !((v_z.clone().at(ds("grade")).cmp_to("Eq",&v_p.clone().at(ds("grade"))))){continue;}buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)})))),"{} {}","i585 L51",v_j.clone().plus(ds(" P578 yolları ve P582 liderleri")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_L=parts[0].clone();v_R=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![v_L.clone(),v_R.clone()]).iter(){let v_side=item;buf.push(({let mut buf=Vec::new();for item in v_side.clone().iter(){let v_n=item;buf.push(v_words.clone().at(v_n.clone()));}seq(buf)}));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_right=parts[1].clone();}
assert!(((({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_v=item;buf.push(v_v.clone().field("raw"));}seq(buf)}).cmp_to("Eq",&v_x.clone().at(ds("left"))))&&(({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_v=item;buf.push(v_v.clone().field("raw"));}seq(buf)}).cmp_to("Eq",&v_x.clone().at(ds("right"))))),"{} {}","i585 L58",v_j.clone().plus(ds(" P582 bağlamı")).txt());
{let tmp=k585_decide(env,vec![v_t.clone(),v_x.clone(),v_choices.clone(),v_left.clone(),v_right.clone(),v_prior.clone().method("get",vec![v_j.clone()])]);v_d=tmp.clone();}
assert!((v_d.clone().at(ds("arms")).cmp_to("In",&seq(vec![seq(vec![]),seq(vec![ds("genis")]),builtin("list",vec![seq(vec![ds("dar"),ds("genis")])])]))),"{} {}","i585 L60",v_j.clone().plus(ds(" kol kapsamı")).txt());
if (v_d.clone().at(ds("arms"))).yes(){
assert!((!((v_d.clone().at(ds("hold"))).yes())&&(v_x.clone().at(ds("stable"))).yes()&&(v_x.clone().at(ds("mode")).cmp_to("Eq",&ds("erteleme")))&&!((v_x.clone().at(ds("lock"))).yes())&&(v_top.clone().at(v_d.clone().at(ds("alt"))).cmp_to("Eq",&seq(vec![v_d.clone().at(ds("ids"))])))&&(v_d.clone().at(ds("ids")).cmp_to("NotIn",&v_ranked.clone().at(v_t.clone().field("key")).at(ds("paths"))))&&(v_d.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))),"{} {}","i585 L62",v_j.clone().plus(ds(" fiziksel seçim sınırı")).txt());
}
{let tmp=dict(vec![(D::Nil,v_d.clone()),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("key"),v_t.clone().field("key")),(ds("left"),v_x.clone().at(ds("left"))),(ds("right"),v_x.clone().at(ds("right"))),(ds("left_keys"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_v=item;buf.push(v_v.clone().field("key"));}seq(buf)})),(ds("right_keys"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_v=item;buf.push(v_v.clone().field("key"));}seq(buf)}))]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i585 L25
#[inline(never)]
pub(super) fn i585_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
return dict(vec![(ds("p584"),v_base.clone()),(D::Nil,({let mut buf=Vec::new();for item in seq(vec![ds("dar"),ds("genis")]).iter(){let v_k=item;buf.push((v_k.clone(),i574_project(env,vec![v_base.clone(),v_trace.clone(),v_k.clone()])));}dict(buf)}))]);
D::Nil }

// i586 L37
#[inline(never)]
pub(super) fn i586_inspect(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_prior=args[1].clone();
let mut v_base=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_L=D::Nil;
let mut v_R=D::Nil;
let mut v_adj=D::Nil;
let mut v_b=D::Nil;
let mut v_choices=D::Nil;
let mut v_d=D::Nil;
let mut v_hint=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_neighbor=D::Nil;
let mut v_p=D::Nil;
let mut v_pending=D::Nil;
let mut v_ranked=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_t=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_words=D::Nil;
{let tmp=({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !(((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))&&(v_text.clone().cut(v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))).method("lower",vec![]).cmp_to("Eq",&ds("ne"))))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)});v_pending=tmp.clone();}
if !((v_pending.clone()).yes()){
return dict(vec![]);
}
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
{let tmp=seq(vec![]);v_words=tmp.clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i586 L45",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
v_words.clone().method("append",vec![(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],false)}else{env.word(vec![v_raw.clone()],false)})]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_pending.clone().ordered("num").iter(){v_j=row;{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone()),v_pool.clone().at(v_j.clone()),v_prior.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_t=parts[0].clone();v_s=parts[1].clone();v_p=parts[2].clone();v_b=parts[3].clone();}
{let tmp=v_p.clone().at(ds("choices"));v_choices=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone().at(ds("paths"))));}dict(buf)});v_ranked=tmp.clone();}
assert!(((v_b.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))&&(v_ranked.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys")))&&v_s.clone().at(ds("keys")).cmp_to("Eq",&v_b.clone().at(ds("keys"))))&&(seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_b.clone().at(ds("start")),v_b.clone().at(ds("end"))]))&&seq(vec![v_b.clone().at(ds("start")),v_b.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_p.clone().at(ds("start")),v_p.clone().at(ds("end"))])))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_ranked.clone().at(v_t.clone().field("key"))))&&(v_b.clone().at(ds("ids")).cmp_to("In",&v_ranked.clone().at(v_b.clone().at(ds("chosen")))))),"{} {}","i586 L54",v_j.clone().plus(ds(" eski kararlar ve aday yolları")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_L=parts[0].clone();v_R=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![v_L.clone(),v_R.clone()]).iter(){let v_side=item;buf.push(({let mut buf=Vec::new();for item in v_side.clone().iter(){let v_n=item;buf.push(v_words.clone().at(v_n.clone()));}seq(buf)}));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_right=parts[1].clone();}
{let tmp=(if (v_R.clone()).yes(){v_base.clone().at(v_R.clone().at(di(0)))}else{dict(vec![])});v_neighbor=tmp.clone();}
{let tmp=(if (v_neighbor.clone().method("get",vec![ds("route")]).cmp_to("Eq",&ds("BPE"))){v_neighbor.clone().method("get",vec![ds("chosen")])}else{D::Nil});v_hint=tmp.clone();}
{let tmp=builtin("bool",vec![({let lhs=v_hint.clone();if !lhs.yes(){lhs}else{({let lhs=db((v_hint.clone().cmp_to("In",&({let lhs=v_neighbor.clone().method("get",vec![ds("keys")]);if lhs.yes(){lhs}else{seq(vec![])}}))));if !lhs.yes(){lhs}else{db((env.word(vec![v_right.clone().at(di(0)).field("raw"),v_hint.clone()],false).field("end").cmp_to("Eq",&ds("ADJ"))))}})}})]);v_adj=tmp.clone();}
{let tmp=k586_decide(env,vec![v_t.clone(),env.word(vec![v_t.clone().field("raw"),v_b.clone().at(ds("chosen")),v_t.clone().field("keys")],false),v_choices.clone(),v_left.clone(),v_right.clone(),v_adj.clone()]);v_d=tmp.clone();}
assert!((v_d.clone().at(ds("arms")).cmp_to("In",&seq(vec![seq(vec![]),seq(vec![ds("baglam")]),builtin("list",vec![seq(vec![ds("kalip"),ds("baglam")])])]))),"{} {}","i586 L64",v_j.clone().plus(ds(" kol kapsamı")).txt());
if (v_d.clone().at(ds("arms"))).yes(){
assert!(((v_ranked.clone().at(v_d.clone().at(ds("alt"))).cmp_to("Eq",&seq(vec![v_d.clone().at(ds("ids"))])))&&(v_d.clone().at(ds("ids")).cmp_to("NotIn",&v_ranked.clone().at(v_t.clone().field("key"))))&&(v_d.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))),"{} {}","i586 L66",v_j.clone().plus(ds(" fiziksel seçim")).txt());
if (ds("kalip").cmp_to("In",&v_d.clone().at(ds("arms")))){
assert!((seq(vec![v_d.clone().at(ds("alt")),v_d.clone().at(ds("ids"))]).cmp_to("Eq",&seq(vec![v_b.clone().at(ds("chosen")),v_b.clone().at(ds("ids"))]))),"{} {}","i586 L69",v_j.clone().plus(ds(" geri alınan P584 yolu")).txt());
}
}
{let tmp=dict(vec![(D::Nil,v_d.clone()),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("key"),v_t.clone().field("key")),(ds("old"),v_b.clone().at(ds("chosen"))),(ds("old_ids"),v_b.clone().at(ds("ids"))),(ds("left"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_x=item;buf.push(v_x.clone().field("raw"));}seq(buf)})),(ds("right"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_x=item;buf.push(v_x.clone().field("raw"));}seq(buf)})),(ds("left_keys"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_x=item;buf.push(v_x.clone().field("key"));}seq(buf)})),(ds("right_keys"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_x=item;buf.push(v_x.clone().field("key"));}seq(buf)})),(ds("candidates"),v_ranked.clone())]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i586 L26
#[inline(never)]
pub(super) fn i586_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
return dict(vec![(ds("p585"),v_base.clone()),(D::Nil,({let mut buf=Vec::new();for item in seq(vec![ds("kalip"),ds("baglam")]).iter(){let v_k=item;buf.push((v_k.clone(),i574_project(env,vec![v_base.clone(),v_trace.clone(),v_k.clone()])));}dict(buf)}))]);
D::Nil }

// i587 L40
#[inline(never)]
pub(super) fn i587_inspect(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_pool=args[2].clone();
let mut v_L=D::Nil;
let mut v_R=D::Nil;
let mut v_arm=D::Nil;
let mut v_d=D::Nil;
let mut v_extra_l=D::Nil;
let mut v_extra_r=D::Nil;
let mut v_hint=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_p=D::Nil;
let mut v_ranked=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_soft=D::Nil;
let mut v_t=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_v=D::Nil;
let mut v_w=D::Nil;
let mut v_words=D::Nil;
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
{let tmp=seq(vec![seq(vec![]),seq(vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_words=parts[0].clone();v_soft=parts[1].clone();}
assert!((v_pool.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i587 L43",ds("P578 kabul birimleri").txt());
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i587 L45",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){
{let tmp=env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],false);v_w=tmp.clone();}
{let tmp=v_w.clone();v_hint=tmp.clone();}
}else{
{let tmp=env.word(vec![v_raw.clone()],false);v_w=tmp.clone();v_hint=tmp.clone();}
if ((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("BPE")))&&(v_s.clone().method("get",vec![ds("chosen")])).yes()&&(v_s.clone().at(ds("chosen")).cmp_to("In",&({let lhs=v_s.clone().method("get",vec![ds("keys")]);if lhs.yes(){lhs}else{seq(vec![])}})))){
{let tmp=env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],false);v_hint=tmp.clone();}
}
}
v_words.clone().method("append",vec![v_w.clone()]);
v_soft.clone().method("append",vec![v_hint.clone()]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_pool.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_p=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_t=parts[0].clone();v_s=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_p.clone().at(ds("choices")).iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone().at(ds("paths"))));}dict(buf)});v_ranked=tmp.clone();}
assert!(((builtin("len",vec![v_ranked.clone()]).cmp_to("Eq",&builtin("len",vec![v_p.clone().at(ds("choices"))])))&&(v_ranked.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))&&(seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_p.clone().at(ds("start")),v_p.clone().at(ds("end"))])))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_ranked.clone().at(v_t.clone().field("key"))))),"{} {}","i587 L61",v_j.clone().plus(ds(" P586 fiziksel seçim ve P578 adayları")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_L=parts[0].clone();v_R=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![v_words.clone(),v_soft.clone()]).iter(){let v_seq=item;for item in seq(vec![v_L.clone(),v_R.clone()]).iter(){let v_side=item;buf.push(({let mut buf=Vec::new();for item in v_side.clone().iter(){let v_n=item;buf.push(v_seq.clone().at(v_n.clone()));}seq(buf)}));}}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_left=parts[0].clone();v_right=parts[1].clone();v_extra_l=parts[2].clone();v_extra_r=parts[3].clone();}
{let tmp=k587_decide(env,vec![v_t.clone(),v_p.clone(),v_left.clone(),v_right.clone(),v_extra_l.clone(),v_extra_r.clone(),db((v_s.clone().method("get",vec![ds("reason")]).cmp_to("Eq",&ds("P574_SHADOW"))))]);v_d=tmp.clone();}
for row in v_d.clone().at(ds("decisions")).method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_arm=parts[0].clone();v_v=parts[1].clone();{
if (v_v.clone().at(ds("arms"))).yes(){
assert!((!((v_d.clone().at(ds("lock"))).yes())&&(v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(v_v.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))&&(v_v.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))&&(v_ranked.clone().at(v_v.clone().at(ds("alt"))).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("ids"))])))&&(v_v.clone().at(ds("ids")).cmp_to("NotIn",&v_ranked.clone().at(v_t.clone().field("key"))))),"{} {}","i587 L69",v_j.clone().plus(ds(" ")).plus(v_arm.clone()).plus(ds(" tekil fiziksel seçim")).txt());
}
}}
{let tmp=dict(vec![(D::Nil,v_d.clone()),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("raw"),v_t.clone().field("raw")),(ds("left"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})),(ds("right"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})),(ds("left_keys"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_w=item;buf.push(v_w.clone().field("key"));}seq(buf)})),(ds("right_keys"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_w=item;buf.push(v_w.clone().field("key"));}seq(buf)})),(ds("hints_left"),({let mut buf=Vec::new();for item in builtin("zip",vec![v_extra_l.clone(),v_left.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_w=parts[0].clone();let v_orig=parts[1].clone();buf.push((if !((v_orig.clone().field("key")).yes()){v_w.clone().field("key")}else{D::Nil}));}seq(buf)})),(ds("hints_right"),({let mut buf=Vec::new();for item in builtin("zip",vec![v_extra_r.clone(),v_right.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_w=parts[0].clone();let v_orig=parts[1].clone();buf.push((if !((v_orig.clone().field("key")).yes()){v_w.clone().field("key")}else{D::Nil}));}seq(buf)}))]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i587 L25
#[inline(never)]
pub(super) fn i587_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_active=D::Nil;
let mut v_k=D::Nil;
let mut v_outputs=D::Nil;
{let tmp=dict(vec![(ds("p586"),v_base.clone())]);v_outputs=tmp.clone();}
for row in seq(vec![ds("yerel"),ds("ipucu")]).iter(){v_k=row;{
{let tmp=({let mut buf=Vec::new();for item in v_trace.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_d=parts[1].clone();if !((v_d.clone().at(ds("decisions")).at(v_k.clone()).at(ds("arms"))).yes()){continue;}buf.push((v_j.clone(),v_d.clone().at(ds("decisions")).at(v_k.clone())));}dict(buf)});v_active=tmp.clone();}
{let tmp=i574_project(env,vec![v_base.clone(),v_active.clone(),v_k.clone()]);v_outputs.clone().put(v_k.clone(),tmp.clone());}
}}
return v_outputs.clone();
D::Nil }

// i588 L36
#[inline(never)]
pub(super) fn i588_inspect(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_systems=args[1].clone();
let mut v_archive=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_arm=D::Nil;
let mut v_b=D::Nil;
let mut v_base=D::Nil;
let mut v_d=D::Nil;
let mut v_hl=D::Nil;
let mut v_hr=D::Nil;
let mut v_i=D::Nil;
let mut v_info=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_paths=D::Nil;
let mut v_prior=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_trace=D::Nil;
let mut v_v=D::Nil;
{let tmp=seq(vec![v_systems.clone().at(ds("ipucu")),v_systems.clone().at(ds("p586"))]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_base=parts[0].clone();v_prior=parts[1].clone();}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_archive.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_base.clone().at(v_i.clone()),v_prior.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_s=parts[0].clone();v_b=parts[1].clone();}
{let tmp=v_text.clone().cut(v_s.clone().at(ds("start")),v_s.clone().at(ds("end")));v_raw=tmp.clone();}
assert!(((v_raw.clone().cmp_to("Eq",&v_d.clone().at(ds("raw"))))&&(v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))),"{} {}","i588 L43",v_j.clone().plus(ds(" kabul konumu")).txt());
if (env.word(vec![v_raw.clone()],false).field("form").cmp_to("NotEq",&ds("ile"))){
continue;
}
{let tmp=({let mut buf=Vec::new();for item in v_pool.clone().at(v_j.clone()).at(ds("choices")).iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)});v_paths=tmp.clone();}
assert!(((v_paths.clone().cmp_to("Eq",&({let mut buf=Vec::new();for item in v_d.clone().at(ds("scores")).iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)})))&&(v_paths.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys")))&&v_s.clone().at(ds("keys")).cmp_to("Eq",&v_b.clone().at(ds("keys"))))&&(v_d.clone().at(ds("key")).cmp_to("Eq",&v_b.clone().at(ds("chosen"))))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_paths.clone().at(v_s.clone().at(ds("chosen")))))&&(v_b.clone().at(ds("ids")).cmp_to("In",&v_paths.clone().at(v_b.clone().at(ds("chosen")))))),"{} {}","i588 L47",v_j.clone().plus(ds(" P578, P586 ve P587 adayları")).txt());
{let tmp=i588_neighbors(env,vec![v_d.clone(),ds("left")]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_hl=parts[1].clone();}
{let tmp=i588_neighbors(env,vec![v_d.clone(),ds("right")]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_right=parts[0].clone();v_hr=parts[1].clone();}
{let tmp=k588_decide(env,vec![env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false),env.word(vec![v_raw.clone(),v_b.clone().at(ds("chosen"))],false),v_left.clone(),v_right.clone(),v_hl.clone(),v_hr.clone(),v_paths.clone(),v_b.clone().at(ds("ids")),v_d.clone().at(ds("lock"))]);v_info=tmp.clone();}
for row in v_info.clone().at(ds("decisions")).method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_arm=parts[0].clone();v_v=parts[1].clone();{
if (v_v.clone().at(ds("arms"))).yes(){
assert!(((v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(v_d.clone().at(ds("decisions")).at(ds("ipucu")).at(ds("arms")).cmp_to("Eq",&seq(vec![ds("ipucu")])))&&(seq(vec![v_v.clone().at(ds("alt")),v_v.clone().at(ds("ids"))]).cmp_to("Eq",&seq(vec![v_b.clone().at(ds("chosen")),v_b.clone().at(ds("ids"))])))&&(v_paths.clone().at(v_v.clone().at(ds("alt"))).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("ids"))])))&&(v_v.clone().at(ds("ids")).cmp_to("NotEq",&v_s.clone().at(ds("ids"))))&&!((v_d.clone().at(ds("lock"))).yes())),"{} {}","i588 L55",v_j.clone().plus(ds(" tekil geri dönüş")).txt());
}
}}
{let tmp=dict(vec![(D::Nil,v_info.clone()),(ds("raw"),v_raw.clone()),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("key"),v_s.clone().at(ds("chosen"))),(ds("prior"),v_b.clone().at(ds("chosen"))),(ds("prior_ids"),v_b.clone().at(ds("ids"))),(ds("paths"),v_paths.clone()),(ds("left"),v_d.clone().at(ds("left"))),(ds("right"),v_d.clone().at(ds("right"))),(ds("left_keys"),v_d.clone().at(ds("left_keys"))),(ds("right_keys"),v_d.clone().at(ds("right_keys"))),(ds("hints_left"),v_d.clone().at(ds("hints_left"))),(ds("hints_right"),v_d.clone().at(ds("hints_right")))]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i588 L66
#[inline(never)]
pub(super) fn i588_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_active=D::Nil;
let mut v_arm=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_result=D::Nil;
{let tmp=dict(vec![(ds("p587"),v_base.clone())]);v_result=tmp.clone();}
for row in seq(vec![ds("ad"),ds("denge")]).iter(){v_arm=row;{
{let tmp=({let mut buf=Vec::new();for item in v_trace.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_v=parts[1].clone();if !((v_v.clone().at(ds("decisions")).at(v_arm.clone()).at(ds("arms"))).yes()){continue;}buf.push((v_j.clone(),v_v.clone().at(ds("decisions")).at(v_arm.clone())));}dict(buf)});v_active=tmp.clone();}
{let tmp=i574_project(env,vec![v_base.clone(),v_active.clone(),v_arm.clone()]);v_result.clone().put(v_arm.clone(),tmp.clone());}
for row in v_active.clone().iter(){v_j=row;{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
assert!(((v_result.clone().at(v_arm.clone()).at(v_i.clone()).at(ds("ids")).cmp_to("Eq",&v_trace.clone().at(v_j.clone()).at(ds("prior_ids"))))&&(v_result.clone().at(v_arm.clone()).at(v_i.clone()).at(ds("chosen")).cmp_to("Eq",&v_trace.clone().at(v_j.clone()).at(ds("prior"))))),"{} {}","i588 L73",v_j.clone().plus(ds(" P586 yolu")).txt());
}}
}}
return v_result.clone();
D::Nil }

// i589 L26
#[inline(never)]
pub(super) fn i589_inspect(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_archive=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_L=D::Nil;
let mut v_R=D::Nil;
let mut v_arm=D::Nil;
let mut v_d=D::Nil;
let mut v_hint=D::Nil;
let mut v_i=D::Nil;
let mut v_info=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_paths=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_sl=D::Nil;
let mut v_soft=D::Nil;
let mut v_sr=D::Nil;
let mut v_t=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_v=D::Nil;
let mut v_w=D::Nil;
let mut v_words=D::Nil;
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
assert!((v_archive.clone().method("keys",vec![]).cmp_to("Eq",&v_pool.clone().method("keys",vec![]))&&v_pool.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i589 L28",ds("P588 kabul birimleri").txt());
{let tmp=seq(vec![seq(vec![]),seq(vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_words=parts[0].clone();v_soft=parts[1].clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i589 L32",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
{let tmp=(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false)}else{env.word(vec![v_raw.clone()],false)});v_w=tmp.clone();}
{let tmp=v_w.clone();v_hint=tmp.clone();}
if ((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("BPE")))&&(v_s.clone().method("get",vec![ds("chosen")])).yes()&&(v_s.clone().at(ds("chosen")).cmp_to("In",&({let lhs=v_s.clone().method("get",vec![ds("keys")]);if lhs.yes(){lhs}else{seq(vec![])}})))){
{let tmp=env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false);v_hint=tmp.clone();}
}
v_words.clone().method("append",vec![v_w.clone()]);
v_soft.clone().method("append",vec![v_hint.clone()]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_archive.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_t=parts[0].clone();v_s=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_pool.clone().at(v_j.clone()).at(ds("choices")).iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone().at(ds("paths"))));}dict(buf)});v_paths=tmp.clone();}
assert!(((v_d.clone().at(ds("raw")).cmp_to("Eq",&v_t.clone().field("raw")))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))&&(v_paths.clone().cmp_to("Eq",&({let mut buf=Vec::new();for item in v_d.clone().at(ds("scores")).iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)})))&&(v_paths.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_paths.clone().at(v_t.clone().field("key"))))),"{} {}","i589 L45",v_j.clone().plus(ds(" P578 adayları ve P588 seçimi")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_L=parts[0].clone();v_R=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![v_words.clone(),v_soft.clone()]).iter(){let v_seq=item;for item in seq(vec![v_L.clone(),v_R.clone()]).iter(){let v_side=item;buf.push(({let mut buf=Vec::new();for item in v_side.clone().iter(){let v_n=item;buf.push(v_seq.clone().at(v_n.clone()));}seq(buf)}));}}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_left=parts[0].clone();v_right=parts[1].clone();v_sl=parts[2].clone();v_sr=parts[3].clone();}
{let tmp=k589_decide(env,vec![v_t.clone(),v_d.clone(),db((v_s.clone().method("get",vec![ds("reason")]).cmp_to("Eq",&ds("P574_SHADOW")))),v_left.clone(),v_right.clone(),v_sl.clone(),v_sr.clone()]);v_info=tmp.clone();}
for row in v_info.clone().at(ds("decisions")).method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_arm=parts[0].clone();v_v=parts[1].clone();{
if (v_v.clone().at(ds("arms"))).yes(){
assert!((!((v_info.clone().at(ds("lock"))).yes())&&(v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(v_v.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))&&(v_v.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))&&(v_paths.clone().at(v_v.clone().at(ds("alt"))).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("ids"))])))&&(v_v.clone().at(ds("ids")).cmp_to("NotEq",&v_s.clone().at(ds("ids"))))&&(db(({let mut found=true;'search:loop{for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_k=parts[0].clone();let v_seq=parts[1].clone();if !((v_k.clone().cmp_to("NotEq",&v_v.clone().at(ds("alt"))))){continue;}if (v_v.clone().at(ds("ids")).cmp_to("NotIn",&v_seq.clone()))==false{found=false;break 'search;}}break;}found}))).yes()),"{} {}","i589 L53",v_j.clone().plus(ds(" ")).plus(v_arm.clone()).plus(ds(" tek ve ayrık fiziksel yol")).txt());
}
}}
{let tmp=dict(vec![(D::Nil,v_info.clone()),(ds("raw"),v_t.clone().field("raw")),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("left"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})),(ds("right"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})),(ds("left_keys"),({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_w=item;buf.push(v_w.clone().field("key"));}seq(buf)})),(ds("right_keys"),({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_w=item;buf.push(v_w.clone().field("key"));}seq(buf)})),(ds("hints_left"),({let mut buf=Vec::new();for item in builtin("zip",vec![v_sl.clone(),v_left.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_w=parts[0].clone();let v_z=parts[1].clone();buf.push((if !((v_z.clone().field("key")).yes()){v_w.clone().field("key")}else{D::Nil}));}seq(buf)})),(ds("hints_right"),({let mut buf=Vec::new();for item in builtin("zip",vec![v_sr.clone(),v_right.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_w=parts[0].clone();let v_z=parts[1].clone();buf.push((if !((v_z.clone().field("key")).yes()){v_w.clone().field("key")}else{D::Nil}));}seq(buf)}))]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i589 L65
#[inline(never)]
pub(super) fn i589_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_active=D::Nil;
let mut v_arm=D::Nil;
let mut v_result=D::Nil;
{let tmp=dict(vec![(ds("p588"),v_base.clone())]);v_result=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=({let mut buf=Vec::new();for item in v_trace.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_v=parts[1].clone();if !((v_v.clone().at(ds("decisions")).at(v_arm.clone()).at(ds("arms"))).yes()){continue;}buf.push((v_j.clone(),v_v.clone().at(ds("decisions")).at(v_arm.clone())));}dict(buf)});v_active=tmp.clone();}
{let tmp=i574_project(env,vec![v_base.clone(),v_active.clone(),v_arm.clone()]);v_result.clone().put(v_arm.clone(),tmp.clone());}
}}
return v_result.clone();
D::Nil }

// i590 L24
#[inline(never)]
pub(super) fn i590_inspect(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_archive=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_arm=D::Nil;
let mut v_d=D::Nil;
let mut v_ids=D::Nil;
let mut v_j=D::Nil;
let mut v_key=D::Nil;
let mut v_paths=D::Nil;
let mut v_s=D::Nil;
let mut v_trace=D::Nil;
let mut v_v=D::Nil;
let mut v_votes=D::Nil;
assert!((v_archive.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i590 L25",ds("P589 kabul birimleri").txt());
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_archive.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=v_base.clone().at(builtin("int",vec![v_j.clone()]));v_s=tmp.clone();}
{let tmp=seq(vec![v_s.clone().at(ds("chosen")),v_s.clone().at(ds("ids"))]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_key=parts[0].clone();v_ids=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_pool.clone().at(v_j.clone()).at(ds("choices")).iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone().at(ds("paths"))));}dict(buf)});v_paths=tmp.clone();}
assert!(((v_paths.clone().cmp_to("Eq",&({let mut buf=Vec::new();for item in v_d.clone().at(ds("scores")).iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone().at(ds("paths"))));}dict(buf)})))&&(builtin("len",vec![v_paths.clone()]).cmp_to("Eq",&builtin("len",vec![v_d.clone().at(ds("scores"))])))&&(v_paths.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))&&(v_ids.clone().cmp_to("In",&v_paths.clone().at(v_key.clone())))&&(v_d.clone().at(ds("raw")).cmp_to("Eq",&v_text.clone().cut(v_s.clone().at(ds("start")),v_s.clone().at(ds("end")))))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))),"{} {}","i590 L32",v_j.clone().plus(ds(" adaylar ve taban yolu")).txt());
{let tmp=k590_decide(env,vec![v_key.clone(),v_ids.clone(),v_d.clone()]);v_votes=tmp.clone();}
for row in v_votes.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_arm=parts[0].clone();v_v=parts[1].clone();{
if (v_v.clone().at(ds("arms"))).yes(){
assert!(((v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(v_v.clone().at(ds("key")).cmp_to("Eq",&v_key.clone()))&&(v_paths.clone().at(v_v.clone().at(ds("alt"))).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("ids"))])))&&(v_v.clone().at(ds("ids")).cmp_to("NotEq",&v_ids.clone()))&&(builtin("len",vec![v_v.clone().at(ds("siblings"))]).cmp_to("Eq",&di(1)))&&!((v_d.clone().at(ds("lock"))).yes())&&(v_paths.clone().at(v_v.clone().at(ds("siblings")).at(di(0))).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("ids"))])))),"{} {}","i590 L38",v_j.clone().plus(ds(" adlaşma çifti")).txt());
}
}}
{let tmp=dict(vec![(ds("key"),v_key.clone()),(ds("ids"),v_ids.clone()),(ds("raw"),v_d.clone().at(ds("raw"))),(ds("start"),v_d.clone().at(ds("start"))),(ds("end"),v_d.clone().at(ds("end"))),(ds("candidates"),builtin("len",vec![v_paths.clone()])),(ds("decisions"),v_votes.clone())]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i590 L46
#[inline(never)]
pub(super) fn i590_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_active=D::Nil;
let mut v_arm=D::Nil;
let mut v_result=D::Nil;
{let tmp=dict(vec![(ds("p589"),v_base.clone())]);v_result=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=({let mut buf=Vec::new();for item in v_trace.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_v=parts[1].clone();if !((v_v.clone().at(ds("decisions")).at(v_arm.clone()).at(ds("arms"))).yes()){continue;}buf.push((v_j.clone(),v_v.clone().at(ds("decisions")).at(v_arm.clone())));}dict(buf)});v_active=tmp.clone();}
{let tmp=i574_project(env,vec![v_base.clone(),v_active.clone(),v_arm.clone()]);v_result.clone().put(v_arm.clone(),tmp.clone());}
}}
return v_result.clone();
D::Nil }

// z601 L56
#[inline(never)]
pub(super) fn z601_merge(env:&Frame,args:Vec<D>)->D {
assert!((2..=3).contains(&args.len()));
let mut v_archive=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_original=args.get(2).cloned().unwrap_or_else(|| D::Nil);
let mut v_d=D::Nil;
let mut v_entry=D::Nil;
let mut v_j=D::Nil;
let mut v_out=D::Nil;
let mut v_result=D::Nil;
let mut v_s=D::Nil;
{let tmp=dict(vec![]);v_result=tmp.clone();}
for row in v_archive.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=v_trace.clone().at(v_j.clone());v_entry=tmp.clone();}
{let tmp=dict(vec![(D::Nil,v_d.clone()),(ds("base_lock"),v_entry.clone().at(ds("lock"))),(ds("applied"),v_entry.clone().at(ds("decisions")).at(ds("genis")).at(ds("arms")))]);v_out=tmp.clone();}
if (v_original.clone().cmp_to("IsNot",&D::Nil)){
{let tmp=v_original.clone().at(builtin("int",vec![v_j.clone()]));v_s=tmp.clone();}
v_out.clone().extend_by(vec![(ds("original"),v_s.clone().at(ds("chosen"))),(ds("original_ids"),v_s.clone().at(ds("ids")))]);
}
{let tmp=v_out.clone();v_result.clone().put(v_j.clone(),tmp.clone());}
}}
return v_result.clone();
D::Nil }

// i591 L26
#[inline(never)]
pub(super) fn i591_inspect(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_archive=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_L=D::Nil;
let mut v_R=D::Nil;
let mut v_arm=D::Nil;
let mut v_d=D::Nil;
let mut v_hint=D::Nil;
let mut v_i=D::Nil;
let mut v_ids=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_locked=D::Nil;
let mut v_paths=D::Nil;
let mut v_peers=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_sl=D::Nil;
let mut v_soft=D::Nil;
let mut v_sr=D::Nil;
let mut v_t=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_v=D::Nil;
let mut v_votes=D::Nil;
let mut v_w=D::Nil;
let mut v_words=D::Nil;
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
assert!((v_archive.clone().method("keys",vec![]).cmp_to("Eq",&v_pool.clone().method("keys",vec![]))&&v_pool.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i591 L28",ds("P590 kabul birimleri").txt());
{let tmp=seq(vec![seq(vec![]),seq(vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_words=parts[0].clone();v_soft=parts[1].clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i591 L32",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
{let tmp=(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false)}else{env.word(vec![v_raw.clone()],false)});v_w=tmp.clone();}
{let tmp=v_w.clone();v_hint=tmp.clone();}
if ((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("BPE")))&&(v_s.clone().method("get",vec![ds("chosen")])).yes()&&(v_s.clone().at(ds("chosen")).cmp_to("In",&({let lhs=v_s.clone().method("get",vec![ds("keys")]);if lhs.yes(){lhs}else{seq(vec![])}})))){
{let tmp=env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false);v_hint=tmp.clone();}
}
v_words.clone().method("append",vec![v_w.clone()]);
v_soft.clone().method("append",vec![v_hint.clone()]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_archive.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_t=parts[0].clone();v_s=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_pool.clone().at(v_j.clone()).at(ds("choices")).iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone().at(ds("paths"))));}dict(buf)});v_paths=tmp.clone();}
assert!(((v_d.clone().at(ds("raw")).cmp_to("Eq",&v_t.clone().field("raw")))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))&&(v_paths.clone().cmp_to("Eq",&({let mut buf=Vec::new();for item in v_d.clone().at(ds("scores")).iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)})))&&(v_paths.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_paths.clone().at(v_t.clone().field("key"))))),"{} {}","i591 L45",v_j.clone().plus(ds(" P578 adayları ve P590 seçimi")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_L=parts[0].clone();v_R=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![v_words.clone(),v_soft.clone()]).iter(){let v_seq=item;for item in seq(vec![v_L.clone(),v_R.clone()]).iter(){let v_side=item;buf.push(({let mut buf=Vec::new();for item in v_side.clone().iter(){let v_n=item;buf.push(v_seq.clone().at(v_n.clone()));}seq(buf)}));}}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_left=parts[0].clone();v_right=parts[1].clone();v_sl=parts[2].clone();v_sr=parts[3].clone();}
{let tmp=builtin("bool",vec![({let lhs=v_d.clone().at(ds("lock"));if lhs.yes(){lhs}else{({let lhs=db((v_d.clone().at(ds("key")).cmp_to("NotEq",&v_t.clone().field("key"))));if lhs.yes(){lhs}else{({let lhs=v_d.clone().at(ds("decisions")).at(ds("genis")).at(ds("arms"));if lhs.yes(){lhs}else{db((v_s.clone().method("get",vec![ds("reason")]).cmp_to("Eq",&ds("P574_SHADOW"))))}})}})}})]);v_locked=tmp.clone();}
{let tmp=v_s.clone().at(ds("ids"));v_ids=tmp.clone();}
{let tmp=k591_decide(env,vec![v_t.clone(),v_ids.clone(),v_paths.clone(),v_left.clone(),v_right.clone(),v_sl.clone(),v_sr.clone(),v_locked.clone()]);v_votes=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_k=parts[0].clone();let v_p=parts[1].clone();if !((v_p.clone().cmp_to("Eq",&seq(vec![v_ids.clone()])))){continue;}buf.push(v_k.clone());}seq(buf)}).ordered("normal");v_peers=tmp.clone();}
for row in v_votes.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_arm=parts[0].clone();v_v=parts[1].clone();{
if (v_v.clone().at(ds("arms"))).yes(){
assert!((!((v_locked.clone()).yes())&&(v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(v_v.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))&&(v_v.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))&&(v_v.clone().at(ds("alt")).cmp_to("In",&v_peers.clone()))&&(v_t.clone().field("key").cmp_to("In",&v_peers.clone()))&&(v_ids.clone()).yes()&&(v_v.clone().at(ds("family")).cmp_to("Eq",&k591_family(env,vec![v_t.clone(),env.word(vec![v_t.clone().field("raw"),v_v.clone().at(ds("alt"))],false)])))),"{} {}","i591 L57",v_j.clone().plus(ds(" eşdeğer tekil yollar")).txt());
}
}}
{let tmp=dict(vec![(ds("key"),v_t.clone().field("key")),(ds("ids"),v_ids.clone()),(ds("raw"),v_t.clone().field("raw")),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("candidates"),builtin("len",vec![v_paths.clone()])),(ds("peers"),v_peers.clone()),(ds("locked"),v_locked.clone()),(ds("decisions"),v_votes.clone())]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i591 L69
#[inline(never)]
pub(super) fn i591_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_alt=D::Nil;
let mut v_arm=D::Nil;
let mut v_d=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_key=D::Nil;
let mut v_result=D::Nil;
let mut v_s=D::Nil;
let mut v_spans=D::Nil;
let mut v_vote=D::Nil;
{let tmp=dict(vec![(ds("p590"),v_base.clone())]);v_result=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=builtin("list",vec![v_base.clone()]);v_spans=tmp.clone();}
for row in v_trace.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=v_d.clone().at(ds("decisions")).at(v_arm.clone());v_vote=tmp.clone();}
if !((v_vote.clone().at(ds("arms"))).yes()){
continue;
}
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=v_base.clone().at(v_i.clone());v_s=tmp.clone();}
{let tmp=seq(vec![v_vote.clone().at(ds("key")),v_vote.clone().at(ds("alt"))]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_key=parts[0].clone();v_alt=parts[1].clone();}
assert!((!((v_d.clone().at(ds("locked"))).yes())&&(v_vote.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))&&(v_key.clone().cmp_to("Eq",&v_d.clone().at(ds("key")))&&v_d.clone().at(ds("key")).cmp_to("Eq",&v_s.clone().at(ds("chosen"))))&&(v_key.clone().cmp_to("NotEq",&v_alt.clone()))&&(v_s.clone().at(ds("ids")).cmp_to("Eq",&v_d.clone().at(ds("ids"))))&&(v_s.clone().at(ds("ids"))).yes()&&(unique(vec![v_key.clone(),v_alt.clone()]).cmp_to("LtE",&builtin("set",vec![v_d.clone().at(ds("peers"))])))&&(v_alt.clone().cmp_to("In",&v_s.clone().at(ds("keys"))))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))&&(v_vote.clone().at(ds("family"))).yes()&&(v_vote.clone().at(ds("family")).cmp_to("Eq",&k591_family(env,vec![env.word(vec![v_d.clone().at(ds("raw")),v_key.clone()],false),env.word(vec![v_d.clone().at(ds("raw")),v_alt.clone()],false)])))),"{} {}","i591 L80",v_j.clone().plus(ds(" sabit dizi ve tür kararı")).txt());
{let tmp=dict(vec![(D::Nil,v_s.clone()),(ds("chosen"),v_alt.clone())]);v_spans.clone().put(v_i.clone(),tmp.clone());}
}}
{let tmp=v_spans.clone();v_result.clone().put(v_arm.clone(),tmp.clone());}
}}
return v_result.clone();
D::Nil }

// i592 L29
#[inline(never)]
pub(super) fn i592_inspect(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_archive=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_L=D::Nil;
let mut v_R=D::Nil;
let mut v_arm=D::Nil;
let mut v_d=D::Nil;
let mut v_hint=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_lock=D::Nil;
let mut v_paths=D::Nil;
let mut v_peer=D::Nil;
let mut v_peers=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_sl=D::Nil;
let mut v_soft=D::Nil;
let mut v_sr=D::Nil;
let mut v_t=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_v=D::Nil;
let mut v_votes=D::Nil;
let mut v_w=D::Nil;
let mut v_words=D::Nil;
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
assert!((v_archive.clone().method("keys",vec![]).cmp_to("Eq",&v_pool.clone().method("keys",vec![]))&&v_pool.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i592 L31",ds("P591 kabul birimleri").txt());
{let tmp=seq(vec![seq(vec![]),seq(vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_words=parts[0].clone();v_soft=parts[1].clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i592 L35",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
{let tmp=(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false)}else{env.word(vec![v_raw.clone()],false)});v_w=tmp.clone();}
{let tmp=v_w.clone();v_hint=tmp.clone();}
if ((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("BPE")))&&(v_s.clone().method("get",vec![ds("chosen")])).yes()&&(v_s.clone().at(ds("chosen")).cmp_to("In",&({let lhs=v_s.clone().method("get",vec![ds("keys")]);if lhs.yes(){lhs}else{seq(vec![])}})))){
{let tmp=env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false);v_hint=tmp.clone();}
}
v_words.clone().method("append",vec![v_w.clone()]);
v_soft.clone().method("append",vec![v_hint.clone()]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_archive.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_t=parts[0].clone();v_s=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_pool.clone().at(v_j.clone()).at(ds("choices")).iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone().at(ds("paths"))));}dict(buf)});v_paths=tmp.clone();}
assert!(((v_d.clone().at(ds("raw")).cmp_to("Eq",&v_t.clone().field("raw")))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))&&(v_paths.clone().cmp_to("Eq",&({let mut buf=Vec::new();for item in v_d.clone().at(ds("scores")).iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)})))&&(v_paths.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_paths.clone().at(v_t.clone().field("key"))))),"{} {}","i592 L48",v_j.clone().plus(ds(" P578 adayları ve P591 seçimi")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_L=parts[0].clone();v_R=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![v_words.clone(),v_soft.clone()]).iter(){let v_seq=item;for item in seq(vec![v_L.clone(),v_R.clone()]).iter(){let v_side=item;buf.push(({let mut buf=Vec::new();for item in v_side.clone().iter(){let v_n=item;buf.push(v_seq.clone().at(v_n.clone()));}seq(buf)}));}}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_left=parts[0].clone();v_right=parts[1].clone();v_sl=parts[2].clone();v_sr=parts[3].clone();}
{let tmp=v_d.clone().at(ds("lock"));v_lock=tmp.clone();}
if ((v_d.clone().at(ds("key")).cmp_to("NotEq",&v_t.clone().field("key")))||(v_d.clone().at(ds("decisions")).at(ds("genis")).at(ds("arms"))).yes()||(v_s.clone().method("get",vec![ds("reason")]).cmp_to("Eq",&ds("P574_SHADOW")))){
{let tmp=ds("önceki müdahale sabit");v_lock=tmp.clone();}
}
{let tmp=({let mut buf=Vec::new();for item in v_L.clone().cut(D::Nil,di(1)).plus(v_R.clone().cut(D::Nil,di(1))).iter(){let v_n=item;if !(((v_t.clone().field("form")).yes()&&(v_words.clone().at(v_n.clone()).field("form").cmp_to("Eq",&v_t.clone().field("form"))))){continue;}buf.push(v_n.clone());}seq(buf)});v_peers=tmp.clone();}
if ((v_peers.clone()).yes()&&!((v_lock.clone()).yes())){
{let tmp=ds("ikileme kontrolü");v_lock=tmp.clone();}
}
{let tmp=(if (builtin("len",vec![v_peers.clone()]).cmp_to("Eq",&di(1))){builtin("str",vec![v_peers.clone().at(di(0))])}else{ds("")});v_peer=tmp.clone();}
{let tmp=k592_decide(env,vec![v_t.clone(),v_s.clone().at(ds("ids")),v_paths.clone(),v_left.clone(),v_right.clone(),v_sl.clone(),v_sr.clone(),v_lock.clone()]);v_votes=tmp.clone();}
for row in v_votes.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_arm=parts[0].clone();v_v=parts[1].clone();{
if (v_v.clone().at(ds("arms"))).yes(){
assert!(((!((v_lock.clone()).yes())||((v_lock.clone().cmp_to("Eq",&ds("ikileme kontrolü")))&&(v_v.clone().at(ds("family")).cmp_to("Eq",&ds("repeats")))))&&(v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(v_v.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))&&(v_v.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))&&(v_paths.clone().at(v_v.clone().at(ds("alt"))).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("ids"))])))&&(v_v.clone().at(ds("ids"))).yes()&&(v_v.clone().at(ds("ids")).cmp_to("NotEq",&v_s.clone().at(ds("ids"))))&&(db(({let mut found=true;'search:loop{for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_k=parts[0].clone();let v_seq=parts[1].clone();if !((v_k.clone().cmp_to("NotEq",&v_v.clone().at(ds("alt"))))){continue;}if (v_v.clone().at(ds("ids")).cmp_to("NotIn",&v_seq.clone()))==false{found=false;break 'search;}}break;}found}))).yes()),"{} {}","i592 L63",v_j.clone().plus(ds(" ayrık tekil aday")).txt());
}
}}
{let tmp=dict(vec![(ds("key"),v_t.clone().field("key")),(ds("ids"),v_s.clone().at(ds("ids"))),(ds("raw"),v_t.clone().field("raw")),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("candidates"),builtin("len",vec![v_paths.clone()])),(ds("lock"),v_lock.clone()),(ds("peer"),v_peer.clone()),(ds("decisions"),v_votes.clone())]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
k592_bind_pairs(env,vec![v_trace.clone()]);
return v_trace.clone();
D::Nil }

// i592 L74
#[inline(never)]
pub(super) fn i592_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_active=D::Nil;
let mut v_arm=D::Nil;
let mut v_d=D::Nil;
let mut v_j=D::Nil;
let mut v_peer=D::Nil;
let mut v_result=D::Nil;
let mut v_s=D::Nil;
let mut v_v=D::Nil;
{let tmp=dict(vec![(ds("p591"),v_base.clone())]);v_result=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=({let mut buf=Vec::new();for item in v_trace.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_d=parts[1].clone();if !((v_d.clone().at(ds("decisions")).at(v_arm.clone()).at(ds("arms"))).yes()){continue;}buf.push((v_j.clone(),v_d.clone().at(ds("decisions")).at(v_arm.clone())));}dict(buf)});v_active=tmp.clone();}
for row in v_active.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=seq(vec![v_trace.clone().at(v_j.clone()),v_base.clone().at(builtin("int",vec![v_j.clone()]))]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_d=parts[0].clone();v_s=parts[1].clone();}
assert!(((v_d.clone().at(ds("key")).cmp_to("Eq",&v_s.clone().at(ds("chosen"))))&&(v_d.clone().at(ds("ids")).cmp_to("Eq",&v_s.clone().at(ds("ids"))))&&(v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))),"{} {}","i592 L80",v_j.clone().plus(ds(" seçim kimliği")).txt());
if (v_v.clone().at(ds("family")).cmp_to("Eq",&ds("repeats"))){
{let tmp=v_v.clone().at(ds("partner"));v_peer=tmp.clone();}
assert!(((v_d.clone().at(ds("lock")).cmp_to("Eq",&ds("ikileme kontrolü")))&&(v_d.clone().at(ds("peer")).cmp_to("Eq",&v_peer.clone()))&&(v_peer.clone().cmp_to("In",&v_active.clone()))&&(v_j.clone().cmp_to("NotEq",&v_peer.clone()))&&(v_active.clone().at(v_peer.clone()).at(ds("partner")).cmp_to("Eq",&v_j.clone()))&&(v_active.clone().at(v_peer.clone()).at(ds("alt")).cmp_to("Eq",&v_v.clone().at(ds("alt"))))),"{} {}","i592 L84",v_j.clone().plus(ds(" eşli ikileme")).txt());
}else{
assert!((!((v_d.clone().at(ds("lock"))).yes())&&!((v_v.clone().at(ds("partner"))).yes())),"{} {}","i592 L88",v_j.clone().plus(ds(" önceki karar")).txt());
}
}}
{let tmp=i574_project(env,vec![v_base.clone(),v_active.clone(),v_arm.clone()]);v_result.clone().put(v_arm.clone(),tmp.clone());}
}}
return v_result.clone();
D::Nil }

// i593 L52
#[inline(never)]
pub(super) fn i593_inspect(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_archive=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_L=D::Nil;
let mut v_R=D::Nil;
let mut v_after=D::Nil;
let mut v_arm=D::Nil;
let mut v_before=D::Nil;
let mut v_d=D::Nil;
let mut v_hint=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_lock=D::Nil;
let mut v_paths=D::Nil;
let mut v_proof=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_sl=D::Nil;
let mut v_soft=D::Nil;
let mut v_sr=D::Nil;
let mut v_t=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_v=D::Nil;
let mut v_votes=D::Nil;
let mut v_w=D::Nil;
let mut v_words=D::Nil;
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
assert!((v_archive.clone().method("keys",vec![]).cmp_to("Eq",&v_pool.clone().method("keys",vec![]))&&v_pool.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i593 L54",ds("P592 kabul birimleri").txt());
{let tmp=seq(vec![seq(vec![]),seq(vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_words=parts[0].clone();v_soft=parts[1].clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i593 L58",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
{let tmp=(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false)}else{env.word(vec![v_raw.clone()],false)});v_w=tmp.clone();}
{let tmp=v_w.clone();v_hint=tmp.clone();}
if ((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("BPE")))&&(v_s.clone().method("get",vec![ds("chosen")])).yes()&&(v_s.clone().at(ds("chosen")).cmp_to("In",&({let lhs=v_s.clone().method("get",vec![ds("keys")]);if lhs.yes(){lhs}else{seq(vec![])}})))){
{let tmp=env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false);v_hint=tmp.clone();}
}
v_words.clone().method("append",vec![v_w.clone()]);
v_soft.clone().method("append",vec![v_hint.clone()]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_archive.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_t=parts[0].clone();v_s=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_pool.clone().at(v_j.clone()).at(ds("choices")).iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone().at(ds("paths"))));}dict(buf)});v_paths=tmp.clone();}
assert!(((v_d.clone().at(ds("raw")).cmp_to("Eq",&v_t.clone().field("raw")))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))&&(v_paths.clone().cmp_to("Eq",&({let mut buf=Vec::new();for item in v_d.clone().at(ds("scores")).iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)})))&&(v_paths.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_paths.clone().at(v_t.clone().field("key"))))),"{} {}","i593 L71",v_j.clone().plus(ds(" P578 adayları ve P592 seçimi")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_L=parts[0].clone();v_R=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![v_words.clone(),v_soft.clone()]).iter(){let v_seq=item;for item in seq(vec![v_L.clone(),v_R.clone()]).iter(){let v_side=item;buf.push(({let mut buf=Vec::new();for item in v_side.clone().iter(){let v_n=item;buf.push(v_seq.clone().at(v_n.clone()));}seq(buf)}));}}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_left=parts[0].clone();v_right=parts[1].clone();v_sl=parts[2].clone();v_sr=parts[3].clone();}
{let tmp=v_d.clone().at(ds("base_lock"));v_lock=tmp.clone();}
if ((v_d.clone().at(ds("applied"))).yes()||(v_d.clone().at(ds("key")).cmp_to("NotEq",&v_t.clone().field("key")))||(v_s.clone().method("get",vec![ds("reason")]).cmp_to("Eq",&ds("P574_SHADOW")))){
{let tmp=ds("önceki müdahale sabit");v_lock=tmp.clone();}
}
{let tmp=seq(vec![i593_across(env,vec![v_units.clone(),v_words.clone(),v_L.clone(),di(-di(1).num())]),i593_across(env,vec![v_units.clone(),v_words.clone(),v_R.clone(),di(1)])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_before=parts[0].clone();v_after=parts[1].clone();}
{let tmp=k593_decide(env,vec![v_t.clone(),v_s.clone().at(ds("ids")),v_paths.clone(),v_left.clone(),v_right.clone(),v_sl.clone(),v_sr.clone(),v_lock.clone(),v_before.clone(),v_after.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_votes=parts[0].clone();v_proof=parts[1].clone();}
for row in v_votes.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_arm=parts[0].clone();v_v=parts[1].clone();{
if (v_v.clone().at(ds("arms"))).yes(){
assert!((!((v_lock.clone()).yes())&&(v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(v_v.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))&&(v_v.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))&&(v_v.clone().at(ds("strength")).cmp_to("Gt",&di(0)))&&(v_v.clone().at(ds("alt")).cmp_to("In",&v_proof.clone()))&&(v_paths.clone().at(v_v.clone().at(ds("alt"))).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("ids"))])))&&(v_v.clone().at(ds("ids"))).yes()&&(v_v.clone().at(ds("ids")).cmp_to("NotEq",&v_s.clone().at(ds("ids"))))&&(db(({let mut found=true;'search:loop{for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_k=parts[0].clone();let v_seq=parts[1].clone();if !((v_k.clone().cmp_to("NotEq",&v_v.clone().at(ds("alt"))))){continue;}if (v_v.clone().at(ds("ids")).cmp_to("NotIn",&v_seq.clone()))==false{found=false;break 'search;}}break;}found}))).yes()),"{} {}","i593 L83",v_j.clone().plus(ds(" ayrık tekil aday")).txt());
}
}}
{let tmp=dict(vec![(ds("key"),v_t.clone().field("key")),(ds("ids"),v_s.clone().at(ds("ids"))),(ds("raw"),v_t.clone().field("raw")),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("candidates"),builtin("len",vec![v_paths.clone()])),(ds("lock"),v_lock.clone()),(ds("decisions"),v_votes.clone()),(ds("evidence"),v_proof.clone()),(ds("before"),(if (v_proof.clone()).yes(){({let mut buf=Vec::new();for item in v_before.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})}else{seq(vec![])})),(ds("after"),(if (v_proof.clone()).yes(){({let mut buf=Vec::new();for item in v_after.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})}else{seq(vec![])}))]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i593 L95
#[inline(never)]
pub(super) fn i593_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_active=D::Nil;
let mut v_arm=D::Nil;
let mut v_d=D::Nil;
let mut v_j=D::Nil;
let mut v_result=D::Nil;
let mut v_s=D::Nil;
let mut v_v=D::Nil;
{let tmp=dict(vec![(ds("p592"),v_base.clone())]);v_result=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=({let mut buf=Vec::new();for item in v_trace.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_d=parts[1].clone();if !((v_d.clone().at(ds("decisions")).at(v_arm.clone()).at(ds("arms"))).yes()){continue;}buf.push((v_j.clone(),v_d.clone().at(ds("decisions")).at(v_arm.clone())));}dict(buf)});v_active=tmp.clone();}
for row in v_active.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=seq(vec![v_trace.clone().at(v_j.clone()),v_base.clone().at(builtin("int",vec![v_j.clone()]))]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_d=parts[0].clone();v_s=parts[1].clone();}
assert!(((v_d.clone().at(ds("key")).cmp_to("Eq",&v_s.clone().at(ds("chosen"))))&&(v_d.clone().at(ds("ids")).cmp_to("Eq",&v_s.clone().at(ds("ids"))))&&(v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))),"{} {}","i593 L101",v_j.clone().plus(ds(" seçim kimliği")).txt());
assert!((!((v_d.clone().at(ds("lock"))).yes())&&(v_v.clone().at(ds("strength")).cmp_to("Gt",&di(0)))&&(v_v.clone().at(ds("mode")).cmp_to("Eq",&ds("öneri")))&&(v_d.clone().at(ds("evidence")).at(v_v.clone().at(ds("alt"))).at(builtin("int",vec![v_v.clone().at(ds("hint"))])).at(di(0)).cmp_to("Eq",&v_v.clone().at(ds("strength"))))),"{} {}","i593 L103",v_j.clone().plus(ds(" müdahale denetimi")).txt());
}}
{let tmp=i574_project(env,vec![v_base.clone(),v_active.clone(),v_arm.clone()]);v_result.clone().put(v_arm.clone(),tmp.clone());}
}}
return v_result.clone();
D::Nil }

// i594 L31
#[inline(never)]
pub(super) fn i594_inspect(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_archive=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_L=D::Nil;
let mut v_R=D::Nil;
let mut v_after=D::Nil;
let mut v_arm=D::Nil;
let mut v_before=D::Nil;
let mut v_d=D::Nil;
let mut v_hint=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_lock=D::Nil;
let mut v_paths=D::Nil;
let mut v_proof=D::Nil;
let mut v_raw=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_sl=D::Nil;
let mut v_soft=D::Nil;
let mut v_sr=D::Nil;
let mut v_t=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_v=D::Nil;
let mut v_votes=D::Nil;
let mut v_w=D::Nil;
let mut v_words=D::Nil;
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
assert!((v_archive.clone().method("keys",vec![]).cmp_to("Eq",&v_pool.clone().method("keys",vec![]))&&v_pool.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i594 L33",ds("P593 kabul birimleri").txt());
{let tmp=seq(vec![seq(vec![]),seq(vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_words=parts[0].clone();v_soft=parts[1].clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i594 L37",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
{let tmp=(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false)}else{env.word(vec![v_raw.clone()],false)});v_w=tmp.clone();}
{let tmp=v_w.clone();v_hint=tmp.clone();}
if ((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("BPE")))&&(v_s.clone().method("get",vec![ds("chosen")])).yes()&&(v_s.clone().at(ds("chosen")).cmp_to("In",&({let lhs=v_s.clone().method("get",vec![ds("keys")]);if lhs.yes(){lhs}else{seq(vec![])}})))){
{let tmp=env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false);v_hint=tmp.clone();}
}
v_words.clone().method("append",vec![v_w.clone()]);
v_soft.clone().method("append",vec![v_hint.clone()]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_archive.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_t=parts[0].clone();v_s=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_pool.clone().at(v_j.clone()).at(ds("choices")).iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone().at(ds("paths"))));}dict(buf)});v_paths=tmp.clone();}
assert!(((v_d.clone().at(ds("raw")).cmp_to("Eq",&v_t.clone().field("raw")))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))&&(v_paths.clone().cmp_to("Eq",&({let mut buf=Vec::new();for item in v_d.clone().at(ds("scores")).iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)})))&&(v_paths.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_paths.clone().at(v_t.clone().field("key"))))),"{} {}","i594 L50",v_j.clone().plus(ds(" P578 adayları ve P593 seçimi")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_L=parts[0].clone();v_R=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![v_words.clone(),v_soft.clone()]).iter(){let v_seq=item;for item in seq(vec![v_L.clone(),v_R.clone()]).iter(){let v_side=item;buf.push(({let mut buf=Vec::new();for item in v_side.clone().iter(){let v_n=item;buf.push(v_seq.clone().at(v_n.clone()));}seq(buf)}));}}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_left=parts[0].clone();v_right=parts[1].clone();v_sl=parts[2].clone();v_sr=parts[3].clone();}
{let tmp=v_d.clone().at(ds("base_lock"));v_lock=tmp.clone();}
if ((v_d.clone().at(ds("applied"))).yes()||(v_d.clone().at(ds("key")).cmp_to("NotEq",&v_t.clone().field("key")))||(v_s.clone().method("get",vec![ds("reason")]).cmp_to("Eq",&ds("P574_SHADOW")))){
{let tmp=ds("önceki müdahale sabit");v_lock=tmp.clone();}
}
{let tmp=seq(vec![i593_across(env,vec![v_units.clone(),v_words.clone(),v_L.clone(),di(-di(1).num())]),i593_across(env,vec![v_units.clone(),v_words.clone(),v_R.clone(),di(1)])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_before=parts[0].clone();v_after=parts[1].clone();}
{let tmp=k594_decide(env,vec![v_t.clone(),v_s.clone().at(ds("ids")),v_paths.clone(),v_left.clone(),v_right.clone(),v_sl.clone(),v_sr.clone(),v_lock.clone(),v_before.clone(),v_after.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_votes=parts[0].clone();v_proof=parts[1].clone();}
for row in v_votes.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_arm=parts[0].clone();v_v=parts[1].clone();{
if (v_v.clone().at(ds("arms"))).yes(){
assert!((!((v_lock.clone()).yes())&&(v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(v_v.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))&&(v_v.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))&&(v_v.clone().at(ds("strength")).cmp_to("Gt",&di(0)))&&(v_v.clone().at(ds("alt")).cmp_to("In",&v_proof.clone()))&&(v_paths.clone().at(v_v.clone().at(ds("alt"))).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("ids"))])))&&(v_v.clone().at(ds("ids"))).yes()&&(v_v.clone().at(ds("ids")).cmp_to("NotEq",&v_s.clone().at(ds("ids"))))&&(db(({let mut found=true;'search:loop{for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_k=parts[0].clone();let v_seq=parts[1].clone();if !((v_k.clone().cmp_to("NotEq",&v_v.clone().at(ds("alt"))))){continue;}if (v_v.clone().at(ds("ids")).cmp_to("NotIn",&v_seq.clone()))==false{found=false;break 'search;}}break;}found}))).yes()),"{} {}","i594 L62",v_j.clone().plus(ds(" ayrık tekil aday")).txt());
}
}}
{let tmp=dict(vec![(ds("key"),v_t.clone().field("key")),(ds("ids"),v_s.clone().at(ds("ids"))),(ds("raw"),v_t.clone().field("raw")),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("candidates"),builtin("len",vec![v_paths.clone()])),(ds("lock"),v_lock.clone()),(ds("decisions"),v_votes.clone()),(ds("evidence"),v_proof.clone()),(ds("before"),(if (v_proof.clone()).yes(){({let mut buf=Vec::new();for item in v_before.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})}else{seq(vec![])})),(ds("after"),(if (v_proof.clone()).yes(){({let mut buf=Vec::new();for item in v_after.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})}else{seq(vec![])}))]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i594 L74
#[inline(never)]
pub(super) fn i594_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_active=D::Nil;
let mut v_arm=D::Nil;
let mut v_d=D::Nil;
let mut v_j=D::Nil;
let mut v_result=D::Nil;
let mut v_s=D::Nil;
let mut v_v=D::Nil;
{let tmp=dict(vec![(ds("p593"),v_base.clone())]);v_result=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=({let mut buf=Vec::new();for item in v_trace.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_d=parts[1].clone();if !((v_d.clone().at(ds("decisions")).at(v_arm.clone()).at(ds("arms"))).yes()){continue;}buf.push((v_j.clone(),v_d.clone().at(ds("decisions")).at(v_arm.clone())));}dict(buf)});v_active=tmp.clone();}
for row in v_active.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=seq(vec![v_trace.clone().at(v_j.clone()),v_base.clone().at(builtin("int",vec![v_j.clone()]))]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_d=parts[0].clone();v_s=parts[1].clone();}
assert!(((v_d.clone().at(ds("key")).cmp_to("Eq",&v_s.clone().at(ds("chosen"))))&&(v_d.clone().at(ds("ids")).cmp_to("Eq",&v_s.clone().at(ds("ids"))))&&(v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))),"{} {}","i594 L80",v_j.clone().plus(ds(" seçim kimliği")).txt());
assert!((!((v_d.clone().at(ds("lock"))).yes())&&(v_v.clone().at(ds("strength")).cmp_to("Gt",&di(0)))&&(v_v.clone().at(ds("mode")).cmp_to("Eq",&ds("öneri")))&&(v_d.clone().at(ds("evidence")).at(v_v.clone().at(ds("alt"))).at(builtin("int",vec![v_v.clone().at(ds("hint"))])).at(di(0)).cmp_to("Eq",&v_v.clone().at(ds("strength"))))),"{} {}","i594 L82",v_j.clone().plus(ds(" müdahale denetimi")).txt());
}}
{let tmp=i574_project(env,vec![v_base.clone(),v_active.clone(),v_arm.clone()]);v_result.clone().put(v_arm.clone(),tmp.clone());}
}}
return v_result.clone();
D::Nil }

// i596 L14
#[inline(never)]
pub(super) fn i596_inspect(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_archive=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_L=D::Nil;
let mut v_R=D::Nil;
let mut v__=D::Nil;
let mut v_after=D::Nil;
let mut v_arm=D::Nil;
let mut v_before=D::Nil;
let mut v_d=D::Nil;
let mut v_hint=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_lock=D::Nil;
let mut v_old_soft=D::Nil;
let mut v_old_t=D::Nil;
let mut v_old_words=D::Nil;
let mut v_paths=D::Nil;
let mut v_proof=D::Nil;
let mut v_raw=D::Nil;
let mut v_reranked=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_sides=D::Nil;
let mut v_sl=D::Nil;
let mut v_soft=D::Nil;
let mut v_sr=D::Nil;
let mut v_t=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_v=D::Nil;
let mut v_votes=D::Nil;
let mut v_w=D::Nil;
let mut v_words=D::Nil;
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
assert!((v_archive.clone().method("keys",vec![]).cmp_to("Eq",&v_pool.clone().method("keys",vec![]))&&v_pool.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i596 L16",ds("P594 kabul birimleri").txt());
{let tmp=seq(vec![seq(vec![]),seq(vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_words=parts[0].clone();v_soft=parts[1].clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i596 L20",ds("P21 birim sınırı").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
{let tmp=(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false)}else{env.word(vec![v_raw.clone()],false)});v_w=tmp.clone();}
{let tmp=v_w.clone();v_hint=tmp.clone();}
if ((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("BPE")))&&(v_s.clone().method("get",vec![ds("chosen")])).yes()&&(v_s.clone().at(ds("chosen")).cmp_to("In",&({let lhs=v_s.clone().method("get",vec![ds("keys")]);if lhs.yes(){lhs}else{seq(vec![])}})))){
{let tmp=env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen"))],false);v_hint=tmp.clone();}
}
v_words.clone().method("append",vec![v_w.clone()]);
v_soft.clone().method("append",vec![v_hint.clone()]);
}}
{let tmp=seq(vec![v_words.clone().method("copy",vec![]),v_soft.clone().method("copy",vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_old_words=parts[0].clone();v_old_soft=parts[1].clone();}
for row in v_archive.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
if (v_d.clone().at(ds("applied"))).yes(){
{let tmp=env.word(vec![v_words.clone().at(v_i.clone()).field("raw"),v_d.clone().at(ds("original"))],false);v_old_words.clone().put(v_i.clone(),tmp.clone());v_old_soft.clone().put(v_i.clone(),tmp.clone());}
}
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_archive.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_t=parts[0].clone();v_s=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_pool.clone().at(v_j.clone()).at(ds("choices")).iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone().at(ds("paths"))));}dict(buf)});v_paths=tmp.clone();}
assert!(((v_d.clone().at(ds("raw")).cmp_to("Eq",&v_t.clone().field("raw")))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))&&(v_paths.clone().cmp_to("Eq",&({let mut buf=Vec::new();for item in v_d.clone().at(ds("scores")).iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),v_z.clone().at(ds("paths"))));}dict(buf)})))&&(v_paths.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_paths.clone().at(v_t.clone().field("key"))))),"{} {}","i596 L39",v_j.clone().plus(ds(" P578 adayları ve P594 seçimi")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_L=parts[0].clone();v_R=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![v_words.clone(),v_soft.clone()]).iter(){let v_seq=item;for item in seq(vec![v_L.clone(),v_R.clone()]).iter(){let v_side=item;buf.push(({let mut buf=Vec::new();for item in v_side.clone().iter(){let v_n=item;buf.push(v_seq.clone().at(v_n.clone()));}seq(buf)}));}}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_left=parts[0].clone();v_right=parts[1].clone();v_sl=parts[2].clone();v_sr=parts[3].clone();}
{let tmp=v_d.clone().at(ds("base_lock"));v_lock=tmp.clone();}
if ((v_d.clone().at(ds("applied"))).yes()||(v_d.clone().at(ds("key")).cmp_to("NotEq",&v_t.clone().field("key")))||(v_s.clone().method("get",vec![ds("reason")]).cmp_to("Eq",&ds("P574_SHADOW")))){
{let tmp=ds("önceki müdahale sabit");v_lock=tmp.clone();}
}
{let tmp=seq(vec![i593_across(env,vec![v_units.clone(),v_words.clone(),v_L.clone(),di(-di(1).num())]),i593_across(env,vec![v_units.clone(),v_words.clone(),v_R.clone(),di(1)])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_before=parts[0].clone();v_after=parts[1].clone();}
{let tmp=k596_decide(env,vec![v_t.clone(),v_s.clone().at(ds("ids")),v_paths.clone(),v_left.clone(),v_right.clone(),v_sl.clone(),v_sr.clone(),v_lock.clone(),v_before.clone(),v_after.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_votes=parts[0].clone();v_proof=parts[1].clone();}
for row in v_votes.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_arm=parts[0].clone();v_v=parts[1].clone();{
if (v_v.clone().at(ds("arms"))).yes(){
assert!((v_v.clone().at(ds("basis")).cmp_to("In",&unique(vec![ds("ortak"),ds("bağ")]))),"{} {}","i596 L51",v_j.clone().plus(ds(" aday değişim dayanağı")).txt());
assert!((!((v_lock.clone()).yes())&&(v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(v_v.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))&&(v_v.clone().at(ds("alt")).cmp_to("NotEq",&v_t.clone().field("key")))&&(v_v.clone().at(ds("strength")).cmp_to("Gt",&di(0)))&&(v_v.clone().at(ds("alt")).cmp_to("In",&v_proof.clone()))&&(v_paths.clone().at(v_v.clone().at(ds("alt"))).cmp_to("Eq",&seq(vec![v_v.clone().at(ds("ids"))])))&&(v_v.clone().at(ds("ids"))).yes()&&(v_v.clone().at(ds("ids")).cmp_to("NotEq",&v_s.clone().at(ds("ids"))))&&(k595_admitted(env,vec![v_t.clone(),v_s.clone().at(ds("ids")),v_paths.clone(),v_arm.clone(),v_v.clone()])).yes()),"{} {}","i596 L52",v_j.clone().plus(ds(" tekil aday ve ek zinciri")).txt());
}
}}
{let tmp=dict(vec![(ds("key"),v_t.clone().field("key")),(ds("ids"),v_s.clone().at(ds("ids"))),(ds("raw"),v_t.clone().field("raw")),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("candidates"),builtin("len",vec![v_paths.clone()])),(ds("lock"),v_lock.clone()),(ds("decisions"),v_votes.clone()),(ds("evidence"),v_proof.clone()),(ds("before"),(if (v_proof.clone()).yes(){({let mut buf=Vec::new();for item in v_before.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})}else{seq(vec![])})),(ds("after"),(if (v_proof.clone()).yes(){({let mut buf=Vec::new();for item in v_after.clone().iter(){let v_w=item;buf.push(v_w.clone().field("raw"));}seq(buf)})}else{seq(vec![])}))]);v_trace.clone().put(v_j.clone(),tmp.clone());}
if (v_d.clone().at(ds("applied"))).yes(){
{let tmp=v_old_words.clone().at(v_i.clone());v_old_t=tmp.clone();}
assert!((!((v_d.clone().at(ds("base_lock"))).yes())&&(v_old_t.clone().field("key").cmp_to("NotEq",&v_t.clone().field("key")))&&(v_d.clone().at(ds("original_ids")).cmp_to("In",&v_paths.clone().at(v_old_t.clone().field("key"))))),"{} {}","i596 L62",v_j.clone().plus(ds(" P593 önceki karar")).txt());
{let tmp=({let mut buf=Vec::new();for item in seq(vec![v_old_words.clone(),v_old_soft.clone()]).iter(){let v_seq=item;for item in seq(vec![v_L.clone(),v_R.clone()]).iter(){let v_side=item;buf.push(({let mut buf=Vec::new();for item in v_side.clone().iter(){let v_n=item;buf.push(v_seq.clone().at(v_n.clone()));}seq(buf)}));}}seq(buf)});v_sides=tmp.clone();}
{let tmp=k596_decide(env,{let mut flat=Vec::new();flat.push(v_old_t.clone());flat.push(v_d.clone().at(ds("original_ids")));flat.push(v_paths.clone());flat.extend(v_sides.clone().iter());flat.push(ds(""));flat.push(i593_across(env,vec![v_units.clone(),v_old_words.clone(),v_L.clone(),di(-di(1).num())]));flat.push(i593_across(env,vec![v_units.clone(),v_old_words.clone(),v_R.clone(),di(1)]));flat});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_reranked=parts[0].clone();v__=parts[1].clone();}
{let tmp=dict(vec![(ds("start"),v_old_t.clone().field("key")),(ds("ids"),v_d.clone().at(ds("original_ids"))),(ds("votes"),v_reranked.clone())]);v_trace.clone().at(v_j.clone()).put(ds("replay"),tmp.clone());}
}
}}
return v_trace.clone();
D::Nil }

// i595 L88
#[inline(never)]
pub(super) fn i595_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_active=D::Nil;
let mut v_arm=D::Nil;
let mut v_d=D::Nil;
let mut v_j=D::Nil;
let mut v_result=D::Nil;
let mut v_s=D::Nil;
let mut v_v=D::Nil;
{let tmp=dict(vec![(ds("p594"),v_base.clone())]);v_result=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=({let mut buf=Vec::new();for item in v_trace.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_d=parts[1].clone();if !((v_d.clone().at(ds("decisions")).at(v_arm.clone()).at(ds("arms"))).yes()){continue;}buf.push((v_j.clone(),v_d.clone().at(ds("decisions")).at(v_arm.clone())));}dict(buf)});v_active=tmp.clone();}
for row in v_active.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
{let tmp=seq(vec![v_trace.clone().at(v_j.clone()),v_base.clone().at(builtin("int",vec![v_j.clone()]))]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_d=parts[0].clone();v_s=parts[1].clone();}
assert!(((v_d.clone().at(ds("key")).cmp_to("Eq",&v_s.clone().at(ds("chosen"))))&&(v_d.clone().at(ds("ids")).cmp_to("Eq",&v_s.clone().at(ds("ids"))))&&(v_v.clone().at(ds("arms")).cmp_to("Eq",&seq(vec![v_arm.clone()])))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))),"{} {}","i595 L94",v_j.clone().plus(ds(" seçim kimliği")).txt());
assert!((!((v_d.clone().at(ds("lock"))).yes())&&(v_v.clone().at(ds("strength")).cmp_to("Gt",&di(0)))&&(v_v.clone().at(ds("mode")).cmp_to("Eq",&ds("öneri")))&&(v_d.clone().at(ds("evidence")).at(v_v.clone().at(ds("alt"))).at(builtin("int",vec![v_v.clone().at(ds("hint"))])).at(di(0)).cmp_to("Eq",&v_v.clone().at(ds("strength"))))),"{} {}","i595 L96",v_j.clone().plus(ds(" müdahale denetimi")).txt());
}}
{let tmp=i574_project(env,vec![v_base.clone(),v_active.clone(),v_arm.clone()]);v_result.clone().put(v_arm.clone(),tmp.clone());}
}}
return v_result.clone();
D::Nil }

// i597 L63
#[inline(never)]
pub(super) fn i597_inspect(env:&Frame,args:Vec<D>)->D {
assert!((6..=6).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_base=args[1].clone();
let mut v_archive=args[2].clone();
let mut v_pool=args[3].clone();
let mut v_physical=args[4].clone();
let mut v_cache=args[5].clone();
let mut v_alt=D::Nil;
let mut v_choices=D::Nil;
let mut v_d=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_lock=D::Nil;
let mut v_paths=D::Nil;
let mut v_proof=D::Nil;
let mut v_raw=D::Nil;
let mut v_reps=D::Nil;
let mut v_right=D::Nil;
let mut v_s=D::Nil;
let mut v_t=D::Nil;
let mut v_trace=D::Nil;
let mut v_u=D::Nil;
let mut v_units=D::Nil;
let mut v_words=D::Nil;
{let tmp=env.plan.clone().field("units");v_units=tmp.clone();}
assert!((v_archive.clone().method("keys",vec![]).cmp_to("Eq",&v_pool.clone().method("keys",vec![]))&&v_pool.clone().method("keys",vec![]).cmp_to("Eq",&({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_base.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_s=parts[1].clone();if !((v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))){continue;}buf.push(builtin("str",vec![v_i.clone()]));}unique(buf)}))),"{} {}","i597 L65",ds("P596 kabul birimleri").txt());
{let tmp=seq(vec![]);v_words=tmp.clone();}
for row in builtin("strict_zip",vec![v_units.clone(),v_base.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_u=parts[0].clone();v_s=parts[1].clone();{
assert!((seq(vec![v_u.clone().field("start"),v_u.clone().field("end"),v_u.clone().field("kind")]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end")),v_s.clone().at(ds("kind"))]))),"{} {}","i597 L69",ds("P21 sınırları").txt());
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
v_words.clone().method("append",vec![(if (v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH"))){env.word(vec![v_raw.clone(),v_s.clone().at(ds("chosen")),builtin("tuple",vec![v_s.clone().at(ds("keys"))])],true)}else{env.word(vec![v_raw.clone()],true)})]);
}}
{let tmp=dict(vec![]);v_trace=tmp.clone();}
for row in v_archive.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_words.clone().at(v_i.clone()),v_base.clone().at(v_i.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_t=parts[0].clone();v_s=parts[1].clone();}
{let tmp=v_pool.clone().at(v_j.clone()).at(ds("choices"));v_choices=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),v_x.clone().at(ds("paths"))));}dict(buf)});v_paths=tmp.clone();}
assert!(((v_d.clone().at(ds("raw")).cmp_to("Eq",&v_t.clone().field("raw")))&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))&&(builtin("len",vec![v_choices.clone()]).cmp_to("Eq",&builtin("len",vec![v_paths.clone()]))&&builtin("len",vec![v_paths.clone()]).cmp_to("Eq",&v_d.clone().at(ds("candidates"))))&&(v_paths.clone().ordered("normal").cmp_to("Eq",&v_s.clone().at(ds("keys"))))&&(v_s.clone().at(ds("ids")).cmp_to("In",&v_paths.clone().at(v_t.clone().field("key"))))),"{} {}","i597 L78",v_j.clone().plus(ds(" P578 adayları ve P596 seçimi")).txt());
{let tmp=v_d.clone().at(ds("lock"));v_lock=tmp.clone();}
if ((v_d.clone().at(ds("decisions")).at(ds("genis")).at(ds("arms"))).yes()||(v_d.clone().at(ds("key")).cmp_to("NotEq",&v_t.clone().field("key")))||(v_s.clone().method("get",vec![ds("reason")]).cmp_to("Eq",&ds("P574_SHADOW")))){
{let tmp=ds("önceki müdahale sabit");v_lock=tmp.clone();}
}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![di(-di(1).num()),di(1)]).iter(){let v_step=item;buf.push(({let mut buf=Vec::new();for item in i576_context(env,vec![v_units.clone(),v_words.clone(),v_i.clone(),v_step.clone()]).iter(){let v_n=item;buf.push(v_words.clone().at(v_n.clone()));}seq(buf)}));}seq(buf)});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_left=parts[0].clone();v_right=parts[1].clone();}
{let tmp=k597_decide(env,vec![v_t.clone(),v_paths.clone(),v_left.clone(),v_right.clone(),v_lock.clone()]);v_proof=tmp.clone();}
{let tmp=v_proof.clone().at(ds("alt"));v_alt=tmp.clone();}
{let tmp=dict(vec![]);v_reps=tmp.clone();}
if (v_alt.clone()).yes(){
{let tmp=env.reps.at(v_s.clone().field("start"));v_reps=tmp.clone();}
assert!(((v_alt.clone().cmp_to("In",&v_reps.clone()))&&(v_reps.clone().at(v_alt.clone()).cmp_to("In",&v_paths.clone().at(v_alt.clone())))),"{} {}","i597 L90",v_t.clone().field("raw").plus(ds(" önerilen yol")).txt());
if (db(({let mut found=false;'search:loop{for item in v_paths.clone().iter(){let v_k=item;if !((v_k.clone().cmp_to("NotEq",&v_alt.clone()))){continue;}if (v_reps.clone().at(v_alt.clone()).cmp_to("In",&v_paths.clone().at(v_k.clone())))==true{found=true;break 'search;}}break;}found}))).yes(){
v_proof.clone().extend_by(vec![(ds("arms"),seq(vec![])),(ds("reason"),ds("temsilci dizi başka bir adayla ortak"))]);
}
}
{let tmp=dict(vec![(ds("key"),v_t.clone().field("key")),(ds("ids"),v_s.clone().at(ds("ids"))),(ds("raw"),v_t.clone().field("raw")),(ds("start"),v_s.clone().at(ds("start"))),(ds("end"),v_s.clone().at(ds("end"))),(ds("candidates"),builtin("len",vec![v_paths.clone()])),(ds("lock"),v_lock.clone()),(ds("representatives"),v_reps.clone()),(ds("left"),(if (v_alt.clone()).yes(){({let mut buf=Vec::new();for item in v_left.clone().iter(){let v_w=item;buf.push(seq(vec![v_w.clone().field("raw"),v_w.clone().field("key")]));}seq(buf)})}else{seq(vec![])})),(ds("right"),(if (v_alt.clone()).yes(){({let mut buf=Vec::new();for item in v_right.clone().iter(){let v_w=item;buf.push(seq(vec![v_w.clone().field("raw"),v_w.clone().field("key")]));}seq(buf)})}else{seq(vec![])})),(D::Nil,v_proof.clone())]);v_trace.clone().put(v_j.clone(),tmp.clone());}
}}
return v_trace.clone();
D::Nil }

// i597 L101
#[inline(never)]
pub(super) fn i597_views(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_base=args[0].clone();
let mut v_trace=args[1].clone();
let mut v_arm=D::Nil;
let mut v_d=D::Nil;
let mut v_i=D::Nil;
let mut v_ids=D::Nil;
let mut v_j=D::Nil;
let mut v_k=D::Nil;
let mut v_result=D::Nil;
let mut v_s=D::Nil;
let mut v_spans=D::Nil;
{let tmp=dict(vec![(ds("p596"),v_base.clone())]);v_result=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=builtin("list",vec![v_base.clone()]);v_spans=tmp.clone();}
for row in v_trace.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_d=parts[1].clone();{
if (v_arm.clone().cmp_to("NotIn",&v_d.clone().at(ds("arms")))){
continue;
}
{let tmp=builtin("int",vec![v_j.clone()]);v_i=tmp.clone();}
{let tmp=seq(vec![v_base.clone().at(v_i.clone()),v_d.clone().at(ds("alt"))]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_s=parts[0].clone();v_k=parts[1].clone();}
{let tmp=v_d.clone().at(ds("representatives")).at(v_k.clone());v_ids=tmp.clone();}
assert!((!((v_d.clone().at(ds("lock"))).yes())&&(v_d.clone().at(ds("level")).cmp_to("GtE",&(if (v_arm.clone().cmp_to("Eq",&ds("dar"))){di(2)}else{di(1)})))&&(v_d.clone().at(ds("key")).cmp_to("Eq",&v_s.clone().at(ds("chosen")))&&v_s.clone().at(ds("chosen")).cmp_to("NotEq",&v_k.clone()))&&(v_k.clone().cmp_to("In",&v_s.clone().at(ds("keys"))))&&(v_s.clone().at(ds("route")).cmp_to("Eq",&ds("MORPH")))&&(v_d.clone().at(ds("ids")).cmp_to("Eq",&v_s.clone().at(ds("ids")))&&v_s.clone().at(ds("ids")).cmp_to("NotEq",&v_ids.clone()))&&(v_ids.clone()).yes()&&(seq(vec![v_d.clone().at(ds("start")),v_d.clone().at(ds("end"))]).cmp_to("Eq",&seq(vec![v_s.clone().at(ds("start")),v_s.clone().at(ds("end"))])))),"{} {}","i597 L111",v_j.clone().plus(ds(" gölge seçim")).txt());
{let tmp=dict(vec![(D::Nil,v_s.clone()),(ds("chosen"),v_k.clone()),(ds("chosen_ids"),v_ids.clone()),(ds("ids"),v_ids.clone()),(ds("reason"),ds("P597_SHADOW")),(ds("prob"),D::Nil),(ds("risk"),D::Nil)]);v_spans.clone().put(v_i.clone(),tmp.clone());}
}}
{let tmp=v_spans.clone();v_result.clone().put(v_arm.clone(),tmp.clone());}
}}
return v_result.clone();
D::Nil }

// i570 L31
#[inline(never)]
pub(super) fn i570_neighbors(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_units=args[1].clone();
let mut v_spans=args[2].clone();
let mut v_i=args[3].clone();
let mut v_step=args[4].clone();
let mut v_cues=D::Nil;
let mut v_g=D::Nil;
let mut v_j=D::Nil;
let mut v_k=D::Nil;
let mut v_raw=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;
{let tmp=seq(vec![]);v_cues=tmp.clone();}
{let tmp=v_units.clone().at(v_i.clone()).field("group");v_g=tmp.clone();}
for row in builtin("range",vec![v_i.clone().plus(v_step.clone()),(if (v_step.clone().cmp_to("Gt",&di(0))){builtin("len",vec![v_units.clone()])}else{di(-di(1).num())}),v_step.clone()]).iter(){v_j=row;{
{let tmp=v_units.clone().at(v_j.clone());v_u=tmp.clone();}
{let tmp=v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end"));v_raw=tmp.clone();}
if (v_u.clone().field("kind").cmp_to("Eq",&ds("LAYOUT"))){
if !((db(({let mut found=true;'search:loop{for item in v_raw.clone().iter(){let v_c=item;if (v_c.clone().cmp_to("In",&ds(" \t ")))==false{found=false;break 'search;}}break;}found}))).yes()){
break;
}
continue;
}
if ((v_g.clone().cmp_to("Is",&D::Nil))||(v_u.clone().field("group").cmp_to("NotEq",&v_g.clone()))){
break;
}
{let tmp=v_spans.clone().at(v_j.clone());v_s=tmp.clone();}
{let tmp=(if ((v_s.clone().at(ds("boundary"))).yes()&&(v_s.clone().at(ds("complete"))).yes()&&(v_s.clone().at(ds("chosen_ids"))).yes()&&(v_s.clone().at(ds("chosen")).cmp_to("In",&v_s.clone().at(ds("keys"))))){v_s.clone().at(ds("chosen"))}else{D::Nil});v_k=tmp.clone();}
v_cues.clone().method("append",vec![env.word(vec![v_raw.clone(),v_k.clone()],false)]);
if ((builtin("len",vec![v_cues.clone()]).cmp_to("GtE",&di(5)))||(v_raw.clone().cmp_to("In",&unique(vec![ds("."),ds(","),ds("?"),ds("!"),ds(";"),ds(":"),ds("…"),ds("("),ds(")"),ds("—")])))){
break;
}
}}
return v_cues.clone();
D::Nil }

// k574 L6
#[inline(never)]
pub(super) fn k574_proposal(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_key=args[0].clone();
let mut v_alt=args[1].clone();
let mut v_keys=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_nominal=D::Nil;
let mut v_old=D::Nil;
let mut v_p=D::Nil;
let mut v_q=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;

if !(((v_key.clone()).yes()&&(v_alt.clone()).yes()&&(v_key.clone().cmp_to("NotEq",&v_alt.clone()))&&(v_key.clone().cmp_to("In",&v_keys.clone()))&&(v_alt.clone().cmp_to("In",&v_keys.clone())))){
return seq(vec![seq(vec![]),ds("eksik veya aynı aday")]);
}
{let tmp=seq(vec![env.path(v_key.clone()),env.path(v_alt.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_p=parts[0].clone();v_q=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_l=parts[0].clone();v_m=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
let f_extra=|args:Vec<D>|->D {
assert!((1..=1).contains(&args.len()));
let mut v_why=args[0].clone();
return seq(vec![seq(vec![ds("ortak")]),v_why.clone()]);
D::Nil };
if (k570_pair(env,vec![v_key.clone(),v_alt.clone()])).yes(){
{let tmp=k570_decide(env,vec![v_key.clone(),v_alt.clone(),v_keys.clone(),v_left.clone(),v_right.clone()]);v_old=tmp.clone();}
if !((v_old.clone().at(ds("dar"))).yes()){
return seq(vec![seq(vec![]),v_old.clone().at(ds("reason"))]);
}
if ((v_old.clone().at(ds("direction")).cmp_to("Eq",&ds("CASE_ACC")))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_r.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_r.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_r.clone().method("starts",vec![ds("CASE_")])).yes()){
if !(((v_r.clone().method("starts",vec![ds("POSS_1_"),ds("POSS_2_")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_DAT"),ds("CASE_ACC")])).yes())){
return seq(vec![seq(vec![ds("dar")]),ds("eylem adında kişi ve dış hâl desteği yetersiz")]);
}
}
return seq(vec![seq(vec![ds("dar"),ds("iyelik"),ds("ortak")]),v_old.clone().at(ds("reason"))]);
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&!((v_p.clone().field("tags")).yes())&&!((v_q.clone().field("tags")).yes())){
if ((v_r.clone().field("form").cmp_to("Eq",&ds("ne")))&&(v_s.clone().field("p")).yes()&&(v_s.clone().field("end").cmp_to("In",&seq(vec![ds("NOUN"),ds("ADJ")])))){
return f_extra(vec![ds("soru öbeği önünde bağımsız gösterme")]);
}
if ((v_r.clone().field("raw").cmp_to("Eq",&ds(":")))&&(v_l.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_l.clone().method("starts",vec![ds("POSS_")])).yes()){
return f_extra(vec![ds("iyelikli özne ve açıklama sınırı")]);
}
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&!((v_p.clone().field("tags")).yes())&&!((v_q.clone().field("tags")).yes())){
let f_nominal=|args:Vec<D>|->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();
return db((v_w.clone().field("end").cmp_to("In",&seq(vec![ds("NOUN"),ds("PROPN")]))));
D::Nil };
if ((f_nominal(vec![v_l.clone()])).yes()&&(f_nominal(vec![v_r.clone()])).yes()&&(v_s.clone().field("form").method("startswith",vec![ds("arası")])).yes()&&(v_l.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()){
return f_extra(vec![ds("aralıkta paralel iyelik")]);
}
if ((f_nominal(vec![v_l.clone()])).yes()&&(((f_nominal(vec![v_r.clone()])).yes()&&(v_s.clone().field("form").method("startswith",vec![ds("arası")])).yes()&&(v_l.clone().field("p").field("root").cmp_to("Eq",&v_r.clone().field("p").field("root"))))||((f_nominal(vec![v_s.clone()])).yes()&&(v_u.clone().field("form").method("startswith",vec![ds("arası")])).yes()&&(v_l.clone().field("p").field("root").cmp_to("Eq",&v_s.clone().field("p").field("root")))))){
return f_extra(vec![ds("aralıkta ortak ad başı")]);
}
}
if ((v_p.clone().field("pos").cmp_to("Eq",&v_q.clone().field("pos"))&&v_q.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&!((v_p.clone().field("tags")).yes())&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_DAT")])))&&(v_p.clone().field("root").cmp_to("NotEq",&v_q.clone().field("root")))){
if ((v_r.clone().field("finite")).yes()&&(v_r.clone().field("p").field("root").cmp_to("In",&unique(vec![ds("git"),ds("gel"),ds("var"),ds("ulaş")])))&&!((v_r.clone().method("has",vec![ds("VOICE_PASS")])).yes())&&(v_r.clone().method("starts",vec![ds("AGR_1_"),ds("AGR_2_")])).yes()&&(v_l.clone().field("pos").cmp_to("NotEq",&ds("DET")))&&!((v_m.clone().method("has",vec![ds("CASE_GEN")])).yes())){
return f_extra(vec![ds("birinci veya ikinci kişi hareket yükleminde yönelme")]);
}
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&!((v_q.clone().field("tags")).yes())&&(ds("TAM_AOR").cmp_to("In",&v_p.clone().field("tags")))){
if ((db(({let mut found=false;'search:loop{for item in v_left.clone().iter(){let v_w=item;if ((v_w.clone().field("p")).yes()&&(v_w.clone().field("p").field("root").cmp_to("Eq",&v_q.clone().field("root")))&&(v_w.clone().field("pos").cmp_to("Eq",&ds("CONJ"))))==true{found=true;break 'search;}}break;}found}))).yes()&&(db(({let mut found=false;'search:loop{for item in v_left.clone().iter(){let v_w=item;if (v_w.clone().method("has",vec![ds("CASE_ABL")])).yes()==true{found=true;break 'search;}}break;}found}))).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().iter(){let v_w=item;if (v_w.clone().method("has",vec![ds("CASE_ABL")])).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return f_extra(vec![ds("iki ayrılma öbeğinde yinelenen bağlaç")]);
}
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&!((v_p.clone().field("tags")).yes())&&!((v_q.clone().field("tags")).yes())){
if ((v_r.clone().field("part")).yes()&&(v_r.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADV")))&&!((v_r.clone().method("has",vec![ds("CASE_GEN")])).yes())){
return f_extra(vec![ds("zarf dizisi ve edilgen sıfat-fiil")]);
}
if ((v_r.clone().field("part")).yes()&&(v_r.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_r.clone().method("starts",vec![ds("POSS_")])).yes()&&!((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes())){
return f_extra(vec![ds("zaman yan cümlesi önünde zarf")]);
}
}
return seq(vec![seq(vec![]),ds("mevcut seçim")]);
D::Nil }

// k575 L6
#[inline(never)]
pub(super) fn k575_decision(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_key=args[0].clone();
let mut v_alt=args[1].clone();
let mut v_keys=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_head=D::Nil;
let mut v_l=D::Nil;
let mut v_old=D::Nil;
let mut v_p=D::Nil;
let mut v_q=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_tail=D::Nil;
let mut v_u=D::Nil;
let mut v_why=D::Nil;
{let tmp=k574_proposal(env,vec![v_key.clone(),v_alt.clone(),v_keys.clone(),v_left.clone(),v_right.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_old=parts[0].clone();v_why=parts[1].clone();}
if ((ds("iyelik").cmp_to("In",&v_old.clone()))||(ds("ortak").cmp_to("NotIn",&v_old.clone()))){
return seq(vec![seq(vec![]),ds("taban"),v_why.clone()]);
}
{let tmp=seq(vec![env.path(v_key.clone()),env.path(v_alt.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_p=parts[0].clone();v_q=parts[1].clone();}
{let tmp=(if (v_left.clone()).yes(){v_left.clone().at(di(0))}else{env.word(vec![],false)});v_l=tmp.clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
if (seq(vec![v_p.clone().field("pos"),v_q.clone().field("pos")]).cmp_to("In",&seq(vec![seq(vec![ds("DET"),ds("PRON")]),seq(vec![ds("NOUN"),ds("NOUN")])]))){
return seq(vec![seq(vec![ds("temkinli"),ds("baglam")]),(if (v_p.clone().field("pos").cmp_to("Eq",&ds("DET"))){ds("gösterme")}else{ds("yönelme")}),v_why.clone()]);
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("CONJ")))){
if ((v_l.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().field("form").method("startswith",vec![ds("arası")])).yes()&&!((v_l.clone().method("starts",vec![ds("CASE_")])).yes())&&!((v_r.clone().method("starts",vec![ds("CASE_")])).yes())){
return seq(vec![seq(vec![ds("temkinli"),ds("baglam")]),ds("paralel iyelik"),v_why.clone()]);
}
if (v_s.clone().field("form").method("startswith",vec![ds("arası")])).yes(){
{let tmp=seq(vec![v_r.clone(),v_s.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_head=parts[0].clone();v_tail=parts[1].clone();}
}else{
if ((v_r.clone().field("end").cmp_to("In",&seq(vec![ds("ADJ"),ds("ADV")])))&&(v_u.clone().field("form").method("startswith",vec![ds("arası")])).yes()){
{let tmp=seq(vec![v_s.clone(),v_u.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_head=parts[0].clone();v_tail=parts[1].clone();}
}else{
return seq(vec![seq(vec![]),ds("aralık"),ds("öbek sınırı veya araya giren sözcük belirsiz")]);
}
}
if ((v_l.clone().field("p")).yes()&&(v_head.clone().field("p")).yes()&&(v_l.clone().field("pos").cmp_to("Eq",&v_head.clone().field("pos"))&&v_head.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_l.clone().field("end").cmp_to("Eq",&v_head.clone().field("end"))&&v_head.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_l.clone().field("p").field("root").cmp_to("Eq",&v_head.clone().field("p").field("root")))&&(v_l.clone().field("p").field("chain").cmp_to("Eq",&v_head.clone().field("p").field("chain")))&&(v_l.clone().method("starts",vec![ds("VN_"),ds("INF_")])).yes()&&!((v_l.clone().method("starts",vec![ds("CASE_"),ds("POSS_")])).yes())&&(v_tail.clone().method("has",vec![ds("CASE_LOC")])).yes()){
return seq(vec![seq(vec![ds("baglam")]),ds("aralık"),ds("aynı eylem adı, aynı çekim ve bulunma hâlli aralık")]);
}
return seq(vec![seq(vec![]),ds("aralık"),ds("ortak başta eş biçimli eylem adı kanıtı yok")]);
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("ADV")))){
if (v_r.clone().method("has",vec![ds("VOICE_PASS")])).yes(){
return seq(vec![seq(vec![]),ds("sıfat–zarf"),ds("edilgen çatı, zarf için ek kanıt gerekli")]);
}
if ((v_r.clone().field("p")).yes()&&(v_r.clone().field("p").field("root").cmp_to("In",&unique(vec![ds("ol"),ds("i"),ds("bulun"),ds("kal"),ds("görün")])))){
return seq(vec![seq(vec![]),ds("sıfat–zarf"),ds("sıfat yüklemi olasılığı")]);
}
if ((v_r.clone().field("part")).yes()&&(v_r.clone().method("has",vec![ds("PART_DIK")])).yes()&&(v_r.clone().field("tags").cut(di(-di(1).num()),D::Nil).cmp_to("Eq",&seq(vec![ds("CASE_LOC")])))&&(v_r.clone().method("starts",vec![ds("POSS_")])).yes()&&!((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes())){
return seq(vec![seq(vec![ds("baglam")]),ds("sıfat–zarf"),ds("etken zaman yan cümlesi")]);
}
return seq(vec![seq(vec![]),ds("sıfat–zarf"),ds("zaman yan cümlesi desteği eksik")]);
}
return seq(vec![seq(vec![]),ds("diğer"),ds("ek bağlam yok")]);
D::Nil }

// i576 L12
#[inline(never)]
pub(super) fn i576_word(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_text=args[0].clone();
let mut v_u=args[1].clone();
let mut v_s=args[2].clone();
let mut v_good=D::Nil;
{let tmp=({let lhs=v_s.clone().at(ds("boundary"));if !lhs.yes(){lhs}else{({let lhs=v_s.clone().at(ds("complete"));if !lhs.yes(){lhs}else{({let lhs=v_s.clone().at(ds("chosen_ids"));if !lhs.yes(){lhs}else{db((v_s.clone().at(ds("chosen")).cmp_to("In",&v_s.clone().at(ds("keys")))))}})}})}});v_good=tmp.clone();}
return env.word(vec![v_text.clone().cut(v_u.clone().field("start"),v_u.clone().field("end")),(if (v_good.clone()).yes(){v_s.clone().at(ds("chosen"))}else{D::Nil}),(if (v_good.clone()).yes(){builtin("tuple",vec![v_s.clone().at(ds("keys"))])}else{seq(vec![])})],false);
D::Nil }

// i576 L16
#[inline(never)]
pub(super) fn i576_context(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_units=args[0].clone();
let mut v_words=args[1].clone();
let mut v_i=args[2].clone();
let mut v_step=args[3].clone();
let mut v_g=D::Nil;
let mut v_j=D::Nil;
let mut v_v=D::Nil;
let mut v_window=D::Nil;
{let tmp=seq(vec![]);v_window=tmp.clone();}
{let tmp=v_units.clone().at(v_i.clone()).field("group");v_g=tmp.clone();}
for row in builtin("range",vec![v_i.clone().plus(v_step.clone()),(if (v_step.clone().cmp_to("Gt",&di(0))){builtin("len",vec![v_units.clone()])}else{di(-di(1).num())}),v_step.clone()]).iter(){v_j=row;{
{let tmp=v_words.clone().at(v_j.clone());v_v=tmp.clone();}
if (v_units.clone().at(v_j.clone()).field("kind").cmp_to("Eq",&ds("LAYOUT"))){
if !((db(({let mut found=true;'search:loop{for item in v_v.clone().field("raw").iter(){let v_c=item;if (v_c.clone().cmp_to("In",&ds(" \t ")))==false{found=false;break 'search;}}break;}found}))).yes()){
break;
}
continue;
}
if ((v_g.clone().cmp_to("Is",&D::Nil))||(v_g.clone().cmp_to("NotEq",&v_units.clone().at(v_j.clone()).field("group")))){
break;
}
v_window.clone().method("append",vec![v_j.clone()]);
if ((builtin("len",vec![v_window.clone()]).cmp_to("Eq",&di(7)))||(v_v.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds(","),ds("!"),ds("?"),ds("…"),ds(":"),ds(";"),ds("("),ds(")"),ds("—")])))){
break;
}
}}
return v_window.clone();
D::Nil }

// i576 L32
#[inline(never)]
pub(super) fn i576_parallel(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_units=args[0].clone();
let mut v_words=args[1].clone();
let mut v_L=args[2].clone();
let mut v_R=args[3].clone();
let mut v_earlier=D::Nil;
let mut v_first=D::Nil;
let mut v_last=D::Nil;
let mut v_obj=D::Nil;
if ((builtin("len",vec![v_L.clone()]).cmp_to("NotEq",&di(2)))||(v_words.clone().at(v_L.clone().at(di(1))).field("raw").cmp_to("NotEq",&ds(",")))||!((v_R.clone()).yes())){
return db(false);
}
{let tmp=i576_context(env,vec![v_units.clone(),v_words.clone(),v_L.clone().at(di(1)),di(-di(1).num())]);v_earlier=tmp.clone();}
if (builtin("len",vec![v_earlier.clone()]).cmp_to("Lt",&di(2))){
return db(false);
}
{let tmp=seq(vec![v_words.clone().at(v_earlier.clone().at(di(0))),v_words.clone().at(v_earlier.clone().at(di(1))),v_words.clone().at(v_R.clone().at(di(0)))]);let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_first=parts[0].clone();v_obj=parts[1].clone();v_last=parts[2].clone();}
return builtin("bool",vec![({let lhs=v_first.clone().field("finite");if !lhs.yes(){lhs}else{({let lhs=v_last.clone().field("finite");if !lhs.yes(){lhs}else{({let lhs=db((v_first.clone().field("key").cmp_to("Eq",&v_last.clone().field("key"))));if !lhs.yes(){lhs}else{({let lhs=db(!((v_first.clone().method("has",vec![ds("VOICE_PASS")])).yes()));if !lhs.yes(){lhs}else{({let lhs=v_obj.clone().method("possible",vec![ds("NOUN"),ds("CASE_ACC")]);if !lhs.yes(){lhs}else{db((v_words.clone().at(v_L.clone().at(di(0))).field("end").cmp_to("In",&unique(vec![ds("ADJ"),ds("NOUN"),ds("PROPN"),ds("PRON")]))))}})}})}})}})}})]);
D::Nil }

// k576 L23
#[inline(never)]
pub(super) fn k576_decide(env:&Frame,args:Vec<D>)->D {
assert!((4..=6).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_alt=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_same_ids=args.get(4).cloned().unwrap_or_else(|| db(false));
let mut v_parallel=args.get(5).cloned().unwrap_or_else(|| db(false));
let mut v_head=D::Nil;
let mut v_i=D::Nil;
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_n=D::Nil;
let mut v_p=D::Nil;
let mut v_q=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_seen=D::Nil;
let mut v_tail=D::Nil;
let mut v_u=D::Nil;
let mut v_v=D::Nil;

let f_keep=|args:Vec<D>|->D {
assert!((1..=1).contains(&args.len()));
let mut v_reason=args[0].clone();
return seq(vec![seq(vec![]),v_reason.clone()]);
D::Nil };
if !(((v_t.clone().field("key")).yes()&&(v_alt.clone()).yes()&&(v_t.clone().field("key").cmp_to("NotEq",&v_alt.clone()))&&(v_t.clone().field("key").cmp_to("In",&v_t.clone().field("keys")))&&(v_alt.clone().cmp_to("In",&v_t.clone().field("keys"))))){
return f_keep(vec![ds("geçersiz aday çifti")]);
}
{let tmp=seq(vec![v_t.clone().field("p"),env.path(v_alt.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_p=parts[0].clone();v_q=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_l=parts[0].clone();v_m=parts[1].clone();v_n=parts[2].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
if (v_same_ids.clone()).yes(){
if ((v_p.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_t.clone().field("part")).yes()){
for row in v_right.clone().cut(D::Nil,di(4)).iter(){v_head=row;{
if (v_head.clone().field("nominal")).yes(){
return f_keep(vec![ds("aynı kimlikler, sağda olası ad başı, kaynak okumasını incele")]);
}
if (v_head.clone().field("end").cmp_to("NotIn",&unique(vec![ds("NUM"),ds("ADJ"),ds("DET"),ds("ADV")]))){
break;
}
}}
}
return f_keep(vec![ds("aynı fiziksel kimlikler, çözümlemeyi ayrı incele")]);
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_t.clone().method("has",vec![ds("TAM_AOR")])).yes()&&!((v_q.clone().field("tags")).yes())){
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_left.clone()]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_i=parts[0].clone();let v_v=parts[1].clone();if !(((v_v.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_v.clone().field("form").cmp_to("Eq",&v_t.clone().field("form"))))){continue;}buf.push(v_i.clone());}seq(buf)}),D::Nil]);v_seen=tmp.clone();}
if ((v_seen.clone().cmp_to("IsNot",&D::Nil))&&(v_seen.clone().cmp_to("Gt",&di(0)))&&(db(({let mut found=false;'search:loop{for item in v_left.clone().cut(D::Nil,v_seen.clone()).iter(){let v_v=item;if (v_v.clone().method("has",vec![ds("CASE_ABL")])).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
for row in builtin("enumerate",vec![v_right.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_i=parts[0].clone();v_v=parts[1].clone();{
if ((v_v.clone().field("abl")).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(v_i.clone().plus(di(1)),D::Nil).iter(){let v_z=item;if (v_z.clone().field("finite")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![(if (v_v.clone().method("has",vec![ds("CASE_ABL")])).yes(){seq(vec![ds("yapisal"),ds("genis")])}else{seq(vec![ds("genis")])}),ds("yinelenen bağlaç ve iki ayrılma öbeği")]);
}
}}
}
return f_keep(vec![ds("bağlaçta ikinci öbek veya yüklem eksik")]);
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("DET")))){
if (v_r.clone().field("raw").cmp_to("In",&unique(vec![ds(","),ds(":"),ds(";"),ds(".")]))){
return f_keep(vec![ds("noktalama öbek sınırı, belirleyici için baş yok")]);
}
return f_keep(vec![ds("zamir yerine belirleyici için bağımsız kanıt yok")]);
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&!((v_p.clone().field("tags")).yes())&&!((v_q.clone().field("tags")).yes())){
if ((v_r.clone().field("finite")).yes()&&(v_r.clone().method("has",vec![ds("TAM_EVID")])).yes()&&(v_r.clone().method("possible",vec![ds("VERB"),ds("PART_MIS")])).yes()&&(v_s.clone().field("nominal")).yes()&&(v_s.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_u.clone().field("raw").cmp_to("In",&unique(vec![ds("!"),ds("?"),ds("."),ds("…")])))){
return seq(vec![seq(vec![ds("genis")]),ds("çekimli ve sıfat-fiil rakipleri, iyelikli yüklem adı")]);
}
return f_keep(vec![ds("gösterme öbeği belirsiz")]);
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("CONJ")))){
if ((v_l.clone().field("pos").cmp_to("Eq",&v_r.clone().field("pos"))&&v_r.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&!((v_l.clone().field("tags")).yes())&&!((v_r.clone().field("tags")).yes())&&(v_l.clone().field("p").field("root").cmp_to("NotEq",&v_r.clone().field("p").field("root")))&&(v_s.clone().field("p")).yes()&&(v_s.clone().field("p").field("root").cmp_to("Eq",&ds("ara")))&&(v_s.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_LOC")])).yes()&&((v_u.clone().field("pos").cmp_to("Eq",&ds("NUM")))||(v_u.clone().field("raw").cut(D::Nil,di(1)).method("isdigit",vec![])).yes())){
return seq(vec![seq(vec![ds("genis")]),ds("iki yalın ad, bulunma hâlli aralık ve nicelik")]);
}
return f_keep(vec![ds("aralık için dengeli iki ad veya nicelik eksik")]);
}
if ((k570_pair(env,vec![v_t.clone().field("key"),v_alt.clone()])).yes()&&(v_q.clone().field("tags").at(di(-di(1).num())).cmp_to("Eq",&ds("CASE_ACC")))){
if ((v_r.clone().field("pos").cmp_to("NotEq",&ds("VERB")))||(v_r.clone().method("has",vec![ds("VOICE_PASS")])).yes()||(v_r.clone().field("p").field("root").cmp_to("In",&unique(vec![ds("ol"),ds("bulun"),ds("kal"),ds("i"),ds("gel"),ds("git")])))){
return f_keep(vec![ds("etken nesne bağlantısı yok, tamlama olasılığını koru")]);
}
if (db(({let mut found=false;'search:loop{for item in v_left.clone().cut(D::Nil,di(3)).iter(){let v_v=item;if (v_v.clone().method("has",vec![ds("CASE_GEN")])).yes()==true{found=true;break 'search;}}break;}found}))).yes(){
return f_keep(vec![ds("yakın tamlayan")]);
}
if ((v_r.clone().field("finite")).yes()&&(v_parallel.clone()).yes()){
return seq(vec![seq(vec![ds("yapisal"),ds("genis")]),ds("virgülün iki yanında aynı çekimli yüklem")]);
}
if ((v_r.clone().field("finite")).yes()&&(v_m.clone().field("form").cmp_to("Eq",&ds("en")))&&(v_m.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_l.clone().method("possible",vec![ds("ADJ")])).yes()&&(v_n.clone().method("has",vec![ds("CASE_DAT")])).yes()&&!((v_l.clone().method("starts",vec![ds("CASE_")])).yes())){
return seq(vec![seq(vec![ds("yapisal"),ds("genis")]),ds("yönelme öbeği, üstünlük derecesi ve etken yüklem")]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_r.clone().method("has",vec![ds("CONV_IP")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(1),di(4)).iter(){let v_v=item;if ((v_v.clone().field("finite")).yes()&&(v_v.clone().method("has",vec![ds("TAM_IMP")])).yes())==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![seq(vec![ds("genis")]),ds("sıralı öbek, bağlayıcı zarf-fiil ve emir")]);
}
if ((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_l.clone().method("possible",vec![ds("NOUN"),ds("POSS_3_SING")])).yes()&&(v_r.clone().field("finite")).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_s.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_u.clone().field("finite")).yes()){
return seq(vec![seq(vec![ds("genis")]),ds("solda iyelik rakibi ve iki ayrı nesne-yüklem zinciri")]);
}
return f_keep(vec![ds("iyeliği kaldıracak bağımsız nesne kanıtı yok")]);
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&!((v_p.clone().field("tags")).yes())&&!((v_q.clone().field("tags")).yes())){
if ((v_r.clone().field("form").cmp_to("Eq",&v_t.clone().field("form")))||(v_l.clone().field("form").cmp_to("Eq",&v_t.clone().field("form")))){
{let tmp=(if (v_r.clone().field("form").cmp_to("Eq",&v_t.clone().field("form"))){v_right.clone().cut(di(1),D::Nil)}else{v_right.clone()});v_tail=tmp.clone();}
for row in builtin("enumerate",vec![v_tail.clone().cut(D::Nil,di(4))]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_i=parts[0].clone();v_v=parts[1].clone();{
if ((v_i.clone()).yes()&&(v_v.clone().field("part")).yes()&&(v_v.clone().method("has",vec![ds("PART_AN")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_tail.clone().cut(v_i.clone().plus(di(1)),v_i.clone().plus(di(3))).iter(){let v_w=item;if (v_w.clone().field("nominal")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![seq(vec![ds("genis")]),ds("ikileme, aradaki öbek ve sıfat-fiil başı")]);
}
}}
return f_keep(vec![ds("ikilemenin eylem bağı yetersiz")]);
}
if ((v_r.clone().field("part")).yes()&&(v_r.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_r.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_s.clone().field("finite")).yes()&&((v_l.clone().field("pos").cmp_to("Eq",&ds("ADP")))||(v_l.clone().field("nominal")).yes())&&((v_r.clone().method("has",vec![ds("POLARITY_NEG")])).yes()||(v_r.clone().method("has",vec![ds("ABILITY")])).yes())){
return seq(vec![seq(vec![ds("yapisal"),ds("genis")]),ds("belirtmeli yan cümlede yeterlik veya olumsuzluk ve ana yüklem")]);
}
if ((v_r.clone().field("part")).yes()&&(v_r.clone().method("has",vec![ds("PART_DIK")])).yes()&&(v_r.clone().method("starts",vec![ds("POSS_1_"),ds("POSS_2_")])).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_u.clone().field("nominal")).yes()&&!((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes())){
return seq(vec![seq(vec![ds("yapisal"),ds("genis")]),ds("kişili sıfat-fiil ile belirleyicinin ardından açık ad başı")]);
}
if ((v_r.clone().field("finite")).yes()&&(v_r.clone().method("starts",vec![ds("AGR_2_")])).yes()&&(v_l.clone().method("starts",vec![ds("CONV_")])).yes()&&(v_s.clone().method("has",vec![ds("REL_KI_ADJ")])).yes()){
return seq(vec![seq(vec![ds("yapisal"),ds("genis")]),ds("zarf-fiil ve ikinci kişi yüklemi ardından ilgi sıfatı")]);
}
if ((v_r.clone().field("part")).yes()&&(v_r.clone().method("has",vec![ds("PART_AN")])).yes()&&(v_s.clone().field("nominal")).yes()&&(v_s.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&!((v_r.clone().method("has",vec![ds("VOICE_PASS")])).yes())&&!((v_left.clone()).yes())){
return seq(vec![seq(vec![ds("genis")]),ds("öbek başı, etken sıfat-fiil ve çoğul ad")]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_r.clone().field("finite")).yes()&&(v_r.clone().method("has",vec![ds("TAM_EVID")])).yes()&&(v_r.clone().method("possible",vec![ds("VERB"),ds("PART_MIS")])).yes()&&(v_s.clone().field("nominal")).yes()&&(v_s.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_u.clone().field("pos").cmp_to("Eq",&ds("CONJ")))){
return seq(vec![seq(vec![ds("genis")]),ds("zarf ardından öğrenilen geçmiş ve sıfat-fiil rakibi, sıralı öbek")]);
}
return f_keep(vec![ds("sıfat ve tarz zarfı için ek kanıt yetersiz")]);
}
return f_keep(vec![ds("diğer aday ayrımı")]);
D::Nil }

// i576 L43
#[inline(never)]
pub(super) fn i576_require_both(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_trace=args[0].clone();
let mut v_links=args[1].clone();
let mut v_a=D::Nil;
let mut v_b=D::Nil;
let mut v_group=D::Nil;
let mut v_j=D::Nil;
let mut v_neighbors=D::Nil;
let mut v_pending=D::Nil;
let mut v_shared=D::Nil;
{let tmp=dict(vec![]);v_neighbors=tmp.clone();}
for row in v_links.clone().iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_a=parts[0].clone();v_b=parts[1].clone();{
v_neighbors.clone().method("setdefault",vec![v_a.clone(),builtin("set",vec![])]).method("add",vec![v_b.clone()]);
v_neighbors.clone().method("setdefault",vec![v_b.clone(),builtin("set",vec![])]).method("add",vec![v_a.clone()]);
}}
while (v_neighbors.clone()).yes(){
{let tmp=builtin("set",vec![]);v_group=tmp.clone();}
{let tmp=unique(vec![builtin("next",vec![builtin("iter",vec![v_neighbors.clone()])])]);v_pending=tmp.clone();}
while (v_pending.clone()).yes(){
{let tmp=v_pending.clone().method("pop",vec![]);v_j=tmp.clone();}
v_group.clone().method("add",vec![v_j.clone()]);
v_pending.clone().extend_by(vec![(D::Nil,v_neighbors.clone().method("pop",vec![v_j.clone()]).minus(v_group.clone()))]);
}
{let tmp=({let mut buf=Vec::new();for item in seq(vec![ds("yapisal"),ds("genis")]).iter(){let v_k=item;if !((db(({let mut found=true;'search:loop{for item in v_group.clone().iter(){let v_j=item;if (v_k.clone().cmp_to("In",&v_trace.clone().method("get",vec![v_j.clone(),dict(vec![])]).method("get",vec![ds("arms"),seq(vec![])])))==false{found=false;break 'search;}}break;}found}))).yes()){continue;}buf.push(v_k.clone());}seq(buf)});v_shared=tmp.clone();}
for row in v_group.clone().iter(){v_j=row;{
if ((v_j.clone().cmp_to("In",&v_trace.clone()))&&(builtin("set",vec![v_trace.clone().at(v_j.clone()).at(ds("arms"))]).cmp_to("NotEq",&builtin("set",vec![v_shared.clone()])))){
{let tmp=v_shared.clone();v_trace.clone().at(v_j.clone()).put(ds("arms"),tmp.clone());}
{let tmp=ds("ikilemenin iki parçası birlikte doğrulanmadı");v_trace.clone().at(v_j.clone()).put(ds("why"),tmp.clone());}
}
}}
}
D::Nil }

// k577 L14
#[inline(never)]
pub(super) fn k577_separate(env:&Frame,args:Vec<D>)->D {
assert!((7..=7).contains(&args.len()));
let mut v_raw=args[0].clone();
let mut v_key=args[1].clone();
let mut v_alt=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_votes=args[5].clone();
let mut v_same_ids=args[6].clone();

if (ds("yapisal").cmp_to("In",&v_votes.clone())){
return seq(vec![seq(vec![]),ds("yapısal taban")]);
}
if ((v_same_ids.clone()).yes()||(ds("genis").cmp_to("NotIn",&v_votes.clone()))){
return seq(vec![seq(vec![]),ds("değişmedi")]);
}
if (k577_repeated(env,vec![v_raw.clone(),v_key.clone(),v_alt.clone(),v_left.clone(),v_right.clone()])).yes(){
return seq(vec![seq(vec![ds("ikileme")]),ds("yalnız ikileme kontrolü")]);
}
return seq(vec![seq(vec![ds("ek")]),ds("ikileme dışı ek kanıt")]);
D::Nil }

// k578 L109
#[inline(never)]
pub(super) fn k578_compare(env:&Frame,args:Vec<D>)->D {
assert!((5..=6).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_candidates=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_counts=args[4].clone();
let mut v_protected=args.get(5).cloned().unwrap_or_else(|| db(false));
let mut v_arms=D::Nil;
let mut v_base=D::Nil;
let mut v_best=D::Nil;
let mut v_grade=D::Nil;
let mut v_k=D::Nil;
let mut v_ranked=D::Nil;
let mut v_reason=D::Nil;
let mut v_result=D::Nil;
let mut v_top=D::Nil;
let mut v_v=D::Nil;
let mut v_why=D::Nil;

{let tmp=seq(vec![]);v_ranked=tmp.clone();}
for row in v_candidates.clone().iter(){v_v=row;{
{let tmp=v_v.clone().at(ds("key"));v_k=tmp.clone();}
{let tmp=k578_evidence(env,vec![v_t.clone(),v_k.clone(),v_left.clone(),v_right.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_grade=parts[0].clone();v_reason=parts[1].clone();}
v_ranked.clone().method("append",vec![dict(vec![(D::Nil,v_v.clone()),(ds("grade"),v_grade.clone()),(ds("reason"),v_reason.clone()),(ds("train"),v_counts.clone().method("get",vec![v_k.clone(),di(0)])),(ds("difference"),k578_difference(env,vec![v_t.clone().field("p"),env.path(v_k.clone())]))])]);
}}
v_ranked.clone().rank();
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in v_ranked.clone().iter(){let v_x=item;if !((v_x.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))){continue;}buf.push(v_x.clone());}seq(buf)})]);v_base=tmp.clone();}
{let tmp=v_ranked.clone().at(di(0));v_best=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_ranked.clone().iter(){let v_v=item;if !((v_v.clone().at(ds("grade")).cmp_to("Eq",&v_best.clone().at(ds("grade"))))){continue;}buf.push(v_v.clone());}seq(buf)});v_top=tmp.clone();}
{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("choices"),v_ranked.clone()),(ds("grade"),v_best.clone().at(ds("grade"))),(ds("tied"),builtin("len",vec![v_top.clone()])),(ds("base_grade"),v_base.clone().at(ds("grade")))]);v_result=tmp.clone();}
if (v_protected.clone()).yes(){
{let tmp=ds("önceki ek seçim sabit");v_why=tmp.clone();}
}else{
if (db(({let mut found=false;'search:loop{for item in seq(vec![v_left.clone(),v_right.clone()]).iter(){let v_side=item;if ((v_side.clone()).yes()&&(v_side.clone().at(di(0)).field("form").cmp_to("Eq",&v_t.clone().field("form"))))==true{found=true;break 'search;}}break;}found}))).yes(){
{let tmp=ds("bitişik ikileme ayrı kontrol");v_why=tmp.clone();}
}else{
if (builtin("len",vec![v_top.clone()]).cmp_to("NotEq",&di(1))){
{let tmp=ds("eşit kanıt");v_why=tmp.clone();}
}else{
if (v_best.clone().cmp_to("Is",&v_base.clone())){
{let tmp=ds("taban önde");v_why=tmp.clone();}
}else{
if (v_best.clone().at(ds("grade")).cmp_to("Lt",&di(2))){
{let tmp=ds("kanıt zayıf");v_why=tmp.clone();}
}else{
if (builtin("len",vec![v_best.clone().at(ds("paths"))]).cmp_to("NotEq",&di(1))){
{let tmp=ds("tekil kodlanabilir yol yok");v_why=tmp.clone();}
}else{
if (v_best.clone().at(ds("paths")).at(di(0)).cmp_to("In",&v_base.clone().at(ds("paths")))){
{let tmp=ds("aynı fiziksel kimlik");v_why=tmp.clone();}
}else{
{let tmp=v_best.clone().at(ds("reason"));v_why=tmp.clone();}
{let tmp=(if ((v_best.clone().at(ds("grade")).cmp_to("Eq",&di(3)))&&(v_ranked.clone().at(di(1)).at(ds("grade")).cmp_to("LtE",&di(1)))){builtin("list",vec![seq(vec![ds("dar"),ds("genis")])])}else{seq(vec![ds("genis")])});v_arms=tmp.clone();}
v_result.clone().extend_by(vec![(ds("arms"),v_arms.clone()),(ds("alt"),v_best.clone().at(ds("key"))),(ds("ids"),v_best.clone().at(ds("paths")).at(di(0)))]);
}
}
}
}
}
}
}
return dict(vec![(D::Nil,v_result.clone()),(ds("why"),v_why.clone())]);
D::Nil }

// k579 L28
#[inline(never)]
pub(super) fn k579_decide(env:&Frame,args:Vec<D>)->D {
assert!((6..=6).contains(&args.len()));
let mut v_key=args[0].clone();
let mut v_alt=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_before=args[4].clone();
let mut v_after=args[5].clone();
let mut v_cond=D::Nil;
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_p=D::Nil;
let mut v_paired=D::Nil;
let mut v_q=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_shared=D::Nil;
let mut v_terminal=D::Nil;
{let tmp=seq(vec![env.path(v_key.clone()),env.path(v_alt.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_p=parts[0].clone();v_q=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_l=parts[0].clone();v_m=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_r=parts[0].clone();v_s=parts[1].clone();}
let f_vote=|args:Vec<D>|->D {
assert!((3..=5).contains(&args.len()));
let mut v_arms=args[0].clone();
let mut v_family=args[1].clone();
let mut v_reason=args[2].clone();
let mut v_paired=args.get(3).cloned().unwrap_or_else(|| db(false));
let mut v_shared=args.get(4).cloned().unwrap_or_else(|| seq(vec![]));
return dict(vec![(ds("arms"),builtin("list",vec![v_arms.clone()])),(ds("family"),v_family.clone()),(ds("reason"),v_reason.clone()),(ds("paired"),v_paired.clone()),(ds("shared"),builtin("list",vec![v_shared.clone()]))]);
D::Nil };
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(ds("COP_COND").cmp_to("In",&v_p.clone().field("tags")))){
{let tmp=k579_question(env,vec![v_before.clone(),v_after.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_paired=parts[0].clone();v_shared=parts[1].clone();}
if (v_shared.clone()).yes(){
return f_vote(vec![seq(vec![ds("baglam"),ds("soru")]),ds("seçenek"),ds("iki soru odağı ve tekrarlanan öbek"),db(true),v_shared.clone()]);
}
if (v_paired.clone()).yes(){
return f_vote(vec![seq(vec![ds("soru")]),ds("seçenek"),ds("iki soru odağı var, ortak öbek yok"),db(true)]);
}
return f_vote(vec![seq(vec![]),ds("seçenek"),ds("iki taraflı soru kanıtı eksik")]);
}
if ((v_p.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("PRON")))){
if ((v_r.clone().field("finite")).yes()&&((v_r.clone().method("has",vec![ds("TAM_COND"),ds("COP_COND")])).yes()||(v_r.clone().method("possible",vec![ds("NOUN")])).yes())){
return f_vote(vec![seq(vec![]),ds("gösterme"),ds("sağdaki koşul veya ad okuması belirsiz")]);
}
if ((v_r.clone().field("finite")).yes()&&!(((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_s.clone().field("raw").cmp_to("In",&seq(vec![ds("."),ds("!"),ds("?")])))))){
return f_vote(vec![seq(vec![]),ds("gösterme"),ds("çekimli fiil yanında bağımsız nesne ve son sınır eksik")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_p.clone().field("pos").cmp_to("In",&seq(vec![ds("ADJ"),ds("ADV")])))){
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("NUM")))||(v_l.clone().field("raw").cut(D::Nil,di(1)).method("isdigit",vec![])).yes()){
return f_vote(vec![seq(vec![]),ds("miktar"),ds("sayıdan sonra miktar nitelemesi")]);
}
if ((v_l.clone().method("has",vec![ds("CONV_MADAN")])).yes()||((v_l.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_l.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_ABL")])).yes())){
return f_vote(vec![seq(vec![ds("baglam"),ds("soru")]),ds("zaman"),ds("eylem adı ve ayrılma ya da olumsuz zarf-fiil")]);
}
return f_vote(vec![seq(vec![]),ds("zaman"),ds("yalnız ayrılma hâli zaman bağına yetmiyor")]);
}
if ((v_p.clone().field("pos").cmp_to("Eq",&v_q.clone().field("pos"))&&v_q.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(ds("POSS_3_SING").cmp_to("In",&v_p.clone().field("tags")))&&(ds("POSS_2_SING").cmp_to("In",&v_q.clone().field("tags")))){
if ((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_m.clone().method("has",vec![ds("CASE_GEN")])).yes()){
return f_vote(vec![seq(vec![]),ds("iyelik"),ds("ardışık iki tamlayanın kapsamı belirsiz")]);
}
if ((ds("CASE_DAT").cmp_to("In",&v_q.clone().field("tags")))&&(v_r.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_r.clone().method("has",vec![ds("AGR_2_SING")])).yes()){
if ((v_l.clone().method("has",vec![ds("TAM_IMP")])).yes()||(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(1),di(3)).iter(){let v_w=item;if (v_w.clone().field("finite")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return f_vote(vec![seq(vec![]),ds("emir"),ds("komşu emir veya aktarım yüklemi")]);
}
{let tmp=({let lhs=v_l.clone().method("has",vec![ds("TAM_COND"),ds("COP_COND")]);if lhs.yes(){lhs}else{({let lhs=db(!((v_l.clone().field("key")).yes()));if !lhs.yes(){lhs}else{v_l.clone().field("form").method("endswith",vec![seq(vec![ds("yorsa"),ds("dıysa"),ds("diyse"),ds("duysa"),ds("düyse")])])}})}});v_cond=tmp.clone();}
{let tmp=({let lhs=db((builtin("len",vec![v_right.clone()]).cmp_to("Eq",&di(1))));if lhs.yes(){lhs}else{db((v_s.clone().field("raw").cmp_to("In",&seq(vec![ds("."),ds("!"),ds("?"),ds("…")]))))}});v_terminal=tmp.clone();}
if ((v_cond.clone()).yes()&&(v_terminal.clone()).yes()){
return f_vote(vec![seq(vec![ds("baglam"),ds("soru")]),ds("emir"),ds("koşul ardından öbek sonunda tekil emir")]);
}
return f_vote(vec![seq(vec![]),ds("emir"),ds("emrin kişisi sahip için tek başına yetersiz")]);
}
}
return f_vote(vec![seq(vec![ds("baglam"),ds("soru")]),ds("diğer"),ds("önceki bağlam desteğini koru")]);
D::Nil }

// k580 L80
#[inline(never)]
pub(super) fn k580_decision(env:&Frame,args:Vec<D>)->D {
assert!((8..=8).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_before=args[4].clone();
let mut v_after=args[5].clone();
let mut v_paths=args[6].clone();
let mut v_base_paths=args[7].clone();
let mut v_mode=D::Nil;
let mut v_reason=D::Nil;
let mut v_shared=D::Nil;
let mut v_support=D::Nil;
{let tmp=k580_evidence(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone(),v_before.clone(),v_after.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_support=parts[0].clone();v_reason=parts[1].clone();}
{let tmp=db(({let mut found=false;'search:loop{for item in v_paths.clone().iter(){let v_ids=item;if (v_ids.clone().cmp_to("In",&v_base_paths.clone()))==true{found=true;break 'search;}}break;}found}));v_shared=tmp.clone();}
if (v_shared.clone()).yes(){
{let tmp=ds("ortak kimlik");v_mode=tmp.clone();}
}else{
if ((builtin("len",vec![v_paths.clone()]).cmp_to("NotEq",&di(1)))||!((v_paths.clone().at(di(0))).yes())){
{let tmp=ds("tekil fiziksel yol yok");v_mode=tmp.clone();}
}else{
if (db(({let mut found=false;'search:loop{for item in seq(vec![v_left.clone(),v_right.clone()]).iter(){let v_side=item;if ((v_side.clone()).yes()&&(v_side.clone().at(di(0)).field("form").cmp_to("Eq",&v_t.clone().field("form"))))==true{found=true;break 'search;}}break;}found}))).yes(){
{let tmp=ds("bitişik tekrar");v_mode=tmp.clone();}
}else{
if (v_support.clone()).yes(){
{let tmp=ds("öneri");v_mode=tmp.clone();}
}else{
{let tmp=ds("erteleme");v_mode=tmp.clone();}
}
}
}
}
return dict(vec![(ds("arms"),(if (v_mode.clone().cmp_to("Eq",&ds("öneri"))){builtin("list",vec![v_support.clone()])}else{seq(vec![])})),(ds("support"),builtin("list",vec![v_support.clone()])),(ds("reason"),v_reason.clone()),(ds("mode"),v_mode.clone()),(ds("same_ids"),v_shared.clone()),(ds("ids"),(if (builtin("len",vec![v_paths.clone()]).cmp_to("Eq",&di(1))){v_paths.clone().at(di(0))}else{seq(vec![])}))]);
D::Nil }

// k578 L21
#[inline(never)]
pub(super) fn k578_evidence(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_key=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_end=D::Nil;
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_own=D::Nil;
let mut v_p=D::Nil;
let mut v_plain=D::Nil;
let mut v_q=D::Nil;
let mut v_question=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;

{let tmp=env.word(vec![v_t.clone().field("raw"),v_key.clone(),v_t.clone().field("keys")],false);v_q=tmp.clone();}
{let tmp=v_q.clone().field("p");v_p=tmp.clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_l=parts[0].clone();v_m=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
{let tmp=db(!((v_q.clone().field("tags")).yes()));v_plain=tmp.clone();}
{let tmp=({let lhs=db(!((v_right.clone()).yes()));if lhs.yes(){lhs}else{db((v_r.clone().field("raw").cmp_to("In",&seq(vec![ds("."),ds("!"),ds("?"),ds("…"),ds(";")]))))}});v_end=tmp.clone();}
if ((v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()){
{let tmp=dict(vec![(ds("ben"),ds("POSS_1_SING")),(ds("sen"),ds("POSS_2_SING")),(ds("biz"),ds("POSS_1_PLUR")),(ds("siz"),ds("POSS_2_PLUR"))]).method("get",vec![v_l.clone().field("p").field("root")]);v_own=tmp.clone();}
if ((v_own.clone()).yes()&&(v_q.clone().method("has",vec![v_own.clone()])).yes()){
if ((v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(1),di(4)).iter(){let v_v=item;if (v_v.clone().field("finite")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(3),ds("kişi uyumlu tamlayan, yönelme öbeği ve ayrı yüklem")]);
}
return seq(vec![di(2),ds("kişi uyumlu açık tamlayan")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_plain.clone()).yes()&&(db(({let mut found=false;'search:loop{for item in v_t.clone().field("keys").iter(){let v_k=item;if (env.path(v_k.clone()).field("tags").cut(D::Nil,di(1)).cmp_to("Eq",&seq(vec![ds("COP_COND")])))==true{found=true;break 'search;}}break;}found}))).yes()){
{let tmp=db(({let mut found=false;'search:loop{for item in v_right.clone().cut(D::Nil,di(3)).iter(){let v_v=item;if (v_v.clone().field("form").cmp_to("In",&seq(vec![ds("mı"),ds("mi"),ds("mu"),ds("mü")])))==true{found=true;break 'search;}}break;}found}));v_question=tmp.clone();}
if ((v_question.clone()).yes()&&((v_l.clone().field("form").cmp_to("In",&seq(vec![ds("mı"),ds("mi"),ds("mu"),ds("mü")])))||((v_l.clone().field("raw").cmp_to("In",&seq(vec![ds(";"),ds(",")])))&&(v_s.clone().field("pos")).yes()))){
return seq(vec![di(3),ds("seçenek sınırı ve sağdaki soru parçacığı")]);
}
if (!((v_left.clone()).yes())&&(v_r.clone().field("part")).yes()&&(v_s.clone().field("part")).yes()){
return seq(vec![di(2),ds("öbek başında ardışık iki fiilimsi")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_plain.clone()).yes()&&(v_t.clone().field("pos").cmp_to("Eq",&ds("DET")))){
if ((v_r.clone().field("finite")).yes()&&!((v_r.clone().method("possible",vec![ds("VERB"),ds("PART_MIS")])).yes())&&!((v_r.clone().method("possible",vec![ds("VERB"),ds("PART_FUT")])).yes())){
if ((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_s.clone().field("raw").cmp_to("In",&seq(vec![ds("."),ds("!"),ds("?")])))){
return seq(vec![di(3),ds("belirtmeli nesne, bağımsız zamir ve son yüklem")]);
}
return seq(vec![di(2),ds("belirleyiciden sonra ad başı yerine çekimli fiil")]);
}
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_s.clone().field("finite")).yes()&&(v_u.clone().field("raw").cmp_to("In",&seq(vec![ds("."),ds("!"),ds("?")])))){
return seq(vec![di(2),ds("zarf ve cümle sonu yüklemi")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_ABL")])))&&(v_t.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_p.clone().field("root").cmp_to("Eq",&v_t.clone().field("p").field("root")))){
if ((v_r.clone().field("finite")).yes()&&(v_r.clone().method("starts",vec![ds("AGR_2_")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_DAT"),ds("CASE_ACC")])).yes()){
return seq(vec![di(3),ds("hâlli tümleç ve ikinci kişi yüklemi arasında yer zamiri")]);
}
if ((v_r.clone().field("finite")).yes()&&(v_r.clone().method("starts",vec![ds("AGR_2_")])).yes()){
return seq(vec![di(2),ds("ikinci kişi yükleminden önce ayrılma hâlli zamir")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_plain.clone()).yes()&&(v_t.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&!((v_l.clone().method("has",vec![ds("CASE_DAT")])).yes())){
if ((v_l.clone().field("form").cmp_to("Eq",&ds("en")))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_r.clone().field("nominal")).yes()&&(v_s.clone().field("finite")).yes()){
return seq(vec![di(3),ds("üstünlük zarfı, ad başı ve yüklem")]);
}
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_s.clone().field("nominal")).yes()&&((v_u.clone().field("finite")).yes()||(v_u.clone().field("part")).yes())&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADV")))){
return seq(vec![di(3),ds("zarf ve belirleyici arasında ad nitelemesi")]);
}
if ((v_r.clone().field("nominal")).yes()&&(v_s.clone().field("nominal")).yes()&&((v_u.clone().field("part")).yes()||(v_u.clone().method("starts",vec![ds("INF_"),ds("VN_")])).yes())){
return seq(vec![di(2),ds("yönelme olmadan iki ad ve eylem")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_plain.clone()).yes()&&(v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))){
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_s.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_u.clone().field("end").cmp_to("Eq",&ds("ADJ")))){
return seq(vec![di(2),ds("belirleyiciler, yönelme ve niteleyici")]);
}
if ((v_r.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_r.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_s.clone().field("finite")).yes()){
return seq(vec![di(2),ds("iyelikli çoğul ad ve yüklem")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_plain.clone()).yes()&&((v_l.clone().method("has",vec![ds("CONV_MADAN")])).yes()||(v_l.clone().method("has",vec![ds("CASE_ABL")])).yes())){
if ((v_r.clone().field("nominal")).yes()&&((v_s.clone().field("part")).yes()||(v_s.clone().field("finite")).yes())){
return seq(vec![di(2),ds("ayrılma veya olumsuz zarf-fiil ardından zaman öbeği")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_plain.clone()).yes()&&(v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_s.clone().field("part")).yes()&&(v_u.clone().field("nominal")).yes()){
return seq(vec![di(2),ds("niteleyici, sıfat-fiil ve ad başı")]);
}
if ((v_q.clone().field("part")).yes()&&(v_q.clone().method("has",vec![ds("PART_FUT")])).yes()&&(v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&!((v_q.clone().method("starts",vec![ds("POSS_")])).yes())){
if ((v_r.clone().field("finite")).yes()&&(v_r.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))&&(v_r.clone().method("has",vec![ds("TAM_COND"),ds("COP_COND")])).yes()){
return seq(vec![di(3),ds("gelecek sıfat-fiili ve koşullu yardımcı fiil")]);
}
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_s.clone().field("end").cmp_to("In",&seq(vec![ds("ADJ"),ds("VERB")])))&&(v_q.clone().method("has",vec![ds("POLARITY_NEG")])).yes()){
return seq(vec![di(2),ds("olumsuz sıfat-fiil, ilgeç ve derece")]);
}
if ((v_r.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_r.clone().method("starts",vec![ds("COP_")])).yes()){
return seq(vec![di(2),ds("sıfat-fiil ve bulunma hâlli yüklem")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))){
if ((v_q.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&!((v_q.clone().method("starts",vec![ds("CASE_")])).yes())){
if ((v_l.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_r.clone().method("starts",vec![ds("COP_")])).yes()&&((v_r.clone().method("starts",vec![ds("POSS_2_")])).yes()||((v_r.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_r.clone().method("has",vec![ds("CASE_GEN")])).yes()))){
return seq(vec![di(3),ds("eylem adı ve ikinci kişi iyelikli yüklem")]);
}
if ((v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_r.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_s.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_u.clone().field("pos").cmp_to("Eq",&ds("NUM")))){
return seq(vec![di(2),ds("ad tamlaması ve seçenekli nicelik")]);
}
if ((v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_r.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_r.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_s.clone().field("finite")).yes()){
return seq(vec![di(2),ds("eksiz tamlayan, eylem adı ve yüklem")]);
}
}
if ((v_q.clone().method("has",vec![ds("CASE_ACC")])).yes()&&!((v_q.clone().method("starts",vec![ds("POSS_")])).yes())&&(v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_m.clone().field("nominal")).yes()&&!((v_m.clone().field("tags")).yes())){
if ((v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_s.clone().method("has",vec![ds("CONV_IP")])).yes()&&!((v_s.clone().method("has",vec![ds("VOICE_PASS")])).yes())){
return seq(vec![di(3),ds("sıralı nesne, yönelme ve etken zarf-fiil")]);
}
if ((v_r.clone().field("nominal")).yes()&&(v_s.clone().method("has",vec![ds("CONV_ARAK")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(2),di(6)).iter(){let v_v=item;if (v_v.clone().method("has",vec![ds("TAM_IMP")])).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(3),ds("sıralı nesne, birleşik eylem ve emir")]);
}
}
if ((v_q.clone().method("has",vec![ds("POSS_2_SING")])).yes()&&(v_q.clone().method("has",vec![ds("CASE_DAT")])).yes()){
if ((v_r.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_r.clone().method("starts",vec![ds("AGR_2_SING")])).yes()&&!((db(({let mut found=false;'search:loop{for item in v_left.clone().cut(D::Nil,di(3)).iter(){let v_v=item;if (v_v.clone().method("has",vec![ds("CASE_GEN")])).yes()==true{found=true;break 'search;}}break;}found}))).yes())){
return seq(vec![di(2),ds("yönelme ve ikinci tekil emir")]);
}
}
}
if ((v_q.clone().field("part")).yes()&&(v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("nominal")).yes()){
return seq(vec![di(1),ds("sağda olası ad başı")]);
}
if ((v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()){
return seq(vec![di(1),ds("solda olası tamlayan")]);
}
if ((v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_r.clone().field("finite")).yes()&&!((v_r.clone().method("has",vec![ds("VOICE_PASS")])).yes())){
return seq(vec![di(1),ds("etken yüklemin olası nesnesi")]);
}
if ((v_q.clone().field("finite")).yes()&&(v_end.clone()).yes()){
return seq(vec![di(1),ds("öbek sonunda çekimli fiil")]);
}
if ((v_q.clone().field("end").cmp_to("In",&seq(vec![ds("ADJ"),ds("DET")])))&&(v_r.clone().field("nominal")).yes()){
return seq(vec![di(1),ds("ad öncesi niteleyici")]);
}
if ((v_q.clone().field("end").cmp_to("Eq",&ds("ADV")))&&((v_r.clone().field("finite")).yes()||(v_r.clone().field("part")).yes())){
return seq(vec![di(1),ds("eylem öncesi zarf")]);
}
return seq(vec![di(0),ds("ayırıcı kanıt yok")]);
D::Nil }

// k581 L24
#[inline(never)]
pub(super) fn k581_decide(env:&Frame,args:Vec<D>)->D {
assert!((6..=6).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_alt=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_narrow=args[4].clone();
let mut v_complete=args[5].clone();
let mut v_aux=D::Nil;
let mut v_d=D::Nil;
let mut v_final=D::Nil;
let mut v_head=D::Nil;

{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("family"),ds("kontrol")),(ds("reason"),ds("yalnız geniş kolda önerildi")),(ds("conditional"),db(false)),(ds("frame"),db(false)),(ds("predicate"),ds("")),(ds("predicate_key"),ds("")),(ds("complete"),v_complete.clone())]);v_d=tmp.clone();}
if !((v_narrow.clone()).yes()){
return v_d.clone();
}
if !(((v_t.clone().field("finite")).yes()&&(v_t.clone().method("has",vec![ds("TAM_AOR")])).yes()&&(v_alt.clone().field("part")).yes()&&(v_alt.clone().method("has",vec![ds("PART_AOR")])).yes()&&(v_alt.clone().field("end").cmp_to("Eq",&ds("ADJ"))))){
return dict(vec![(D::Nil,v_d.clone()),(ds("arms"),builtin("list",vec![seq(vec![ds("ertele"),ds("kosul")])])),(ds("family"),ds("diğer")),(ds("reason"),ds("P580 dar önerisi korundu"))]);
}
{let tmp=ds("durum");v_d.clone().put(ds("family"),tmp.clone());}
if ((v_t.clone().field("p").field("root").cmp_to("NotEq",&v_alt.clone().field("p").field("root")))||(v_t.clone().field("tags").cut(di(-di(2).num()),di(-di(1).num())).cmp_to("NotEq",&seq(vec![ds("TAM_AOR")])))||!((v_t.clone().field("tags").at(di(-di(1).num())).method("startswith",vec![ds("AGR_")])).yes())||(v_alt.clone().field("tags").cut(di(-di(1).num()),D::Nil).cmp_to("NotEq",&seq(vec![ds("PART_AOR")])))||(v_t.clone().field("p").field("chain").cut(D::Nil,di(-di(2).num())).cmp_to("NotEq",&v_alt.clone().field("p").field("chain").cut(D::Nil,di(-di(1).num()))))){
return dict(vec![(D::Nil,v_d.clone()),(ds("reason"),ds("kök veya önceki ek zinciri farklı"))]);
}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_head=parts[0].clone();v_aux=parts[1].clone();}
if !(((v_left.clone()).yes()&&(v_left.clone().at(di(0)).field("nominal")).yes()&&(v_head.clone().field("nominal")).yes()&&(v_head.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_aux.clone().field("finite")).yes()&&(v_aux.clone().field("p").field("root").cmp_to("Eq",&ds("gel"))))){
return dict(vec![(D::Nil,v_d.clone()),(ds("reason"),ds("yönelme ve durum değişimi bağı doğrulanmadı"))]);
}
{let tmp=db(true);v_d.clone().put(ds("frame"),tmp.clone());}
{let tmp=v_aux.clone().method("has",{let mut flat=Vec::new();flat.extend(seq(vec![ds("TAM_COND"),ds("COP_COND")]).iter());flat});v_d.clone().put(ds("conditional"),tmp.clone());}
if !((v_d.clone().at(ds("conditional"))).yes()){
return dict(vec![(D::Nil,v_d.clone()),(ds("reason"),ds("durum değişimi yükleminde koşul yok"))]);
}
if !((v_complete.clone()).yes()){
return dict(vec![(D::Nil,v_d.clone()),(ds("reason"),ds("sağ pencere tamamlanmadı"))]);
}
{let tmp=k581_predicate(env,vec![v_right.clone().cut(di(2),D::Nil)]);v_final=tmp.clone();}
if (v_final.clone().cmp_to("Is",&D::Nil)){
return dict(vec![(D::Nil,v_d.clone()),(ds("reason"),ds("koşuldan sonra ayrı ve tek son yüklem yok"))]);
}
return dict(vec![(D::Nil,v_d.clone()),(ds("arms"),seq(vec![ds("kosul")])),(ds("reason"),ds("koşuldan sonra ayrı son yüklem")),(ds("predicate"),v_final.clone().field("raw")),(ds("predicate_key"),v_final.clone().field("key"))]);
D::Nil }

// k582 L167
#[inline(never)]
pub(super) fn k582_decide(env:&Frame,args:Vec<D>)->D {
assert!((4..=5).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_choices=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_lock=args.get(4).cloned().unwrap_or_else(|| ds(""));
let mut v_current=D::Nil;
let mut v_d=D::Nil;
let mut v_item=D::Nil;
let mut v_level=D::Nil;
let mut v_points=D::Nil;
let mut v_q=D::Nil;
let mut v_reason=D::Nil;
let mut v_rescore=D::Nil;
let mut v_scores=D::Nil;
let mut v_stable=D::Nil;
{let tmp=builtin("max",vec![({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_x=item;buf.push(v_x.clone().at(ds("grade")));}seq(buf)})]);v_level=tmp.clone();}
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_x=item;if !((v_x.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))){continue;}buf.push(v_x.clone());}seq(buf)})]);v_current=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_v=item;buf.push((v_v.clone().at(ds("key")),k578_evidence(env,vec![v_t.clone(),v_v.clone().at(ds("key")),v_left.clone(),v_right.clone()]).at(di(0))));}dict(buf)});v_rescore=tmp.clone();}
{let tmp=db(({let mut found=true;'search:loop{for item in v_choices.clone().iter(){let v_v=item;if (v_rescore.clone().at(v_v.clone().at(ds("key"))).cmp_to("Eq",&v_v.clone().at(ds("grade"))))==false{found=false;break 'search;}}break;}found}));v_stable=tmp.clone();}
{let tmp=seq(vec![]);v_scores=tmp.clone();}
for row in v_choices.clone().iter(){v_item=row;{
if (v_item.clone().at(ds("grade")).cmp_to("NotEq",&v_level.clone())){
continue;
}
{let tmp=env.word(vec![v_t.clone().field("raw"),v_item.clone().at(ds("key")),v_t.clone().field("keys")],false);v_q=tmp.clone();}
{let tmp=k582_support(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_points=parts[0].clone();v_reason=parts[1].clone();}
v_scores.clone().method("append",vec![dict(vec![(ds("key"),v_q.clone().field("key")),(ds("score"),v_points.clone()),(ds("reason"),v_reason.clone()),(ds("paths"),v_item.clone().at(ds("paths")))])]);
}}
{let tmp=k582_resolve(env,vec![v_scores.clone(),v_t.clone().field("key"),v_current.clone().at(ds("paths")),v_stable.clone(),v_lock.clone()]);v_d=tmp.clone();}
return dict(vec![(D::Nil,v_d.clone()),(ds("stable"),v_stable.clone()),(ds("lock"),v_lock.clone()),(ds("level"),v_level.clone()),(ds("tied"),builtin("len",vec![v_scores.clone()])),(ds("scores"),v_scores.clone())]);
D::Nil }

// k583 L91
#[inline(never)]
pub(super) fn k583_decide(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_keep=D::Nil;
let mut v_reason=D::Nil;
if (k583_place(env,vec![v_t.clone(),v_q.clone()])).yes(){
{let tmp=k583_location(env,vec![v_t.clone(),v_left.clone(),v_right.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_keep=parts[0].clone();v_reason=parts[1].clone();}
return dict(vec![(ds("family"),ds("yer")),(ds("reason"),v_reason.clone()),(ds("arms"),(if (v_keep.clone()).yes(){seq(vec![ds("baglam")])}else{seq(vec![])}))]);
}
{let tmp=k583_secondary(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_keep=parts[0].clone();v_reason=parts[1].clone();}
return dict(vec![(ds("family"),ds("diğer")),(ds("reason"),v_reason.clone()),(ds("arms"),(if (v_keep.clone()).yes(){builtin("list",vec![seq(vec![ds("ertele"),ds("baglam")])])}else{seq(vec![])}))]);
D::Nil }

// k584 L136
#[inline(never)]
pub(super) fn k584_decide(env:&Frame,args:Vec<D>)->D {
assert!((7..=7).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_pair=args[1].clone();
let mut v_choices=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_before=args[5].clone();
let mut v_parallel=args[6].clone();
let mut v_base_paths=D::Nil;
let mut v_base_reason=D::Nil;
let mut v_base_score=D::Nil;
let mut v_d=D::Nil;
let mut v_evidence_by_key=D::Nil;
let mut v_hold=D::Nil;
let mut v_scores=D::Nil;
let mut v_top=D::Nil;
let mut v_words=D::Nil;
{let tmp=v_pair.clone().at(ds("scores"));v_top=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_top.clone().iter(){let v_x=item;buf.push((v_x.clone().at(ds("key")),env.word(vec![v_t.clone().field("raw"),v_x.clone().at(ds("key")),v_t.clone().field("keys")],false)));}dict(buf)});v_words=tmp.clone();}
{let tmp=v_t.clone();v_words.clone().put(v_t.clone().field("key"),tmp.clone());}
{let tmp=({let mut buf=Vec::new();for item in v_words.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_k=parts[0].clone();let v_q=parts[1].clone();buf.push((v_k.clone(),k584_evidence(env,vec![v_q.clone(),builtin("list",vec![v_words.clone().method("values",vec![])]),v_left.clone(),v_right.clone(),v_before.clone(),v_parallel.clone()])));}dict(buf)});v_evidence_by_key=tmp.clone();}
{let tmp=v_evidence_by_key.clone().at(v_t.clone().field("key"));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_base_score=parts[0].clone();v_base_reason=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_top.clone().iter(){let v_x=item;buf.push(dict(vec![(ds("key"),v_x.clone().at(ds("key"))),(ds("paths"),v_x.clone().at(ds("paths"))),(ds("score"),v_evidence_by_key.clone().at(v_x.clone().at(ds("key"))).at(di(0))),(ds("reason"),v_evidence_by_key.clone().at(v_x.clone().at(ds("key"))).at(di(1)))]));}seq(buf)});v_scores=tmp.clone();}
{let tmp=v_pair.clone().at(ds("lock"));v_hold=tmp.clone();}
if (!((v_hold.clone()).yes())&&(v_pair.clone().at(ds("mode")).cmp_to("NotEq",&ds("erteleme")))){
{let tmp=ds("P582–P583 seçimi veya önceki puan değişimi");v_hold=tmp.clone();}
}
if (!((v_hold.clone()).yes())&&(db(({let mut found=false;'search:loop{for item in v_choices.clone().iter(){let v_x=item;if (k578_evidence(env,vec![v_t.clone(),v_x.clone().at(ds("key")),v_left.clone(),v_right.clone()]).at(di(0)).cmp_to("NotEq",&v_x.clone().at(ds("grade"))))==true{found=true;break 'search;}}break;}found}))).yes()){
{let tmp=ds("P583 komşularıyla puan değişti");v_hold=tmp.clone();}
}
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_x=item;if !((v_x.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))){continue;}buf.push(v_x.clone().at(ds("paths")));}seq(buf)})]);v_base_paths=tmp.clone();}
{let tmp=k584_resolve(env,vec![v_scores.clone(),v_t.clone().field("key"),v_base_paths.clone(),v_base_score.clone(),v_hold.clone()]);v_d=tmp.clone();}
return dict(vec![(D::Nil,v_d.clone()),(ds("scores"),v_scores.clone()),(ds("hold"),v_hold.clone()),(ds("base_score"),v_base_score.clone()),(ds("base_reason"),v_base_reason.clone()),(ds("base_in_pair"),db(({let mut found=false;'search:loop{for item in v_scores.clone().iter(){let v_s=item;if (v_s.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))==true{found=true;break 'search;}}break;}found})))]);
D::Nil }

// k585 L155
#[inline(never)]
pub(super) fn k585_decide(env:&Frame,args:Vec<D>)->D {
assert!((6..=6).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_tie=args[1].clone();
let mut v_choices=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_prior=args[5].clone();
let mut v_base_paths=D::Nil;
let mut v_base_reason=D::Nil;
let mut v_base_score=D::Nil;
let mut v_d=D::Nil;
let mut v_evidence=D::Nil;
let mut v_hold=D::Nil;
let mut v_options=D::Nil;
let mut v_scores=D::Nil;
let mut v_top=D::Nil;
let mut v_words=D::Nil;
{let tmp=v_tie.clone().at(ds("scores"));v_top=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_top.clone().iter(){let v_z=item;buf.push((v_z.clone().at(ds("key")),env.word(vec![v_t.clone().field("raw"),v_z.clone().at(ds("key")),v_t.clone().field("keys")],false)));}dict(buf)});v_words=tmp.clone();}
{let tmp=v_t.clone();v_words.clone().put(v_t.clone().field("key"),tmp.clone());}
{let tmp=builtin("list",vec![v_words.clone().method("values",vec![])]);v_options=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_words.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_k=parts[0].clone();let v_q=parts[1].clone();buf.push((v_k.clone(),k585_support(env,vec![v_q.clone(),v_options.clone(),v_left.clone(),v_right.clone()])));}dict(buf)});v_evidence=tmp.clone();}
{let tmp=v_evidence.clone().at(v_t.clone().field("key"));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_base_score=parts[0].clone();v_base_reason=parts[1].clone();}
{let tmp=({let mut buf=Vec::new();for item in v_top.clone().iter(){let v_x=item;buf.push(dict(vec![(ds("key"),v_x.clone().at(ds("key"))),(ds("paths"),v_x.clone().at(ds("paths"))),(ds("score"),v_evidence.clone().at(v_x.clone().at(ds("key"))).at(di(0))),(ds("reason"),v_evidence.clone().at(v_x.clone().at(ds("key"))).at(di(1)))]));}seq(buf)});v_scores=tmp.clone();}
{let tmp=v_tie.clone().at(ds("lock"));v_hold=tmp.clone();}
if (!((v_hold.clone()).yes())&&(v_tie.clone().at(ds("mode")).cmp_to("NotEq",&ds("erteleme")))){
{let tmp=ds("P582 veya P583 kararı sabit");v_hold=tmp.clone();}
}
if (!((v_hold.clone()).yes())&&(v_prior.clone()).yes()&&((v_prior.clone().at(ds("arms"))).yes()||(v_prior.clone().at(ds("hold"))).yes()||(v_prior.clone().at(ds("base_score"))).yes())){
{let tmp=ds("P584 önerisi, kilidi veya taban desteği");v_hold=tmp.clone();}
}
if (!((v_hold.clone()).yes())&&(db(({let mut found=false;'search:loop{for item in v_choices.clone().iter(){let v_x=item;if (k578_evidence(env,vec![v_t.clone(),v_x.clone().at(ds("key")),v_left.clone(),v_right.clone()]).at(di(0)).cmp_to("NotEq",&v_x.clone().at(ds("grade"))))==true{found=true;break 'search;}}break;}found}))).yes()){
{let tmp=ds("P584 komşularıyla puan değişti");v_hold=tmp.clone();}
}
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_x=item;if !((v_x.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))){continue;}buf.push(v_x.clone().at(ds("paths")));}seq(buf)})]);v_base_paths=tmp.clone();}
{let tmp=k585_resolve(env,vec![v_scores.clone(),v_t.clone().field("key"),v_base_paths.clone(),v_base_score.clone(),v_hold.clone()]);v_d=tmp.clone();}
return dict(vec![(D::Nil,v_d.clone()),(ds("scores"),v_scores.clone()),(ds("hold"),v_hold.clone()),(ds("base_score"),v_base_score.clone()),(ds("base_reason"),v_base_reason.clone()),(ds("base_in_top"),db(({let mut found=false;'search:loop{for item in v_scores.clone().iter(){let v_s=item;if (v_s.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))==true{found=true;break 'search;}}break;}found})))]);
D::Nil }

// k586 L61
#[inline(never)]
pub(super) fn k586_decide(env:&Frame,args:Vec<D>)->D {
assert!((5..=6).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_old=args[1].clone();
let mut v_choices=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_adj_hint=args.get(5).cloned().unwrap_or_else(|| db(false));
let mut v_base=D::Nil;
let mut v_family=D::Nil;
let mut v_matches=D::Nil;
let mut v_pos=D::Nil;
let mut v_result=D::Nil;
let mut v_why=D::Nil;
let mut v_win=D::Nil;
{let tmp=k586_cue(env,vec![v_left.clone(),v_right.clone(),v_adj_hint.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_family=parts[0].clone();v_pos=parts[1].clone();v_why=parts[2].clone();}
{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("mode"),ds("koru")),(ds("family"),v_family.clone()),(ds("wanted"),v_pos.clone()),(ds("reason"),v_why.clone()),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("hint"),v_adj_hint.clone())]);v_result=tmp.clone();}
if !((v_pos.clone()).yes()){
return v_result.clone();
}
if (v_pos.clone().cmp_to("Eq",&ds("PRON"))){
if !(((k586_plain(env,vec![v_t.clone(),ds("NOUN")])).yes()&&(k586_plain(env,vec![v_old.clone(),ds("PRON")])).yes())){
return dict(vec![(D::Nil,v_result.clone()),(ds("reason"),ds("geri alınacak eski zamirden ada geçiş yok"))]);
}
}else{
if !(((k586_plain(env,vec![v_t.clone(),ds("PRON")])).yes()&&(v_t.clone().field("key").cmp_to("Eq",&v_old.clone().field("key"))))){
return dict(vec![(D::Nil,v_result.clone()),(ds("reason"),ds("mevcut bağlaç, zarf veya önceki seçim sabit"))]);
}
}
{let tmp=({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_x=item;if !((k586_plain(env,vec![env.word(vec![v_t.clone().field("raw"),v_x.clone().at(ds("key"))],false),v_pos.clone()])).yes()){continue;}buf.push(v_x.clone());}seq(buf)});v_matches=tmp.clone();}
if (builtin("len",vec![v_matches.clone()]).cmp_to("NotEq",&di(1))){
return dict(vec![(D::Nil,v_result.clone()),(ds("reason"),ds("tür için tekil aday yok"))]);
}
{let tmp=v_matches.clone().at(di(0));v_win=tmp.clone();}
if ((v_pos.clone().cmp_to("Eq",&ds("PRON")))&&(v_win.clone().at(ds("key")).cmp_to("NotEq",&v_old.clone().field("key")))){
return dict(vec![(D::Nil,v_result.clone()),(ds("reason"),ds("önceki zamir yoluyla uyuşmuyor"))]);
}
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_x=item;if !((v_x.clone().at(ds("key")).cmp_to("Eq",&v_t.clone().field("key")))){continue;}buf.push(v_x.clone());}seq(buf)})]);v_base=tmp.clone();}
if ((builtin("len",vec![v_win.clone().at(ds("paths"))]).cmp_to("NotEq",&di(1)))||!((v_win.clone().at(ds("paths")).at(di(0))).yes())||(v_win.clone().at(ds("paths")).at(di(0)).cmp_to("In",&v_base.clone().at(ds("paths"))))){
return dict(vec![(D::Nil,v_result.clone()),(ds("reason"),ds("tek ve farklı fiziksel dizi yok"))]);
}
return dict(vec![(D::Nil,v_result.clone()),(ds("arms"),(if (v_pos.clone().cmp_to("Eq",&ds("PRON"))){builtin("list",vec![seq(vec![ds("kalip"),ds("baglam")])])}else{seq(vec![ds("baglam")])})),(ds("mode"),ds("öneri")),(ds("alt"),v_win.clone().at(ds("key"))),(ds("ids"),v_win.clone().at(ds("paths")).at(di(0)))]);
D::Nil }

// k587 L113
#[inline(never)]
pub(super) fn k587_decide(env:&Frame,args:Vec<D>)->D {
assert!((7..=7).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_pool=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_soft_left=args[4].clone();
let mut v_soft_right=args[5].clone();
let mut v_previous=args[6].clone();
let mut v_choices=D::Nil;
let mut v_detail=D::Nil;
let mut v_hints=D::Nil;
let mut v_local=D::Nil;
let mut v_lock=D::Nil;
let mut v_old=D::Nil;
let mut v_old_reason=D::Nil;
let mut v_options=D::Nil;
let mut v_plus=D::Nil;
let mut v_q=D::Nil;
let mut v_reason=D::Nil;
let mut v_scores=D::Nil;
let mut v_why=D::Nil;
let mut v_wide=D::Nil;
let mut v_x=D::Nil;
{let tmp=v_pool.clone().at(ds("choices"));v_choices=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_choices.clone().iter(){let v_z=item;buf.push(env.word(vec![v_t.clone().field("raw"),v_z.clone().at(ds("key")),v_t.clone().field("keys")],false));}seq(buf)});v_options=tmp.clone();}
{let tmp=ds("");v_lock=tmp.clone();}
if ((v_previous.clone()).yes()||(v_pool.clone().at(ds("protected"))).yes()||(v_pool.clone().at(ds("key")).cmp_to("NotEq",&v_t.clone().field("key")))){
{let tmp=ds("önceki müdahale sabit");v_lock=tmp.clone();}
}else{
if (v_pool.clone().at(ds("why")).cmp_to("Eq",&ds("bitişik ikileme ayrı kontrol"))){
{let tmp=ds("ikileme kontrolü");v_lock=tmp.clone();}
}
}
{let tmp=seq(vec![]);v_scores=tmp.clone();}
{let tmp=({let lhs=db((v_soft_left.clone().cmp_to("NotEq",&v_left.clone())));if lhs.yes(){lhs}else{db((v_soft_right.clone().cmp_to("NotEq",&v_right.clone())))}});v_hints=tmp.clone();}
for row in builtin("strict_zip",vec![v_options.clone(),v_choices.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_q=parts[0].clone();v_x=parts[1].clone();{
{let tmp=k587_support(env,vec![v_q.clone(),v_options.clone(),v_left.clone(),v_right.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_local=parts[0].clone();v_why=parts[1].clone();}
{let tmp=seq(vec![v_local.clone(),v_why.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_wide=parts[0].clone();v_reason=parts[1].clone();}
if (v_hints.clone()).yes(){
{let tmp=k587_support(env,vec![v_q.clone(),v_options.clone(),v_soft_left.clone(),v_soft_right.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_plus=parts[0].clone();v_detail=parts[1].clone();}
{let tmp=k585_support(env,vec![v_q.clone(),v_options.clone(),v_soft_left.clone(),v_soft_right.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_old=parts[0].clone();v_old_reason=parts[1].clone();}
if ((v_old.clone().cmp_to("Gt",&v_plus.clone()))&&(v_old.clone().cmp_to("Gt",&k585_support(env,vec![v_q.clone(),v_options.clone(),v_left.clone(),v_right.clone()]).at(di(0))))){
{let tmp=seq(vec![v_old.clone(),v_old_reason.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_plus=parts[0].clone();v_detail=parts[1].clone();}
}
if (v_plus.clone().cmp_to("Gt",&v_wide.clone())){
{let tmp=seq(vec![v_plus.clone(),ds("komşu adayı · ").plus(v_detail.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_wide=parts[0].clone();v_reason=parts[1].clone();}
}
}
v_scores.clone().method("append",vec![dict(vec![(ds("key"),v_q.clone().field("key")),(ds("paths"),v_x.clone().at(ds("paths"))),(ds("grade"),v_x.clone().at(ds("grade"))),(ds("local"),v_local.clone()),(ds("local_reason"),v_why.clone()),(ds("hint"),v_wide.clone()),(ds("hint_reason"),v_reason.clone())])]);
}}
return dict(vec![(ds("key"),v_t.clone().field("key")),(ds("lock"),v_lock.clone()),(ds("hints"),v_hints.clone()),(ds("scores"),v_scores.clone()),(ds("decisions"),({let mut buf=Vec::new();for item in seq(vec![ds("yerel"),ds("ipucu")]).iter(){let v_k=item;buf.push((v_k.clone(),k587_resolve(env,vec![v_scores.clone(),v_t.clone().field("key"),v_lock.clone(),v_k.clone()])));}dict(buf)}))]);
D::Nil }

// i588 L25
#[inline(never)]
pub(super) fn i588_neighbors(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_d=args[0].clone();
let mut v_side=args[1].clone();
let mut v_hint=D::Nil;
let mut v_hints=D::Nil;
let mut v_key=D::Nil;
let mut v_raw=D::Nil;
let mut v_words=D::Nil;
{let tmp=seq(vec![]);v_words=tmp.clone();}
{let tmp=seq(vec![]);v_hints=tmp.clone();}
for row in builtin("strict_zip",vec![v_d.clone().at(v_side.clone()),v_d.clone().at(v_side.clone().plus(ds("_keys"))),v_d.clone().at(ds("hints_").plus(v_side.clone()))]).iter(){let parts=row.iter();assert_eq!(parts.len(),3);v_raw=parts[0].clone();v_key=parts[1].clone();v_hint=parts[2].clone();{
assert!(!(((v_key.clone()).yes()&&(v_hint.clone()).yes())),"{} {}","i588 L30",ds("Komşu hem kabul hem BPE olamaz").txt());
v_words.clone().method("append",vec![env.word(vec![v_raw.clone(),({let lhs=v_key.clone();if lhs.yes(){lhs}else{v_hint.clone()}})],false)]);
v_hints.clone().method("append",vec![builtin("bool",vec![v_hint.clone()])]);
}}
return seq(vec![v_words.clone(),builtin("bool",vec![({let lhs=v_hints.clone();if !lhs.yes(){lhs}else{v_hints.clone().at(di(0))}})])]);
D::Nil }

// k588 L20
#[inline(never)]
pub(super) fn k588_decide(env:&Frame,args:Vec<D>)->D {
assert!((9..=9).contains(&args.len()));
let mut v_current=args[0].clone();
let mut v_prior=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_hint_left=args[4].clone();
let mut v_hint_right=args[5].clone();
let mut v_paths=args[6].clone();
let mut v_prior_ids=args[7].clone();
let mut v_locked=args[8].clone();
let mut v_arm=D::Nil;
let mut v_change=D::Nil;
let mut v_decisions=D::Nil;
let mut v_family=D::Nil;
let mut v_head=D::Nil;
let mut v_info=D::Nil;
let mut v_interval=D::Nil;
let mut v_l=D::Nil;
let mut v_parallel=D::Nil;
let mut v_passive=D::Nil;
let mut v_r=D::Nil;
let mut v_reason=D::Nil;
let mut v_s=D::Nil;
let mut v_suspect=D::Nil;
let mut v_why=D::Nil;

{let tmp=(if (v_left.clone()).yes(){v_left.clone().at(di(0))}else{env.word(vec![],false)});v_l=tmp.clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_r=parts[0].clone();v_s=parts[1].clone();}
{let tmp=({let lhs=db((v_s.clone().field("form").cmp_to("In",&unique(vec![ds("arasında"),ds("arasındaki")]))));if !lhs.yes(){lhs}else{({let lhs=v_l.clone().field("nominal");if !lhs.yes(){lhs}else{v_r.clone().field("nominal")}})}});v_interval=tmp.clone();}
{let tmp=({let lhs=k588_risky(env,vec![v_l.clone(),v_hint_left.clone(),v_r.clone()]);if lhs.yes(){lhs}else{k588_risky(env,vec![v_r.clone(),v_hint_right.clone(),v_l.clone()])}});v_suspect=tmp.clone();}
{let tmp=({let lhs=v_l.clone().field("nominal");if !lhs.yes(){lhs}else{({let lhs=v_r.clone().field("nominal");if !lhs.yes(){lhs}else{db((k588_role(env,vec![v_l.clone()]).cmp_to("Eq",&k588_role(env,vec![v_r.clone()]))))}})}});v_parallel=tmp.clone();}
{let tmp=builtin("bool",vec![({let lhs=v_s.clone().field("p");if !lhs.yes(){lhs}else{({let lhs=db((v_s.clone().field("p").field("root").cmp_to("Eq",&ds("ara"))));if !lhs.yes(){lhs}else{({let lhs=v_s.clone().method("has",vec![ds("POSS_3_SING")]);if !lhs.yes(){lhs}else{v_s.clone().method("has",vec![ds("CASE_LOC")])}})}})}})]);v_head=tmp.clone();}
{let tmp=({let lhs=v_r.clone().field("part");if !lhs.yes(){lhs}else{v_r.clone().method("has",vec![ds("VOICE_PASS")])}});v_passive=tmp.clone();}
{let tmp=(if (v_interval.clone()).yes(){ds("aralık")}else{(if (v_passive.clone()).yes(){ds("edilgen sıfat-fiil")}else{(if ((v_l.clone().field("nominal")).yes()&&(v_r.clone().field("nominal")).yes()){ds("iki ad")}else{ds("diğer")})})});v_family=tmp.clone();}
{let tmp=dict(vec![]);v_decisions=tmp.clone();}
{let tmp=dict(vec![(ds("family"),v_family.clone()),(ds("suspect"),v_suspect.clone()),(ds("parallel"),v_parallel.clone()),(ds("head"),v_head.clone()),(ds("hint_left"),v_hint_left.clone()),(ds("hint_right"),v_hint_right.clone()),(ds("passive"),v_passive.clone()),(ds("decisions"),v_decisions.clone())]);v_info=tmp.clone();}
{let tmp=ds("");v_reason=tmp.clone();}
if (v_locked.clone()).yes(){
{let tmp=ds("önceki karar korumalı");v_reason=tmp.clone();}
}else{
if !(((v_current.clone().field("form").cmp_to("Eq",&v_prior.clone().field("form"))&&v_prior.clone().field("form").cmp_to("Eq",&ds("ile")))&&(v_current.clone().field("pos").cmp_to("Eq",&v_current.clone().field("end"))&&v_current.clone().field("end").cmp_to("Eq",&ds("CONJ")))&&(v_prior.clone().field("pos").cmp_to("Eq",&v_prior.clone().field("end"))&&v_prior.clone().field("end").cmp_to("Eq",&ds("ADP")))&&!((v_current.clone().field("tags")).yes())&&!((v_prior.clone().field("tags")).yes()))){
{let tmp=(if ((v_passive.clone()).yes()&&(v_current.clone().field("pos").cmp_to("Eq",&ds("ADP")))){ds("edilgen sıfat-fiil önünde ilgeç korunur")}else{ds("ilgeçten bağlaca yeni geçiş yok")});v_reason=tmp.clone();}
}else{
if (!((v_interval.clone()).yes())||!(((v_hint_left.clone()).yes()||(v_hint_right.clone()).yes()))){
{let tmp=ds("aralık için kabul dışı ad desteği yok");v_reason=tmp.clone();}
}else{
if (!((v_prior_ids.clone()).yes())||(v_paths.clone().method("get",vec![v_prior.clone().field("key")]).cmp_to("NotEq",&seq(vec![v_prior_ids.clone()])))||!((v_paths.clone().method("get",vec![v_current.clone().field("key")])).yes())||(db(({let mut found=false;'search:loop{for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_key=parts[0].clone();let v_alternatives=parts[1].clone();if !((v_key.clone().cmp_to("NotEq",&v_prior.clone().field("key")))){continue;}if (v_prior_ids.clone().cmp_to("In",&v_alternatives.clone()))==true{found=true;break 'search;}}break;}found}))).yes()){
{let tmp=ds("tek ve ayrık eski yol yok");v_reason=tmp.clone();}
}
}
}
}
for row in seq(vec![ds("ad"),ds("denge")]).iter(){v_arm=row;{
{let tmp=db(false);v_change=tmp.clone();}
{let tmp=v_reason.clone();v_why=tmp.clone();}
if !((v_why.clone()).yes()){
if (v_suspect.clone()).yes(){
{let tmp=ds("özel ad olabilecek çoğul ipucu güvenilmez");v_why=tmp.clone();}
{let tmp=db(true);v_change=tmp.clone();}
}else{
if ((v_arm.clone().cmp_to("Eq",&ds("denge")))&&!(((v_head.clone()).yes()&&(v_parallel.clone()).yes()))){
{let tmp=ds("aralık başı veya sayı ve iyelik desteği yetersiz");v_why=tmp.clone();}
{let tmp=db(true);v_change=tmp.clone();}
}else{
{let tmp=ds("aralıkta bağlaç korundu");v_why=tmp.clone();}
}
}
}
{let tmp=dict(vec![(ds("arms"),(if (v_change.clone()).yes(){seq(vec![v_arm.clone()])}else{seq(vec![])})),(ds("key"),v_current.clone().field("key")),(ds("reason"),v_why.clone()),(ds("alt"),(if (v_change.clone()).yes(){v_prior.clone().field("key")}else{ds("")})),(ds("ids"),(if (v_change.clone()).yes(){v_prior_ids.clone()}else{seq(vec![])}))]);v_decisions.clone().put(v_arm.clone(),tmp.clone());}
}}
return v_info.clone();
D::Nil }

// k589 L166
#[inline(never)]
pub(super) fn k589_decide(env:&Frame,args:Vec<D>)->D {
assert!((7..=7).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_d=args[1].clone();
let mut v_previous=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_soft_left=args[5].clone();
let mut v_soft_right=args[6].clone();
let mut v_detail=D::Nil;
let mut v_hinted=D::Nil;
let mut v_item=D::Nil;
let mut v_local=D::Nil;
let mut v_lock=D::Nil;
let mut v_q=D::Nil;
let mut v_reason=D::Nil;
let mut v_scores=D::Nil;
let mut v_why=D::Nil;
let mut v_wide=D::Nil;
{let tmp=v_d.clone().at(ds("lock"));v_lock=tmp.clone();}
if ((v_previous.clone()).yes()||(v_d.clone().at(ds("key")).cmp_to("NotEq",&v_t.clone().field("key")))||(v_d.clone().at(ds("decisions")).at(ds("ipucu")).at(ds("arms"))).yes()){
{let tmp=ds("önceki müdahale sabit");v_lock=tmp.clone();}
}
{let tmp=seq(vec![]);v_scores=tmp.clone();}
for row in v_d.clone().at(ds("scores")).iter(){v_item=row;{
{let tmp=env.word(vec![v_t.clone().field("raw"),v_item.clone().at(ds("key"))],false);v_q=tmp.clone();}
{let tmp=di(0);v_local=tmp.clone();v_wide=tmp.clone();}
{let tmp=ds("");v_why=tmp.clone();v_detail=tmp.clone();}
if (!((v_lock.clone()).yes())&&(v_t.clone().field("key").cmp_to("NotEq",&v_q.clone().field("key")))){
{let tmp=k589_support(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_local=parts[0].clone();v_why=parts[1].clone();}
{let tmp=seq(vec![v_local.clone(),v_why.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_wide=parts[0].clone();v_detail=parts[1].clone();}
if ((v_soft_left.clone().cmp_to("NotEq",&v_left.clone()))||(v_soft_right.clone().cmp_to("NotEq",&v_right.clone()))){
{let tmp=k589_support(env,vec![v_t.clone(),v_q.clone(),v_soft_left.clone(),v_soft_right.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_hinted=parts[0].clone();v_reason=parts[1].clone();}
if (v_hinted.clone().cmp_to("Gt",&v_local.clone())){
{let tmp=seq(vec![v_hinted.clone(),ds("komşu adayı · ").plus(v_reason.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_wide=parts[0].clone();v_detail=parts[1].clone();}
}
}
}
v_scores.clone().method("append",vec![dict(vec![(ds("key"),v_q.clone().field("key")),(ds("paths"),v_item.clone().at(ds("paths"))),(ds("local"),v_local.clone()),(ds("local_reason"),v_why.clone()),(ds("wide"),v_wide.clone()),(ds("wide_reason"),v_detail.clone())])]);
}}
return dict(vec![(ds("key"),v_t.clone().field("key")),(ds("lock"),v_lock.clone()),(ds("scores"),v_scores.clone()),(ds("decisions"),({let mut buf=Vec::new();for item in seq(vec![ds("dar"),ds("genis")]).iter(){let v_arm=item;buf.push((v_arm.clone(),k589_resolve(env,vec![v_t.clone(),v_scores.clone(),v_arm.clone(),v_lock.clone()])));}dict(buf)}))]);
D::Nil }

// k590 L72
#[inline(never)]
pub(super) fn k590_decide(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_key=args[0].clone();
let mut v_ids=args[1].clone();
let mut v_d=args[2].clone();
return ({let mut buf=Vec::new();for item in seq(vec![ds("dar"),ds("genis")]).iter(){let v_arm=item;buf.push((v_arm.clone(),k590_resolve(env,vec![v_key.clone(),v_ids.clone(),v_d.clone(),v_arm.clone()])));}dict(buf)});
D::Nil }

// k591 L79
#[inline(never)]
pub(super) fn k591_decide(env:&Frame,args:Vec<D>)->D {
assert!((8..=8).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_ids=args[1].clone();
let mut v_paths=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_soft_left=args[5].clone();
let mut v_soft_right=args[6].clone();
let mut v_locked=args[7].clone();
let mut v_active=D::Nil;
let mut v_arm=D::Nil;
let mut v_choices=D::Nil;
let mut v_empty=D::Nil;
let mut v_hint=D::Nil;
let mut v_k=D::Nil;
let mut v_kind=D::Nil;
let mut v_local=D::Nil;
let mut v_note=D::Nil;
let mut v_peers=D::Nil;
let mut v_reason=D::Nil;
let mut v_soft=D::Nil;
let mut v_strength=D::Nil;
let mut v_votes=D::Nil;
{let tmp=({let mut buf=Vec::new();for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_k=parts[0].clone();let v_seq=parts[1].clone();if !(((v_ids.clone().cmp_to("In",&v_seq.clone()))&&(v_k.clone().cmp_to("NotEq",&v_t.clone().field("key"))))){continue;}buf.push(v_k.clone());}seq(buf)}).ordered("normal");v_peers=tmp.clone();}
{let tmp=seq(vec![]);v_choices=tmp.clone();}
for row in v_peers.clone().iter(){v_k=row;{
{let tmp=k591_family(env,vec![v_t.clone(),env.word(vec![v_t.clone().field("raw"),v_k.clone()],false)]);v_kind=tmp.clone();}
if ((v_kind.clone()).yes()&&(v_paths.clone().at(v_k.clone()).cmp_to("Eq",&seq(vec![v_ids.clone()])))){
v_choices.clone().method("append",vec![seq(vec![v_k.clone(),v_kind.clone()])]);
}
}}
{let tmp=dict(vec![(ds("key"),v_t.clone().field("key")),(ds("alt"),ds("")),(ds("arms"),seq(vec![])),(ds("mode"),ds("erteleme")),(ds("strength"),di(0)),(ds("reason"),ds("uygun tür çifti yok")),(ds("family"),ds("")),(ds("note"),ds("")),(ds("hint"),db(false))]);v_empty=tmp.clone();}
if (v_locked.clone()).yes(){
v_empty.clone().extend_by(vec![(ds("mode"),ds("koruma")),(ds("reason"),ds("önceki karar sabit"))]);
}else{
if (!((v_ids.clone()).yes())||(v_paths.clone().method("get",vec![v_t.clone().field("key")]).cmp_to("NotEq",&seq(vec![v_ids.clone()])))){
v_empty.clone().extend_by(vec![(ds("reason"),ds("tabanda tekil dizi yok"))]);
}else{
if (builtin("len",vec![v_choices.clone()]).cmp_to("Gt",&di(1))){
v_empty.clone().extend_by(vec![(ds("reason"),ds("birden çok tür geçişi"))]);
}else{
if (v_choices.clone()).yes(){
{let tmp=v_choices.clone().at(di(0));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_k=parts[0].clone();v_kind=parts[1].clone();}
{let tmp=k591_support(env,vec![v_kind.clone(),v_t.clone(),v_left.clone(),v_right.clone()]);v_local=tmp.clone();}
{let tmp=(if (seq(vec![v_soft_left.clone(),v_soft_right.clone()]).cmp_to("NotEq",&seq(vec![v_left.clone(),v_right.clone()]))){k591_support(env,vec![v_kind.clone(),v_t.clone(),v_soft_left.clone(),v_soft_right.clone()])}else{v_local.clone()});v_soft=tmp.clone();}
{let tmp=dict(vec![]);v_votes=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=({let lhs=db((v_arm.clone().cmp_to("Eq",&ds("genis"))));if !lhs.yes(){lhs}else{db((v_soft.clone().at(di(0)).cmp_to("Gt",&v_local.clone().at(di(0)))))}});v_hint=tmp.clone();}
{let tmp=(if (v_hint.clone()).yes(){v_soft.clone()}else{v_local.clone()});let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_strength=parts[0].clone();v_reason=parts[1].clone();v_note=parts[2].clone();}
{let tmp=({let lhs=db((v_strength.clone().cmp_to("Gt",&di(0))));if !lhs.yes(){lhs}else{({let lhs=db((v_arm.clone().cmp_to("Eq",&ds("genis"))));if lhs.yes(){lhs}else{db((v_strength.clone().cmp_to("Eq",&di(2))))}})}});v_active=tmp.clone();}
{let tmp=dict(vec![(D::Nil,v_empty.clone()),(ds("alt"),v_k.clone()),(ds("arms"),(if (v_active.clone()).yes(){seq(vec![v_arm.clone()])}else{seq(vec![])})),(ds("mode"),(if (v_active.clone()).yes(){ds("öneri")}else{ds("erteleme")})),(ds("strength"),v_strength.clone()),(ds("reason"),v_reason.clone()),(ds("family"),v_kind.clone()),(ds("note"),v_note.clone()),(ds("hint"),v_hint.clone())]);v_votes.clone().put(v_arm.clone(),tmp.clone());}
}}
return v_votes.clone();
}
}
}
}
return ({let mut buf=Vec::new();for item in seq(vec![ds("dar"),ds("genis")]).iter(){let v_arm=item;buf.push((v_arm.clone(),dict(vec![(D::Nil,v_empty.clone())])));}dict(buf)});
D::Nil }

// k591 L11
#[inline(never)]
pub(super) fn k591_family(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_alt=D::Nil;
let mut v_diffs=D::Nil;
let mut v_new=D::Nil;
let mut v_old=D::Nil;
let mut v_tag=D::Nil;

if !(((v_t.clone().field("key")).yes()&&(v_q.clone().field("key")).yes()&&(v_t.clone().field("key").cmp_to("NotEq",&v_q.clone().field("key")))&&(v_t.clone().field("pos").cmp_to("Eq",&v_q.clone().field("pos")))&&(k587_root(env,vec![v_t.clone()]).cmp_to("Eq",&k587_root(env,vec![v_q.clone()])))&&(v_t.clone().field("tags").cmp_to("Eq",&v_q.clone().field("tags")))&&(v_t.clone().field("end").cmp_to("NotEq",&v_q.clone().field("end"))))){
return ds("");
}
{let tmp=({let mut buf=Vec::new();for item in builtin("strict_zip",vec![v_t.clone().field("p").field("chain"),v_q.clone().field("p").field("chain")]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_a=parts[0].clone();let v_b=parts[1].clone();if !((v_a.clone().cmp_to("NotEq",&v_b.clone()))){continue;}buf.push(seq(vec![v_a.clone(),v_b.clone()]));}seq(buf)});v_diffs=tmp.clone();}
if (builtin("len",vec![v_diffs.clone()]).cmp_to("NotEq",&di(1))){
return ds("");
}
{let tmp=v_diffs.clone().at(di(0));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);let parts_0=parts[0].clone().iter();assert_eq!(parts_0.len(),2);v_tag=parts_0[0].clone();v_old=parts_0[1].clone();let parts_1=parts[1].clone().iter();assert_eq!(parts_1.len(),2);v_alt=parts_1[0].clone();v_new=parts_1[1].clone();}
if ((v_tag.clone().cmp_to("NotEq",&v_alt.clone()))||(seq(vec![v_old.clone(),v_new.clone()]).cmp_to("NotEq",&seq(vec![v_t.clone().field("end"),v_q.clone().field("end")])))){
return ds("");
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_tag.clone().cmp_to("In",&seq(vec![ds("PART_DIK"),ds("PART_FUT")])))&&(unique(vec![v_old.clone(),v_new.clone()]).cmp_to("Eq",&unique(vec![ds("NOUN"),ds("ADJ")])))){
if (v_t.clone().field("tags").cut(di(-di(2).num()),D::Nil).cmp_to("Eq",&seq(vec![v_tag.clone(),(if (v_tag.clone().cmp_to("Eq",&ds("PART_DIK"))){ds("POSS_3_SING")}else{ds("POSS_2_PLUR")})]))){
return v_tag.clone();
}
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_tag.clone().cmp_to("Eq",&ds("WITH")))&&(v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("WITH")])))&&(seq(vec![v_old.clone(),v_new.clone()]).cmp_to("Eq",&seq(vec![ds("ADJ"),ds("ADV")])))){
return v_tag.clone();
}
return ds("");
D::Nil }

// k592 L101
#[inline(never)]
pub(super) fn k592_decide(env:&Frame,args:Vec<D>)->D {
assert!((8..=8).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_ids=args[1].clone();
let mut v_paths=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_sl=args[5].clone();
let mut v_sr=args[6].clone();
let mut v_lock=args[7].clone();
let mut v_arm=D::Nil;
let mut v_choices=D::Nil;
let mut v_hint=D::Nil;
let mut v_k=D::Nil;
let mut v_kind=D::Nil;
let mut v_local=D::Nil;
let mut v_pair=D::Nil;
let mut v_q=D::Nil;
let mut v_reason=D::Nil;
let mut v_result=D::Nil;
let mut v_score=D::Nil;
let mut v_seq=D::Nil;
let mut v_supported=D::Nil;
let mut v_v=D::Nil;
let mut v_wide=D::Nil;
{let tmp=db((v_lock.clone().cmp_to("Eq",&ds("ikileme kontrolü"))));v_pair=tmp.clone();}
{let tmp=seq(vec![]);v_choices=tmp.clone();}
for row in v_paths.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_k=parts[0].clone();v_seq=parts[1].clone();{
if (v_k.clone().cmp_to("Eq",&v_t.clone().field("key"))){
continue;
}
{let tmp=env.word(vec![v_t.clone().field("raw"),v_k.clone()],false);v_q=tmp.clone();}
if (v_pair.clone()).yes(){
if ((k587_root(env,vec![v_t.clone()]).cmp_to("NotEq",&k587_root(env,vec![v_q.clone()])))||(v_q.clone().field("tags")).yes()||(v_q.clone().field("pos").cmp_to("NotEq",&v_q.clone().field("end")))||(v_q.clone().field("end").cmp_to("NotEq",&ds("ADV")))){
continue;
}
{let tmp=k592_pair_evidence(env,vec![v_t.clone(),v_left.clone(),v_right.clone()]);v_local=tmp.clone();}
{let tmp=k592_pair_evidence(env,vec![v_t.clone(),v_sl.clone(),v_sr.clone()]);v_wide=tmp.clone();}
}else{
if (v_lock.clone()).yes(){
continue;
}else{
{let tmp=k592_support(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone()]);v_local=tmp.clone();}
{let tmp=(if (seq(vec![v_sl.clone(),v_sr.clone()]).cmp_to("NotEq",&seq(vec![v_left.clone(),v_right.clone()]))){k592_support(env,vec![v_t.clone(),v_q.clone(),v_sl.clone(),v_sr.clone()])}else{v_local.clone()});v_wide=tmp.clone();}
}
}
if ((v_local.clone().at(di(0))).yes()||(v_wide.clone().at(di(0))).yes()){
v_choices.clone().method("append",vec![seq(vec![v_k.clone(),(if (v_pair.clone()).yes(){ds("repeats")}else{k592_group(env,vec![v_t.clone(),v_q.clone()])}),v_local.clone(),v_wide.clone()])]);
}
}}
{let tmp=dict(vec![]);v_result=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("key"),v_t.clone().field("key")),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("strength"),di(0)),(ds("reason"),ds("ayırıcı kanıt yok")),(ds("mode"),ds("erteleme")),(ds("family"),ds("")),(ds("hint"),db(false)),(ds("partner"),ds(""))]);v_v=tmp.clone();}
{let tmp=v_v.clone();v_result.clone().put(v_arm.clone(),tmp.clone());}
if ((v_lock.clone()).yes()&&!((v_pair.clone()).yes())){
v_v.clone().extend_by(vec![(ds("mode"),ds("koruma")),(ds("reason"),v_lock.clone())]);
continue;
}
{let tmp=seq(vec![]);v_supported=tmp.clone();}
for row in v_choices.clone().iter(){let parts=row.iter();assert_eq!(parts.len(),4);v_k=parts[0].clone();v_kind=parts[1].clone();v_local=parts[2].clone();v_wide=parts[3].clone();{
{let tmp=({let lhs=db((v_arm.clone().cmp_to("Eq",&ds("genis"))));if !lhs.yes(){lhs}else{db((v_wide.clone().at(di(0)).cmp_to("Gt",&v_local.clone().at(di(0)))))}});v_hint=tmp.clone();}
{let tmp=(if (v_hint.clone()).yes(){v_wide.clone()}else{v_local.clone()});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_score=parts[0].clone();v_reason=parts[1].clone();}
if (v_score.clone()).yes(){
v_supported.clone().method("append",vec![seq(vec![v_k.clone(),v_kind.clone(),v_score.clone(),v_reason.clone(),v_hint.clone()])]);
}
}}
if (builtin("len",vec![v_supported.clone()]).cmp_to("NotEq",&di(1))){
if (v_supported.clone()).yes(){
v_v.clone().extend_by(vec![(ds("reason"),ds("birden çok destekli rakip"))]);
}else{
if (v_pair.clone()).yes(){
v_v.clone().extend_by(vec![(ds("reason"),ds("ikilemede ortak tür değişimi kanıtlanmadı"))]);
}
}
continue;
}
{let tmp=v_supported.clone().at(di(0));let parts=tmp.clone().iter();assert_eq!(parts.len(),5);v_k=parts[0].clone();v_kind=parts[1].clone();v_score=parts[2].clone();v_reason=parts[3].clone();v_hint=parts[4].clone();}
v_v.clone().extend_by(vec![(ds("alt"),v_k.clone()),(ds("family"),v_kind.clone()),(ds("strength"),v_score.clone()),(ds("reason"),v_reason.clone()),(ds("hint"),v_hint.clone())]);
if ((v_arm.clone().cmp_to("Eq",&ds("dar")))&&(v_score.clone().cmp_to("Lt",&di(2)))){
v_v.clone().extend_by(vec![(ds("mode"),ds("zayıf"))]);
}else{
if (!((v_ids.clone()).yes())||(v_ids.clone().cmp_to("NotIn",&v_paths.clone().method("get",vec![v_t.clone().field("key"),seq(vec![])])))||(builtin("len",vec![v_paths.clone().at(v_k.clone())]).cmp_to("NotEq",&di(1)))||!((v_paths.clone().at(v_k.clone()).at(di(0))).yes())){
v_v.clone().extend_by(vec![(ds("mode"),ds("belirsiz yol"))]);
}else{
if ((v_paths.clone().at(v_k.clone()).at(di(0)).cmp_to("Eq",&v_ids.clone()))||(db(({let mut found=false;'search:loop{for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_other=parts[0].clone();let v_seq=parts[1].clone();if !((v_other.clone().cmp_to("NotEq",&v_k.clone()))){continue;}if (v_paths.clone().at(v_k.clone()).at(di(0)).cmp_to("In",&v_seq.clone()))==true{found=true;break 'search;}}break;}found}))).yes()){
v_v.clone().extend_by(vec![(ds("mode"),ds("ortak dizi"))]);
}else{
v_v.clone().extend_by(vec![(ds("arms"),seq(vec![v_arm.clone()])),(ds("mode"),ds("öneri")),(ds("ids"),v_paths.clone().at(v_k.clone()).at(di(0)))]);
}
}
}
}}
return v_result.clone();
D::Nil }

// k592 L153
#[inline(never)]
pub(super) fn k592_bind_pairs(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_trace=args[0].clone();
let mut v_arm=D::Nil;
let mut v_j=D::Nil;
let mut v_paired=D::Nil;
let mut v_peer=D::Nil;
let mut v_v=D::Nil;
let mut v_votes=D::Nil;
let mut v_w=D::Nil;

for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=({let mut buf=Vec::new();for item in v_trace.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_j=parts[0].clone();let v_d=parts[1].clone();buf.push((v_j.clone(),v_d.clone().at(ds("decisions")).at(v_arm.clone())));}dict(buf)});v_votes=tmp.clone();}
{let tmp=dict(vec![]);v_paired=tmp.clone();}
for row in v_votes.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
if (!((v_v.clone().at(ds("arms"))).yes())||(v_v.clone().at(ds("family")).cmp_to("NotEq",&ds("repeats")))){
continue;
}
{let tmp=v_trace.clone().at(v_j.clone()).at(ds("peer"));v_peer=tmp.clone();}
{let tmp=v_votes.clone().method("get",vec![v_peer.clone()]);v_w=tmp.clone();}
if ((v_w.clone()).yes()&&(v_w.clone().at(ds("arms"))).yes()&&(v_w.clone().at(ds("family")).cmp_to("Eq",&ds("repeats")))&&(v_peer.clone().cmp_to("NotEq",&v_j.clone()))&&(v_trace.clone().at(v_peer.clone()).at(ds("peer")).cmp_to("Eq",&v_j.clone()))&&(v_w.clone().at(ds("key")).cmp_to("Eq",&v_v.clone().at(ds("key"))))&&(v_w.clone().at(ds("alt")).cmp_to("Eq",&v_v.clone().at(ds("alt"))))){
{let tmp=v_peer.clone();v_paired.clone().put(v_j.clone(),tmp.clone());}
}
}}
for row in v_votes.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_v=parts[1].clone();{
if ((v_v.clone().at(ds("arms"))).yes()&&(v_v.clone().at(ds("family")).cmp_to("Eq",&ds("repeats")))){
if (v_j.clone().cmp_to("In",&v_paired.clone())){
v_v.clone().extend_by(vec![(ds("partner"),v_paired.clone().at(v_j.clone()))]);
}else{
v_v.clone().extend_by(vec![(ds("arms"),seq(vec![])),(ds("ids"),seq(vec![])),(ds("mode"),ds("erteleme")),(ds("reason"),ds("ikilemenin diğer öğesi uygun değil"))]);
}
}
}}
}}
D::Nil }

// i593 L31
#[inline(never)]
pub(super) fn i593_across(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_units=args[0].clone();
let mut v_words=args[1].clone();
let mut v_side=args[2].clone();
let mut v_step=args[3].clone();
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_w=D::Nil;
let mut v_window=D::Nil;

if (!((v_side.clone()).yes())||(v_words.clone().at(v_side.clone().at(di(-di(1).num()))).field("raw").cmp_to("NotEq",&ds(",")))){
return seq(vec![]);
}
{let tmp=v_side.clone().at(di(-di(1).num()));v_i=tmp.clone();}
{let tmp=seq(vec![]);v_window=tmp.clone();}
for row in builtin("range",vec![v_i.clone().plus(v_step.clone()),(if (v_step.clone().cmp_to("Gt",&di(0))){builtin("len",vec![v_units.clone()])}else{di(-di(1).num())}),v_step.clone()]).iter(){v_j=row;{
{let tmp=v_words.clone().at(v_j.clone());v_w=tmp.clone();}
if (v_units.clone().at(v_j.clone()).field("kind").cmp_to("Eq",&ds("LAYOUT"))){
if !((db(({let mut found=true;'search:loop{for item in v_w.clone().field("raw").iter(){let v_c=item;if (v_c.clone().cmp_to("In",&ds(" \t ")))==false{found=false;break 'search;}}break;}found}))).yes()){
break;
}
continue;
}
if ((v_units.clone().at(v_i.clone()).field("group").cmp_to("Is",&D::Nil))||(v_units.clone().at(v_j.clone()).field("group").cmp_to("NotEq",&v_units.clone().at(v_i.clone()).field("group")))||(v_w.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("!"),ds("?"),ds("…"),ds(";"),ds(":"),ds(","),ds("("),ds(")"),ds("\""),ds("'"),ds("“"),ds("”")])))){
break;
}
v_window.clone().method("append",vec![v_w.clone()]);
if (builtin("len",vec![v_window.clone()]).cmp_to("Eq",&di(10))){
break;
}
}}
return v_window.clone();
D::Nil }

// k593 L103
#[inline(never)]
pub(super) fn k593_decide(env:&Frame,args:Vec<D>)->D {
assert!((8..=10).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_ids=args[1].clone();
let mut v_paths=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_sl=args[5].clone();
let mut v_sr=args[6].clone();
let mut v_lock=args[7].clone();
let mut v_before=args.get(8).cloned().unwrap_or_else(|| seq(vec![]));
let mut v_after=args.get(9).cloned().unwrap_or_else(|| seq(vec![]));
let mut v_arm=D::Nil;
let mut v_bucket=D::Nil;
let mut v_evidence=D::Nil;
let mut v_hint=D::Nil;
let mut v_holds=D::Nil;
let mut v_k=D::Nil;
let mut v_kind=D::Nil;
let mut v_local=D::Nil;
let mut v_options=D::Nil;
let mut v_q=D::Nil;
let mut v_review=D::Nil;
let mut v_score=D::Nil;
let mut v_soft=D::Nil;
let mut v_v=D::Nil;
let mut v_votes=D::Nil;
let mut v_why=D::Nil;

{let tmp=dict(vec![]);v_evidence=tmp.clone();}
for row in v_paths.clone().ordered("normal").iter(){v_k=row;{
if ((v_k.clone().cmp_to("Eq",&v_t.clone().field("key")))||(v_lock.clone()).yes()){
continue;
}
{let tmp=env.word(vec![v_t.clone().field("raw"),v_k.clone()],false);v_q=tmp.clone();}
{let tmp=k593_compare(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone(),v_before.clone(),v_after.clone()]);v_local=tmp.clone();}
{let tmp=(if ((v_sl.clone().cmp_to("NotEq",&v_left.clone()))||(v_sr.clone().cmp_to("NotEq",&v_right.clone()))){k593_compare(env,vec![v_t.clone(),v_q.clone(),v_sl.clone(),v_sr.clone(),v_before.clone(),v_after.clone()])}else{v_local.clone()});v_soft=tmp.clone();}
if ((v_local.clone().at(di(1))).yes()||(v_soft.clone().at(di(1))).yes()){
{let tmp=seq(vec![v_local.clone(),v_soft.clone()]);v_evidence.clone().put(v_k.clone(),tmp.clone());}
}
}}
{let tmp=dict(vec![]);v_votes=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("key"),v_t.clone().field("key")),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("strength"),di(0)),(ds("mode"),ds("erteleme")),(ds("family"),ds("")),(ds("reason"),ds("ayırıcı kanıt yok")),(ds("hint"),db(false))]);v_v=tmp.clone();}
{let tmp=v_v.clone();v_votes.clone().put(v_arm.clone(),tmp.clone());}
if (v_lock.clone()).yes(){
v_v.clone().extend_by(vec![(ds("mode"),ds("koruma")),(ds("reason"),v_lock.clone())]);
continue;
}
{let tmp=seq(vec![seq(vec![]),seq(vec![]),seq(vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_options=parts[0].clone();v_review=parts[1].clone();v_holds=parts[2].clone();}
for row in v_evidence.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_k=parts[0].clone();let parts_1=parts[1].clone().iter();assert_eq!(parts_1.len(),2);v_local=parts_1[0].clone();v_soft=parts_1[1].clone();{
{let tmp=({let lhs=db((v_arm.clone().cmp_to("Eq",&ds("genis"))));if !lhs.yes(){lhs}else{({let lhs=db(!((v_local.clone().at(di(1))).yes()));if !lhs.yes(){lhs}else{builtin("bool",vec![v_soft.clone().at(di(1))])}})}});v_hint=tmp.clone();}
{let tmp=(if (v_hint.clone()).yes(){v_soft.clone()}else{v_local.clone()});let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_score=parts[0].clone();v_kind=parts[1].clone();v_why=parts[2].clone();}
if (v_kind.clone()).yes(){
{let tmp=(if (v_score.clone().cmp_to("Gt",&di(0))){v_options.clone()}else{(if (v_score.clone().cmp_to("Eq",&di(-di(1).num()))){v_review.clone()}else{v_holds.clone()})});v_bucket=tmp.clone();}
v_bucket.clone().method("append",vec![seq(vec![v_k.clone(),v_score.clone(),v_kind.clone(),v_why.clone(),v_hint.clone()])]);
}
}}
if (v_review.clone()).yes(){
v_v.clone().extend_by(vec![(ds("mode"),ds("inceleme")),(ds("family"),v_review.clone().at(di(0)).at(di(2))),(ds("reason"),v_review.clone().at(di(0)).at(di(3))),(ds("hint"),v_review.clone().at(di(0)).at(di(4)))]);
}else{
if (builtin("len",vec![v_options.clone()]).cmp_to("Gt",&di(1))){
v_v.clone().extend_by(vec![(ds("reason"),ds("birden çok destekli rakip"))]);
}else{
if (v_options.clone()).yes(){
{let tmp=v_options.clone().at(di(0));let parts=tmp.clone().iter();assert_eq!(parts.len(),5);v_k=parts[0].clone();v_score=parts[1].clone();v_kind=parts[2].clone();v_why=parts[3].clone();v_hint=parts[4].clone();}
v_v.clone().extend_by(vec![(ds("alt"),v_k.clone()),(ds("strength"),v_score.clone()),(ds("family"),v_kind.clone()),(ds("reason"),v_why.clone()),(ds("hint"),v_hint.clone())]);
if ((v_arm.clone().cmp_to("Eq",&ds("dar")))&&(v_score.clone().cmp_to("Lt",&di(2)))){
v_v.clone().extend_by(vec![(ds("mode"),ds("zayıf"))]);
}else{
if (!((v_ids.clone()).yes())||(v_ids.clone().cmp_to("NotIn",&v_paths.clone().method("get",vec![v_t.clone().field("key"),seq(vec![])])))||(builtin("len",vec![v_paths.clone().at(v_k.clone())]).cmp_to("NotEq",&di(1)))||!((v_paths.clone().at(v_k.clone()).at(di(0))).yes())){
v_v.clone().extend_by(vec![(ds("mode"),ds("belirsiz yol"))]);
}else{
if (db(({let mut found=false;'search:loop{for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_other=parts[0].clone();let v_seq=parts[1].clone();if !((v_other.clone().cmp_to("NotEq",&v_k.clone()))){continue;}if (v_paths.clone().at(v_k.clone()).at(di(0)).cmp_to("In",&v_seq.clone()))==true{found=true;break 'search;}}break;}found}))).yes(){
v_v.clone().extend_by(vec![(ds("mode"),ds("ortak dizi"))]);
}else{
v_v.clone().extend_by(vec![(ds("arms"),seq(vec![v_arm.clone()])),(ds("mode"),ds("öneri")),(ds("ids"),v_paths.clone().at(v_k.clone()).at(di(0)))]);
}
}
}
}else{
if (v_holds.clone()).yes(){
v_v.clone().extend_by(vec![(ds("family"),v_holds.clone().at(di(0)).at(di(2))),(ds("reason"),v_holds.clone().at(di(0)).at(di(3))),(ds("hint"),v_holds.clone().at(di(0)).at(di(4)))]);
}
}
}
}
}}
return seq(vec![v_votes.clone(),v_evidence.clone()]);
D::Nil }

// k594 L127
#[inline(never)]
pub(super) fn k594_decide(env:&Frame,args:Vec<D>)->D {
assert!((8..=10).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_ids=args[1].clone();
let mut v_paths=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_sl=args[5].clone();
let mut v_sr=args[6].clone();
let mut v_lock=args[7].clone();
let mut v_before=args.get(8).cloned().unwrap_or_else(|| seq(vec![]));
let mut v_after=args.get(9).cloned().unwrap_or_else(|| seq(vec![]));
let mut v_arm=D::Nil;
let mut v_bucket=D::Nil;
let mut v_evidence=D::Nil;
let mut v_hint=D::Nil;
let mut v_holds=D::Nil;
let mut v_k=D::Nil;
let mut v_kind=D::Nil;
let mut v_local=D::Nil;
let mut v_main=D::Nil;
let mut v_options=D::Nil;
let mut v_q=D::Nil;
let mut v_review=D::Nil;
let mut v_score=D::Nil;
let mut v_soft=D::Nil;
let mut v_v=D::Nil;
let mut v_votes=D::Nil;
let mut v_why=D::Nil;
let mut v_wide=D::Nil;

{let tmp=dict(vec![]);v_evidence=tmp.clone();}
{let tmp=k594_evidence_for(env,vec![v_t.clone(),v_left.clone(),v_right.clone(),v_after.clone()]);v_main=tmp.clone();}
{let tmp=(if ((v_sl.clone().cmp_to("NotEq",&v_left.clone()))||(v_sr.clone().cmp_to("NotEq",&v_right.clone()))){k594_evidence_for(env,vec![v_t.clone(),v_sl.clone(),v_sr.clone(),v_after.clone()])}else{v_main.clone()});v_wide=tmp.clone();}
for row in v_paths.clone().ordered("normal").iter(){v_k=row;{
if ((v_k.clone().cmp_to("Eq",&v_t.clone().field("key")))||(v_lock.clone()).yes()){
continue;
}
{let tmp=env.word(vec![v_t.clone().field("raw"),v_k.clone()],false);v_q=tmp.clone();}
{let tmp=k594_compare(env,vec![v_t.clone(),v_q.clone(),v_main.clone()]);v_local=tmp.clone();}
{let tmp=(if (v_wide.clone().cmp_to("NotEq",&v_main.clone())){k594_compare(env,vec![v_t.clone(),v_q.clone(),v_wide.clone()])}else{v_local.clone()});v_soft=tmp.clone();}
if ((v_local.clone().at(di(1))).yes()||(v_soft.clone().at(di(1))).yes()){
{let tmp=seq(vec![v_local.clone(),v_soft.clone()]);v_evidence.clone().put(v_k.clone(),tmp.clone());}
}
}}
{let tmp=dict(vec![]);v_votes=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("key"),v_t.clone().field("key")),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("strength"),di(0)),(ds("mode"),ds("erteleme")),(ds("family"),ds("")),(ds("reason"),ds("ayırıcı kanıt yok")),(ds("hint"),db(false))]);v_v=tmp.clone();}
{let tmp=v_v.clone();v_votes.clone().put(v_arm.clone(),tmp.clone());}
if (v_lock.clone()).yes(){
v_v.clone().extend_by(vec![(ds("mode"),ds("koruma")),(ds("reason"),v_lock.clone())]);
continue;
}
{let tmp=seq(vec![seq(vec![]),seq(vec![]),seq(vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_options=parts[0].clone();v_review=parts[1].clone();v_holds=parts[2].clone();}
for row in v_evidence.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_k=parts[0].clone();let parts_1=parts[1].clone().iter();assert_eq!(parts_1.len(),2);v_local=parts_1[0].clone();v_soft=parts_1[1].clone();{
{let tmp=({let lhs=db((v_arm.clone().cmp_to("Eq",&ds("genis"))));if !lhs.yes(){lhs}else{({let lhs=db(!((v_local.clone().at(di(1))).yes()));if !lhs.yes(){lhs}else{builtin("bool",vec![v_soft.clone().at(di(1))])}})}});v_hint=tmp.clone();}
{let tmp=(if (v_hint.clone()).yes(){v_soft.clone()}else{v_local.clone()});let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_score=parts[0].clone();v_kind=parts[1].clone();v_why=parts[2].clone();}
if (v_kind.clone()).yes(){
{let tmp=(if (v_score.clone().cmp_to("Gt",&di(0))){v_options.clone()}else{(if (v_score.clone().cmp_to("Eq",&di(-di(1).num()))){v_review.clone()}else{v_holds.clone()})});v_bucket=tmp.clone();}
v_bucket.clone().method("append",vec![seq(vec![v_k.clone(),v_score.clone(),v_kind.clone(),v_why.clone(),v_hint.clone()])]);
}
}}
if (v_review.clone()).yes(){
v_v.clone().extend_by(vec![(ds("mode"),ds("inceleme")),(ds("family"),v_review.clone().at(di(0)).at(di(2))),(ds("reason"),v_review.clone().at(di(0)).at(di(3))),(ds("hint"),v_review.clone().at(di(0)).at(di(4)))]);
}else{
if (builtin("len",vec![v_options.clone()]).cmp_to("Gt",&di(1))){
v_v.clone().extend_by(vec![(ds("mode"),ds("rakip")),(ds("family"),v_options.clone().at(di(0)).at(di(2))),(ds("reason"),v_options.clone().at(di(0)).at(di(3)).plus(ds(", birden çok uyumlu aday")))]);
}else{
if (v_options.clone()).yes(){
{let tmp=v_options.clone().at(di(0));let parts=tmp.clone().iter();assert_eq!(parts.len(),5);v_k=parts[0].clone();v_score=parts[1].clone();v_kind=parts[2].clone();v_why=parts[3].clone();v_hint=parts[4].clone();}
v_v.clone().extend_by(vec![(ds("alt"),v_k.clone()),(ds("strength"),v_score.clone()),(ds("family"),v_kind.clone()),(ds("reason"),v_why.clone()),(ds("hint"),v_hint.clone())]);
if ((v_arm.clone().cmp_to("Eq",&ds("dar")))&&(v_score.clone().cmp_to("Lt",&di(2)))){
v_v.clone().extend_by(vec![(ds("mode"),ds("zayıf"))]);
}else{
if (!((v_ids.clone()).yes())||(v_ids.clone().cmp_to("NotIn",&v_paths.clone().method("get",vec![v_t.clone().field("key"),seq(vec![])])))||(builtin("len",vec![v_paths.clone().at(v_k.clone())]).cmp_to("NotEq",&di(1)))||!((v_paths.clone().at(v_k.clone()).at(di(0))).yes())){
v_v.clone().extend_by(vec![(ds("mode"),ds("belirsiz yol"))]);
}else{
if (db(({let mut found=false;'search:loop{for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_other=parts[0].clone();let v_seq=parts[1].clone();if !((v_other.clone().cmp_to("NotEq",&v_k.clone()))){continue;}if (v_paths.clone().at(v_k.clone()).at(di(0)).cmp_to("In",&v_seq.clone()))==true{found=true;break 'search;}}break;}found}))).yes(){
v_v.clone().extend_by(vec![(ds("mode"),ds("ortak dizi"))]);
}else{
v_v.clone().extend_by(vec![(ds("arms"),seq(vec![v_arm.clone()])),(ds("mode"),ds("öneri")),(ds("ids"),v_paths.clone().at(v_k.clone()).at(di(0)))]);
}
}
}
}else{
if (v_holds.clone()).yes(){
v_v.clone().extend_by(vec![(ds("family"),v_holds.clone().at(di(0)).at(di(2))),(ds("reason"),v_holds.clone().at(di(0)).at(di(3))),(ds("hint"),v_holds.clone().at(di(0)).at(di(4)))]);
}
}
}
}
}}
return seq(vec![v_votes.clone(),v_evidence.clone()]);
D::Nil }

// k596 L27
#[inline(never)]
pub(super) fn k596_decide(env:&Frame,args:Vec<D>)->D {
assert!((8..=10).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_ids=args[1].clone();
let mut v_paths=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_sl=args[5].clone();
let mut v_sr=args[6].clone();
let mut v_lock=args[7].clone();
let mut v_before=args.get(8).cloned().unwrap_or_else(|| seq(vec![]));
let mut v_after=args.get(9).cloned().unwrap_or_else(|| seq(vec![]));
let mut v__=D::Nil;
let mut v_args=D::Nil;
let mut v_arm=D::Nil;
let mut v_ok=D::Nil;
let mut v_old=D::Nil;
let mut v_prior=D::Nil;
let mut v_proof=D::Nil;
let mut v_tag=D::Nil;
let mut v_v=D::Nil;
let mut v_votes=D::Nil;
let mut v_why=D::Nil;

{let tmp=seq(vec![v_t.clone(),v_ids.clone(),v_paths.clone(),v_left.clone(),v_right.clone(),v_sl.clone(),v_sr.clone(),v_lock.clone(),v_before.clone(),v_after.clone()]);v_args=tmp.clone();}
{let tmp=k595_decide(env,{let mut flat=Vec::new();flat.extend(v_args.clone().iter());flat});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_votes=parts[0].clone();v_proof=parts[1].clone();}
{let tmp=D::Nil;v_prior=tmp.clone();}
for row in v_votes.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_arm=parts[0].clone();v_v=parts[1].clone();{
v_v.clone().extend_by(vec![(ds("proposed"),builtin("bool",vec![v_v.clone().at(ds("arms"))])),(ds("basis"),ds("")),(ds("owner_pos"),ds("")),(ds("predicate"),ds("")),(ds("direct"),db(false))]);
if !((v_v.clone().at(ds("arms"))).yes()){
continue;
}
if (v_prior.clone().cmp_to("Is",&D::Nil)){
{let tmp=k594_decide(env,{let mut flat=Vec::new();flat.extend(v_args.clone().iter());flat});let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_prior=parts[0].clone();v__=parts[1].clone();}
}
{let tmp=v_prior.clone().at(v_arm.clone());v_old=tmp.clone();}
v_v.clone().extend_by(vec![(ds("owner_pos"),(if (v_left.clone()).yes(){v_left.clone().at(di(0)).field("end")}else{ds("")})),(ds("predicate"),(if (v_right.clone()).yes(){v_right.clone().at(di(0)).field("key")}else{D::Nil})),(ds("direct"),builtin("bool",vec![({let lhs=v_right.clone();if !lhs.yes(){lhs}else{v_right.clone().at(di(0)).field("finite")}})]))]);
if ((v_old.clone().at(ds("arms"))).yes()&&(v_old.clone().at(ds("alt")).cmp_to("Eq",&v_v.clone().at(ds("alt"))))&&(v_old.clone().at(ds("ids")).cmp_to("Eq",&v_v.clone().at(ds("ids"))))){
{let tmp=ds("ortak");v_v.clone().put(ds("basis"),tmp.clone());}
continue;
}
if (v_v.clone().at(ds("family")).cmp_to("In",&unique(vec![ds("POSS_2_SING"),ds("POSS_3_SING"),ds("POSS_3_PLUR")]))){
{let tmp=k596_link(env,vec![v_arm.clone(),v_t.clone(),v_v.clone(),v_left.clone(),v_right.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_ok=parts[0].clone();v_tag=parts[1].clone();v_why=parts[2].clone();}
}else{
{let tmp=seq(vec![db(false),ds("tür"),ds("ek iyelik kanıtının dışında")]);let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_ok=parts[0].clone();v_tag=parts[1].clone();v_why=parts[2].clone();}
}
{let tmp=v_tag.clone();v_v.clone().put(ds("basis"),tmp.clone());}
if (v_ok.clone()).yes(){
v_v.clone().put(ds("reason"),v_v.clone().at(ds("reason")).plus(ds(", ").plus(v_why.clone())));
}else{
v_v.clone().extend_by(vec![(ds("arms"),seq(vec![])),(ds("ids"),seq(vec![])),(ds("mode"),ds("erteleme")),(ds("reason"),v_why.clone())]);
}
}}
return seq(vec![v_votes.clone(),v_proof.clone()]);
D::Nil }

// k595 L83
#[inline(never)]
pub(super) fn k595_admitted(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_ids=args[1].clone();
let mut v_paths=args[2].clone();
let mut v_arm=args[3].clone();
let mut v_v=args[4].clone();
let mut v_k=D::Nil;
let mut v_q=D::Nil;

{let tmp=v_v.clone().at(ds("alt"));v_k=tmp.clone();}
if (!((v_ids.clone()).yes())||(v_ids.clone().cmp_to("NotIn",&v_paths.clone().method("get",vec![v_t.clone().field("key"),seq(vec![])])))||(v_k.clone().cmp_to("Eq",&v_t.clone().field("key")))||(builtin("len",vec![v_paths.clone().method("get",vec![v_k.clone(),seq(vec![])])]).cmp_to("NotEq",&di(1)))||!((v_paths.clone().at(v_k.clone()).at(di(0))).yes())||(v_paths.clone().at(v_k.clone()).at(di(0)).cmp_to("Eq",&v_ids.clone()))){
return db(false);
}
{let tmp=env.word(vec![v_t.clone().field("raw"),v_k.clone()],false);v_q=tmp.clone();}
if ((v_v.clone().at(ds("family")).cmp_to("In",&unique(vec![ds("POSS_2_SING"),ds("POSS_3_SING"),ds("POSS_3_PLUR")])))&&(!((k595_same_head(env,vec![v_t.clone(),v_q.clone()])).yes())||(k595_poss(env,vec![v_q.clone()]).cmp_to("NotEq",&v_v.clone().at(ds("family")))))){
return db(false);
}
if !((db(({let mut found=false;'search:loop{for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_other=parts[0].clone();let v_seq=parts[1].clone();if !((v_other.clone().cmp_to("NotEq",&v_k.clone()))){continue;}if (v_paths.clone().at(v_k.clone()).at(di(0)).cmp_to("In",&v_seq.clone()))==true{found=true;break 'search;}}break;}found}))).yes()){
return db(true);
}
return ({let lhs=db((v_arm.clone().cmp_to("Eq",&ds("genis"))));if !lhs.yes(){lhs}else{({let lhs=db((v_v.clone().at(ds("strength")).cmp_to("Eq",&di(2))));if !lhs.yes(){lhs}else{({let lhs=db(!((v_v.clone().at(ds("hint"))).yes()));if !lhs.yes(){lhs}else{({let lhs=db((v_v.clone().at(ds("family")).cmp_to("In",&unique(vec![ds("POSS_2_SING"),ds("POSS_3_SING"),ds("POSS_3_PLUR")]))));if !lhs.yes(){lhs}else{k595_paired_change(env,vec![v_t.clone(),v_q.clone(),v_paths.clone()])}})}})}})}});
D::Nil }

// k597 L81
#[inline(never)]
pub(super) fn k597_decide(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_paths=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_lock=args[4].clone();
let mut v_alt=D::Nil;
let mut v_level=D::Nil;
let mut v_signal=D::Nil;
let mut v_why=D::Nil;
{let tmp=k597_rival(env,vec![v_t.clone(),v_paths.clone()]);v_alt=tmp.clone();}
{let tmp=(if (v_alt.clone()).yes(){k597_evidence(env,vec![v_t.clone(),v_left.clone(),v_right.clone()])}else{seq(vec![di(0),ds(""),ds("uygun çoklu yol rakibi yok")])});let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_level=parts[0].clone();v_signal=parts[1].clone();v_why=parts[2].clone();}
return dict(vec![(ds("alt"),v_alt.clone()),(ds("level"),v_level.clone()),(ds("signal"),v_signal.clone()),(ds("reason"),v_why.clone()),(ds("arms"),({let mut buf=Vec::new();for item in seq(vec![ds("dar"),ds("genis")]).iter(){let v_k=item;if !((!((v_lock.clone()).yes())&&(v_level.clone().cmp_to("GtE",&(if (v_k.clone().cmp_to("Eq",&ds("dar"))){di(2)}else{di(1)}))))){continue;}buf.push(v_k.clone());}seq(buf)}))]);
D::Nil }

// k570 L10
#[inline(never)]
pub(super) fn k570_pair(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_key=args[0].clone();
let mut v_alt=args[1].clone();
let mut v_p=D::Nil;
let mut v_q=D::Nil;
if (!((v_key.clone()).yes())||!((v_alt.clone()).yes())){
return db(false);
}
{let tmp=seq(vec![env.path(v_key.clone()),env.path(v_alt.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_p=parts[0].clone();v_q=parts[1].clone();}
return builtin("bool",vec![({let lhs=db((v_p.clone().field("root").cmp_to("Eq",&v_q.clone().field("root"))));if !lhs.yes(){lhs}else{({let lhs=db((v_p.clone().field("pos").cmp_to("Eq",&v_q.clone().field("pos"))&&v_q.clone().field("pos").cmp_to("Eq",&v_p.clone().field("end"))&&v_p.clone().field("end").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN"))));if !lhs.yes(){lhs}else{({let lhs=v_p.clone().field("tags");if !lhs.yes(){lhs}else{({let lhs=v_q.clone().field("tags");if !lhs.yes(){lhs}else{({let lhs=db((v_p.clone().field("chain").cut(D::Nil,di(-di(1).num())).cmp_to("Eq",&v_q.clone().field("chain").cut(D::Nil,di(-di(1).num())))));if !lhs.yes(){lhs}else{db((unique(vec![v_p.clone().field("tags").at(di(-di(1).num())),v_q.clone().field("tags").at(di(-di(1).num()))]).cmp_to("Eq",&unique(vec![ds("POSS_3_SING"),ds("CASE_ACC")]))))}})}})}})}})}})]);
D::Nil }

// k570 L61
#[inline(never)]
pub(super) fn k570_decide(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_key=args[0].clone();
let mut v_alt=args[1].clone();
let mut v_keys=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_p=D::Nil;
let mut v_plural=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;

if (!((k570_pair(env,vec![v_key.clone(),v_alt.clone()])).yes())||(v_key.clone().cmp_to("NotIn",&v_keys.clone()))||(v_alt.clone().cmp_to("NotIn",&v_keys.clone()))){
panic!("P570 aday çifti");
}
{let tmp=env.path(v_key.clone());v_p=tmp.clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_l=parts[0].clone();v_m=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_r=parts[0].clone();v_s=parts[1].clone();}
{let tmp=k570_plural_keys(env,vec![v_key.clone(),v_keys.clone()]);v_plural=tmp.clone();}
let f_vote=|args:Vec<D>|->D {
assert!((1..=3).contains(&args.len()));
let mut v_reason=args[0].clone();
let mut v_strong=args.get(1).cloned().unwrap_or_else(|| db(false));
let mut v_weak=args.get(2).cloned().unwrap_or_else(|| db(false));
return dict(vec![(ds("reason"),v_reason.clone()),(ds("dar"),builtin("bool",vec![v_strong.clone()])),(ds("genis"),builtin("bool",vec![({let lhs=v_strong.clone();if lhs.yes(){lhs}else{v_weak.clone()}})])),(ds("direction"),env.path(v_alt.clone()).field("tags").at(di(-di(1).num()))),(ds("plural"),builtin("list",vec![v_plural.clone()]))]);
D::Nil };
if (v_p.clone().field("tags").at(di(-di(1).num())).cmp_to("Eq",&ds("CASE_ACC"))){
if !(((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_l.clone().field("end").cmp_to("In",&seq(vec![ds("NOUN"),ds("PROPN"),ds("PRON")]))))){
return f_vote(vec![ds("açık tamlayan yok")]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&((v_l.clone().field("p").field("root").cmp_to("In",&unique(vec![ds("ben"),ds("sen"),ds("biz"),ds("siz")])))||(v_l.clone().method("starts",vec![ds("POSS_1_"),ds("POSS_2_")])).yes())){
return f_vote(vec![ds("birinci veya ikinci kişi")]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_l.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_r.clone().field("part")).yes()){
return f_vote(vec![ds("çoğul zamir ve yan cümle"),db(true)]);
}
if ((v_r.clone().field("raw").cut(D::Nil,di(1)).method("isdigit",vec![])).yes()||(v_r.clone().field("pos").cmp_to("Eq",&ds("NUM")))){
return f_vote(vec![ds("tamlayanı izleyen ölçü öbeği"),db(true)]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("PROPN")))&&(ds("NUMBER_PL").cmp_to("In",&v_p.clone().field("tags")))&&(v_r.clone().field("raw").cmp_to("Eq",&ds(",")))){
return f_vote(vec![ds("özel adlı tamlayan ve çoğul ad sınırı"),db(true)]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("PROPN")))&&(v_m.clone().field("pos").cmp_to("In",&seq(vec![ds("PROPN"),ds("NUM")])))&&(v_r.clone().method("has",vec![ds("CASE_LOC"),ds("CASE_INS")])).yes()){
return f_vote(vec![ds("çok sözcüklü tamlayan ve sağdaki hâl"),db(true)]);
}
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_r.clone().field("finite")).yes()&&!((v_r.clone().method("has",vec![ds("VOICE_PASS")])).yes())){
return f_vote(vec![ds("ilgi ekine karşı çekimli eylem"),db(false),db(true)]);
}
return f_vote(vec![ds("yalnız ilgi eki"),db(false),db(true)]);
}
if (db(({let mut found=false;'search:loop{for item in v_left.clone().cut(D::Nil,di(3)).iter(){let v_w=item;if (v_w.clone().method("has",vec![ds("CASE_GEN")])).yes()==true{found=true;break 'search;}}break;}found}))).yes(){
return f_vote(vec![ds("tamlayan yakın")]);
}
if (v_r.clone().field("pos").cmp_to("NotEq",&ds("VERB"))){
return f_vote(vec![ds("eylem bağı yok")]);
}
if (v_r.clone().method("has",vec![ds("VOICE_PASS")])).yes(){
return f_vote(vec![ds("edilgen çatı")]);
}
if (v_r.clone().field("p").field("root").cmp_to("In",&unique(vec![ds("ol"),ds("i"),ds("değil"),ds("bulun"),ds("gel"),ds("git"),ds("başla"),ds("kal"),ds("var"),ds("yok")]))){
return f_vote(vec![ds("ek fiil veya nesne desteği zayıf")]);
}
if ((v_plural.clone()).yes()&&(v_l.clone().field("part")).yes()&&(v_r.clone().field("part")).yes()&&(v_r.clone().method("has",vec![ds("CASE_ACC")])).yes()){
return f_vote(vec![ds("iki fiilimsi arasında çoğul iyelik rakibi")]);
}
if ((v_r.clone().method("has",vec![ds("INF_MAK")])).yes()&&((v_l.clone().method("has",vec![ds("REL_KI_ADJ")])).yes()||(v_l.clone().field("pos").cmp_to("Eq",&ds("ADP"))))){
return f_vote(vec![ds("ilgi sıfatı veya ilgeçten sonra mastar"),db(true)]);
}
if ((v_l.clone().field("part")).yes()&&(v_r.clone().method("starts",vec![ds("CONV_")])).yes()&&((v_l.clone().method("starts",vec![ds("POSS_2_")])).yes()||((v_l.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(v_s.clone().field("finite")).yes()&&(v_s.clone().method("has",vec![ds("TAM_IMP")])).yes()))){
return f_vote(vec![ds("niteleyen fiilimsi ve eylem zinciri"),db(true)]);
}
if ((v_l.clone().method("has",vec![ds("WITH"),ds("WITHOUT")])).yes()&&(v_r.clone().field("part")).yes()&&(v_r.clone().method("has",vec![ds("CASE_ABL")])).yes()){
return f_vote(vec![ds("türemiş niteleyici ve zaman yan cümlesi"),db(true)]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_r.clone().method("has",vec![ds("PART_AN")])).yes()&&((v_m.clone().field("part")).yes()||(v_m.clone().method("has",vec![ds("CASE_ABL")])).yes())){
return f_vote(vec![ds("bağlaçtan sonra sıfat-fiil nesnesi"),db(true)]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_r.clone().field("part")).yes()&&!((v_r.clone().method("has",vec![ds("CASE_GEN")])).yes())){
return f_vote(vec![ds("belirleyici ve fiilimsi"),db(true)]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_r.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_r.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_r.clone().method("starts",vec![ds("CASE_")])).yes()){
return f_vote(vec![ds("belirleyici ve çekimli eylem adı"),db(true)]);
}
if ((v_l.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_r.clone().method("has",vec![ds("TAM_FUT"),ds("PART_FUT")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_GEN")])).yes()){
return f_vote(vec![ds("bulunma ve gelecek zamanlı niteleme"),db(true)]);
}
if ((v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_m.clone().field("form").cmp_to("Eq",&ds("en")))&&(v_r.clone().field("finite")).yes()){
return f_vote(vec![ds("üstünlük derecesi ve yüklem"),db(true)]);
}
if ((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_r.clone().field("finite")).yes()){
return f_vote(vec![ds("ardışık belirtme adayları"),db(false),db(true)]);
}
if ((v_r.clone().field("finite")).yes()&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(db(({let mut found=false;'search:loop{for item in v_left.clone().cut(di(1),D::Nil).iter(){let v_w=item;if ((v_w.clone().field("p")).yes()&&(v_w.clone().field("p").field("root").cmp_to("Eq",&v_r.clone().field("p").field("root")))&&(v_w.clone().field("finite")).yes())==true{found=true;break 'search;}}break;}found}))).yes()){
return f_vote(vec![ds("paralel çekimli yüklemler"),db(true)]);
}
if ((v_r.clone().method("starts",vec![ds("CONV_")])).yes()&&(v_l.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_m.clone().field("pos").cmp_to("Eq",&ds("CONJ")))){
return f_vote(vec![ds("sıralı ad ve eylem zinciri"),db(false),db(true)]);
}
if ((v_l.clone().field("pos").cmp_to("In",&seq(vec![ds("NOUN"),ds("PROPN")])))&&!((v_l.clone().method("starts",vec![ds("CASE_")])).yes())&&(v_l.clone().field("end").cmp_to("In",&seq(vec![ds("NOUN"),ds("PROPN")])))){
return f_vote(vec![ds("ad tamlaması rakibi")]);
}
if ((v_r.clone().field("finite")).yes()||(v_r.clone().field("part")).yes()||(v_r.clone().method("starts",vec![ds("CONV_"),ds("INF_"),ds("VN_")])).yes()){
return f_vote(vec![ds("etken eylem ve zayıf nesne bağı"),db(false),db(true)]);
}
return f_vote(vec![ds("kanıt yetersiz")]);
D::Nil }

// k577 L7
#[inline(never)]
pub(super) fn k577_repeated(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_raw=args[0].clone();
let mut v_key=args[1].clone();
let mut v_alt=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_p=D::Nil;
let mut v_q=D::Nil;

{let tmp=seq(vec![env.path(v_key.clone()),env.path(v_alt.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_p=parts[0].clone();v_q=parts[1].clone();}
return ({let lhs=db((v_p.clone().field("pos").cmp_to("Eq",&ds("ADJ"))));if !lhs.yes(){lhs}else{({let lhs=db((v_q.clone().field("pos").cmp_to("Eq",&ds("ADV"))));if !lhs.yes(){lhs}else{({let lhs=db(!((v_p.clone().field("tags")).yes()));if !lhs.yes(){lhs}else{({let lhs=db(!((v_q.clone().field("tags")).yes()));if !lhs.yes(){lhs}else{db(({let mut found=false;'search:loop{for item in seq(vec![v_left.clone(),v_right.clone()]).iter(){let v_side=item;if !((v_side.clone()).yes()){continue;}if (env.lower(v_raw.clone()).cmp_to("Eq",&env.lower(v_side.clone().at(di(0)))))==true{found=true;break 'search;}}break;}found}))}})}})}})}});
D::Nil }

// k578 L9
#[inline(never)]
pub(super) fn k578_difference(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_a=args[0].clone();
let mut v_b=args[1].clone();
if (v_a.clone().field("root").cmp_to("NotEq",&v_b.clone().field("root"))){
return ds("kök");
}
if (v_a.clone().field("pos").cmp_to("NotEq",&v_b.clone().field("pos"))){
return ds("kök türü");
}
if (v_a.clone().field("end").cmp_to("NotEq",&v_b.clone().field("end"))){
return ds("son tür");
}
if (v_a.clone().field("chain").cmp_to("NotEq",&v_b.clone().field("chain"))){
return ds("ek zinciri");
}
return ds("aynı");
D::Nil }

// k579 L13
#[inline(never)]
pub(super) fn k579_question(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_before=args[0].clone();
let mut v_after=args[1].clone();
let mut v_a=D::Nil;
let mut v_b=D::Nil;
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_left=D::Nil;
let mut v_pairs=D::Nil;
let mut v_right=D::Nil;
let mut v_shared=D::Nil;
{let tmp=ds("WORDS").method("findall",vec![env.lower(ds("BOUNDARY").method("split",vec![v_before.clone()]).at(di(-di(1).num())))]).cut(di(-di(12).num()),D::Nil);v_left=tmp.clone();}
{let tmp=ds("WORDS").method("findall",vec![env.lower(ds("BOUNDARY").method("split",vec![v_after.clone()]).at(di(0)))]).cut(D::Nil,di(12));v_right=tmp.clone();}
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in builtin("range",vec![builtin("len",vec![v_left.clone()]).minus(di(1)),di(-di(1).num()),di(-di(1).num())]).iter(){let v_n=item;if !((v_left.clone().at(v_n.clone()).cmp_to("In",&unique(vec![ds("mı"),ds("mi"),ds("mu"),ds("mü")])))){continue;}buf.push(v_n.clone());}seq(buf)}),D::Nil]);v_i=tmp.clone();}
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in builtin("enumerate",vec![v_right.clone().cut(D::Nil,di(3))]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_n=parts[0].clone();let v_v=parts[1].clone();if !((v_v.clone().cmp_to("In",&unique(vec![ds("mı"),ds("mi"),ds("mu"),ds("mü")])))){continue;}buf.push(v_n.clone());}seq(buf)}),D::Nil]);v_j=tmp.clone();}
if ((v_i.clone().cmp_to("Is",&D::Nil))||(v_j.clone().cmp_to("Is",&D::Nil))||(v_i.clone().cmp_to("Eq",&di(0)))||(v_j.clone().cmp_to("Eq",&di(0)))){
return seq(vec![db(false),seq(vec![])]);
}
{let tmp=seq(vec![v_left.clone().cut(v_i.clone().plus(di(1)),D::Nil),v_right.clone().cut(v_j.clone().plus(di(1)),D::Nil)]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_a=parts[0].clone();v_b=parts[1].clone();}
{let tmp=builtin("set",vec![builtin("zip",vec![v_a.clone(),v_a.clone().cut(di(1),D::Nil)])]);v_pairs=tmp.clone();}
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in builtin("zip",vec![v_b.clone(),v_b.clone().cut(di(1),D::Nil)]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_x=parts[0].clone();let v_y=parts[1].clone();if !(((seq(vec![v_x.clone(),v_y.clone()]).cmp_to("In",&v_pairs.clone()))&&(v_x.clone().cmp_to("NotIn",&unique(vec![ds("mı"),ds("mi"),ds("mu"),ds("mü")])))&&(v_y.clone().cmp_to("NotIn",&unique(vec![ds("mı"),ds("mi"),ds("mu"),ds("mü")]))))){continue;}buf.push(seq(vec![v_x.clone(),v_y.clone()]));}seq(buf)}),seq(vec![])]);v_shared=tmp.clone();}
return seq(vec![db(true),v_shared.clone()]);
D::Nil }

// k580 L25
#[inline(never)]
pub(super) fn k580_evidence(env:&Frame,args:Vec<D>)->D {
assert!((6..=6).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_before=args[4].clone();
let mut v_after=args[5].clone();
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_same_root=D::Nil;
let mut v_u=D::Nil;
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_l=parts[0].clone();v_m=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
{let tmp=db((v_t.clone().field("p").field("root").cmp_to("Eq",&v_q.clone().field("p").field("root"))));v_same_root=tmp.clone();}
if ((v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("nominal")).yes()){
if ((v_q.clone().field("part")).yes()&&(v_q.clone().method("has",vec![ds("PART_FUT")])).yes()&&(v_q.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_t.clone().field("end").cmp_to("Eq",&ds("NOUN")))){
if ((v_s.clone().method("starts",vec![ds("CONV_")])).yes()&&((v_r.clone().method("starts",vec![ds("POSS_")])).yes()||(v_r.clone().method("has",vec![ds("CASE_ACC")])).yes())){
return seq(vec![seq(vec![ds("dar"),ds("genis")]),ds("kişi ekli gelecek sıfat-fiili, çekimli ad başı ve zarf-fiil")]);
}
if ((v_r.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_u.clone().field("end").cmp_to("Eq",&ds("ADJ")))){
return seq(vec![seq(vec![ds("dar"),ds("genis")]),ds("kişi ekli gelecek sıfat-fiili ve ilgi ekli adın ardından derece öbeği")]);
}
return seq(vec![seq(vec![]),ds("gelecek sıfat-fiili için ikinci bağ eksik")]);
}
if ((v_q.clone().method("has",vec![ds("PART_AOR")])).yes()&&(v_t.clone().field("finite")).yes()&&(v_t.clone().method("has",vec![ds("TAM_AOR")])).yes()&&(v_same_root.clone()).yes()&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()){
if ((v_s.clone().field("finite")).yes()&&(v_s.clone().field("p").field("root").cmp_to("Eq",&ds("gel")))&&(v_l.clone().field("nominal")).yes()){
return seq(vec![seq(vec![ds("dar"),ds("genis")]),ds("eylem öncesinde yönelme hâlli baş ve durum değişimi")]);
}
if ((v_s.clone().field("finite")).yes()&&(v_s.clone().field("p").field("root").cmp_to("Eq",&ds("gel")))){
return seq(vec![seq(vec![ds("genis")]),ds("yönelme hâlli baş ve durum değişimi")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&!((v_q.clone().field("tags")).yes())){
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_same_root.clone()).yes()){
if ((v_l.clone().field("form").cmp_to("Eq",&ds("en")))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&!((v_r.clone().method("starts",vec![ds("CASE_")])).yes())){
if ((v_s.clone().field("nominal")).yes()&&(v_u.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(3),di(6)).iter(){let v_w=item;if (v_w.clone().field("finite")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![seq(vec![ds("dar"),ds("genis")]),ds("üstünlük, yer veya zaman öbeği ve son yüklem")]);
}
if ((v_r.clone().method("has",vec![ds("VN_IS"),ds("VN_MA")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(1),di(6)).iter(){let v_w=item;if (v_w.clone().field("finite")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![seq(vec![ds("genis")]),ds("üstünlük ardından eylem adı ve yüklem")]);
}
}
if ((v_l.clone().field("nominal")).yes()&&!((v_r.clone().field("tags")).yes())&&(v_s.clone().field("part")).yes()&&(v_s.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_s.clone().method("starts",vec![ds("POSS_")])).yes()){
if ((v_m.clone().method("has",vec![ds("TAM_COND"),ds("COP_COND")])).yes()||(v_u.clone().field("pos").cmp_to("Eq",&ds("ADV")))){
return seq(vec![seq(vec![ds("dar"),ds("genis")]),ds("iki ad arasında niteleme ve ayrılma hâlli yan cümle")]);
}
return seq(vec![seq(vec![ds("genis")]),ds("ad başı ardından ayrılma hâlli yan cümle")]);
}
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_same_root.clone()).yes()&&!((v_t.clone().field("tags")).yes())){
if ((v_l.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_r.clone().field("part")).yes()&&(v_r.clone().field("p").field("root").cmp_to("In",&unique(vec![ds("gel"),ds("ol")])))){
if ((v_r.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&ds("ADP")))){
return seq(vec![seq(vec![ds("dar"),ds("genis")]),ds("yönelme, yardımcı fiilin kişi ekli sıfat-fiili ve ilgeç")]);
}
return seq(vec![seq(vec![ds("genis")]),ds("yönelme ve yardımcı fiil")]);
}
if ((k580_quoted(env,vec![v_before.clone(),v_after.clone(),seq(vec![v_r.clone()])])).yes()&&!((v_r.clone().field("tags")).yes())){
if ((v_t.clone().field("raw").method("istitle",vec![])).yes()&&(v_r.clone().field("raw").method("istitle",vec![])).yes()){
return seq(vec![seq(vec![ds("dar"),ds("genis")]),ds("tırnak içinde iki büyük harfli sözcük ve yalın ad başı")]);
}
return seq(vec![seq(vec![ds("genis")]),ds("tırnak içindeki yalın adın önünde niteleyici")]);
}
if ((v_s.clone().field("nominal")).yes()&&(k580_quoted(env,vec![v_before.clone(),v_after.clone(),seq(vec![v_r.clone(),v_s.clone()])])).yes()){
if ((v_r.clone().method("has",vec![ds("A_NESS")])).yes()&&((v_s.clone().method("has",vec![ds("POSS_3_SING")])).yes()||(v_s.clone().method("possible",vec![ds("NOUN"),ds("POSS_3_SING")])).yes())){
return seq(vec![seq(vec![ds("dar"),ds("genis")]),ds("tırnak içindeki türemiş ad ve iyelikli baş olasılığı")]);
}
return seq(vec![seq(vec![ds("genis")]),ds("tırnak içindeki iki adın önünde niteleyici")]);
}
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&!((v_same_root.clone()).yes())&&(v_t.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&!((v_before.clone().method("strip",vec![])).yes())&&(v_r.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&!((v_r.clone().method("starts",vec![ds("POSS_"),ds("CASE_")])).yes())){
if ((v_s.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_u.clone().method("has",vec![ds("REL_KI_ADJ")])).yes()){
return seq(vec![seq(vec![ds("dar"),ds("genis")]),ds("cümle başında çoğul ad ve ayrı ilgi sıfatı öbeği")]);
}
if (v_s.clone().field("pos").cmp_to("Eq",&ds("DET"))){
return seq(vec![seq(vec![ds("genis")]),ds("çoğul adın ardından yeni belirleyici")]);
}
}
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&!((v_q.clone().field("tags")).yes())&&(v_t.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&!((v_t.clone().field("tags")).yes())&&(v_same_root.clone()).yes()&&(v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_m.clone().field("end").cmp_to("In",&unique(vec![ds("ADJ"),ds("ADV")])))&&(v_r.clone().field("finite")).yes()){
if ((v_r.clone().method("has",vec![ds("ABILITY")])).yes()&&(!((v_s.clone().field("raw")).yes())||(v_s.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("!"),ds("?")]))))){
return seq(vec![seq(vec![ds("dar"),ds("genis")]),ds("bağlaçla sıralı niteleyiciler ve sonda yeterlik yüklemi")]);
}
if ((v_r.clone().method("has",vec![ds("ABILITY")])).yes()||(!((v_s.clone().field("raw")).yes())||(v_s.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("!"),ds("?")]))))){
return seq(vec![seq(vec![ds("genis")]),ds("bağlaçla sıralı niteleyiciler ve çekimli yüklem")]);
}
}
return seq(vec![seq(vec![]),ds("bağımsız ek kanıt yok")]);
D::Nil }

// k581 L9
#[inline(never)]
pub(super) fn k581_predicate(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_words=args[0].clone();
let mut v_final=D::Nil;

if ((v_words.clone()).yes()&&(v_words.clone().at(di(-di(1).num())).field("raw").cmp_to("In",&unique(vec![ds("."),ds("!"),ds("?"),ds("…")])))){
{let tmp=v_words.clone().cut(D::Nil,di(-di(1).num()));v_words=tmp.clone();}
}
if (!((v_words.clone()).yes())||!((v_words.clone().at(di(-di(1).num())).field("finite")).yes())){
return D::Nil;
}
{let tmp=v_words.clone().at(di(-di(1).num()));v_final=tmp.clone();}
if ((v_final.clone().method("has",{let mut flat=Vec::new();flat.extend(seq(vec![ds("TAM_COND"),ds("COP_COND")]).iter());flat})).yes()||(v_final.clone().field("part")).yes()||(v_final.clone().method("starts",vec![ds("CONV_"),ds("VN_")])).yes()){
return D::Nil;
}
if (db(({let mut found=false;'search:loop{for item in v_words.clone().cut(D::Nil,di(-di(1).num())).iter(){let v_w=item;if (!((v_w.clone().field("key")).yes())||(v_w.clone().field("finite")).yes()||(v_w.clone().field("pos").cmp_to("In",&unique(vec![ds("CONJ"),ds("PUNCT")])))||(v_w.clone().method("has",{let mut flat=Vec::new();flat.extend(seq(vec![ds("TAM_COND"),ds("COP_COND")]).iter());flat})).yes())==true{found=true;break 'search;}}break;}found}))).yes(){
return D::Nil;
}
return v_final.clone();
D::Nil }

// k582 L11
#[inline(never)]
pub(super) fn k582_support(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_diff=D::Nil;
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_owner=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;

if (v_t.clone().field("key").cmp_to("Eq",&v_q.clone().field("key"))){
return seq(vec![di(0),ds("taban")]);
}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_l=parts[0].clone();v_m=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
{let tmp=k578_difference(env,vec![v_t.clone().field("p"),v_q.clone().field("p")]);v_diff=tmp.clone();}
if (v_diff.clone().cmp_to("Eq",&ds("kök"))){
if ((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()){
{let tmp=(if (v_l.clone().field("pos").cmp_to("Eq",&ds("PRON"))){dict(vec![(ds("ben"),ds("POSS_1_SING")),(ds("sen"),ds("POSS_2_SING")),(ds("biz"),ds("POSS_1_PLUR")),(ds("siz"),ds("POSS_2_PLUR"))]).method("get",vec![v_l.clone().field("p").field("root")])}else{D::Nil});v_owner=tmp.clone();}
if ((v_owner.clone()).yes()&&(v_q.clone().method("has",vec![v_owner.clone()])).yes()&&!((v_t.clone().method("has",vec![v_owner.clone()])).yes())&&!((v_q.clone().method("starts",vec![ds("CASE_")])).yes())){
if ((v_q.clone().field("tags").cmp_to("In",&seq(vec![seq(vec![v_owner.clone()]),seq(vec![ds("NUMBER_PL"),v_owner.clone()])])))&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_s.clone().field("finite")).yes()){
return seq(vec![di(2),ds("açık kişi, yalın ad ve yönelme tümleçli yüklem")]);
}
if (v_q.clone().field("tags").cmp_to("In",&seq(vec![seq(vec![v_owner.clone()]),seq(vec![ds("NUMBER_PL"),v_owner.clone()])]))){
return seq(vec![di(1),ds("açık kişi ve iyelikli ad")]);
}
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING"),ds("CASE_ABL")])))&&(v_r.clone().field("part")).yes()&&(v_s.clone().field("nominal")).yes()){
return seq(vec![di(1),ds("ilgi ekli tamlayan ve ayrılma hâlli iyelik")]);
}
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("INF_MAK")])))){
if ((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_m.clone().field("part")).yes()&&(v_r.clone().field("raw")).yes()&&(v_s.clone().field("p")).yes()&&(v_s.clone().field("p").field("root").cmp_to("Eq",&ds("değil")))){
return seq(vec![di(2),ds("nitelenmiş nesne ve olumsuz ad yüklemi öncesinde mastar")]);
}
if ((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&((v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))||(v_r.clone().method("starts",vec![ds("COP_")])).yes())){
return seq(vec![di(1),ds("belirtmeli nesne ve mastar")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("TAM_IMP"),ds("AGR_2_SING")])))&&(v_t.clone().field("nominal")).yes()){
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_l.clone().field("form").cmp_to("Eq",&ds("sen")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_r.clone().field("form").cmp_to("Eq",&ds("ben")))){
return seq(vec![di(2),ds("açık ikinci kişi ve sonraki cümlede değişen özne")]);
}
if ((v_l.clone().method("has",vec![ds("CASE_INS")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(D::Nil,di(5)).iter(){let v_w=item;if (v_w.clone().method("has",vec![ds("TAM_IMP")])).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("araç tümleci ve sıralı emir")]);
}
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_LOC")])))){
if ((v_l.clone().field("part")).yes()&&(v_l.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_m.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().field("nominal")).yes()){
return seq(vec![di(2),ds("tamlayanlı sıfat-fiilin ardından yer bildiren ad")]);
}
if ((v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_s.clone().method("starts",vec![ds("POSS_")])).yes()){
return seq(vec![di(1),ds("niteleyici ardından bulunma hâlli baş")]);
}
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("PART_AN")])))&&(v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))){
if ((v_l.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_r.clone().field("end").cmp_to("Eq",&ds("PROPN")))&&(v_s.clone().field("end").cmp_to("Eq",&ds("PROPN")))){
return seq(vec![di(2),ds("çoğul nesneden sonra özel adı niteleyen sıfat-fiil")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&!((v_q.clone().field("tags")).yes())&&(v_t.clone().field("nominal")).yes()&&(v_t.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_l.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_s.clone().field("pos").cmp_to("Eq",&ds("DET")))){
return seq(vec![di(1),ds("ayrılma hâlli zamir ve niteleme öbeği arasında ilgeç")]);
}
}else{
if (v_diff.clone().cmp_to("Eq",&ds("kök türü"))){
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_t.clone().field("tags").cmp_to("Eq",&v_q.clone().field("tags")))&&(v_q.clone().field("p").field("root").cmp_to("In",&unique(vec![ds("bura"),ds("şura"),ds("ora")])))){
if ((v_q.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_l.clone().method("starts",vec![ds("CONV_")])).yes()&&(v_r.clone().field("nominal")).yes()&&(v_s.clone().method("has",vec![ds("TAM_OPT")])).yes()){
return seq(vec![di(2),ds("zarf-fiil ve istek kipli eylem arasında yön gösteren zamir")]);
}
if ((v_q.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_r.clone().field("finite")).yes()&&(v_s.clone().field("finite")).yes()&&(v_s.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))){
return seq(vec![di(2),ds("nesne ve birleşik yüklem arasında çıkış noktası")]);
}
if ((v_q.clone().method("has",vec![ds("CASE_DAT"),ds("CASE_ABL"),ds("CASE_LOC")])).yes()&&((v_r.clone().field("finite")).yes()||(v_r.clone().method("starts",vec![ds("CONV_")])).yes())&&!((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes())){
return seq(vec![di(1),ds("fiil öncesinde çekimli yer zamiri")]);
}
}
if (v_q.clone().field("tags")).yes(){
return seq(vec![di(0),ds("ekli tür rakibi")]);
}
if (v_q.clone().field("pos").cmp_to("Eq",&ds("ADV"))){
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_s.clone().field("finite")).yes()&&(v_s.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))&&(v_l.clone().field("raw").cmp_to("Eq",&ds(",")))){
return seq(vec![di(2),ds("öbek başı, sıfat ve yardımcı fiil öncesinde derece zarfı")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("raw").method("isdecimal",vec![])).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&ds("NUM")))){
return seq(vec![di(2),ds("rakam ve sayı adı öncesinde derece zarfı")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_u.clone().field("finite")).yes()&&(v_u.clone().method("has",vec![ds("ABILITY")])).yes()){
return seq(vec![di(2),ds("sıralı tarz zarfları ve yeterlik yüklemi")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_l.clone().field("form").cmp_to("Eq",&ds("en")))&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_s.clone().field("nominal")).yes()){
return seq(vec![di(1),ds("üstünlük ve soru zarfı")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_l.clone().method("starts",vec![ds("CONV_")])).yes()&&(v_r.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_r.clone().method("starts",vec![ds("POSS_")])).yes()){
return seq(vec![di(1),ds("iki fiilimsi arasında tarz zarfı")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_l.clone().field("abl")).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_s.clone().field("nominal")).yes()){
return seq(vec![(if (v_u.clone().field("finite")).yes(){di(2)}else{di(1)}),ds("ayrılma hâli ile belirleyicili ad arasında ilgeç")]);
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("nominal")).yes()&&(v_s.clone().field("finite")).yes()&&(v_s.clone().method("has",vec![ds("ABILITY")])).yes()){
return seq(vec![di(1),ds("ad başı ve yeterlik yüklemi öncesinde belirleyici")]);
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_t.clone().field("nominal")).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_u.clone().field("nominal")).yes()){
if ((v_u.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_u.clone().method("has",vec![ds("NUMBER_PL")])).yes()){
return seq(vec![di(2),ds("ortak çoğul başa bağlı iki sıfat")]);
}
return seq(vec![di(1),ds("bağlaç ile sıralı sıfatlar")]);
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_t.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_r.clone().field("nominal")).yes()&&!((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes())){
if ((v_l.clone().field("nominal")).yes()&&(v_r.clone().field("tags").cmp_to("Eq",&seq(vec![])))&&(v_s.clone().field("finite")).yes()&&(v_s.clone().method("has",vec![ds("ABILITY")])).yes()){
return seq(vec![di(2),ds("ölçü ve yalın ad ile kurulan nesne öbeği")]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_r.clone().method("possible",vec![ds("NOUN"),ds("POSS_3_SING")])).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&v_u.clone().field("pos"))&&v_u.clone().field("pos").cmp_to("Eq",&ds("CONJ")))){
return seq(vec![di(2),ds("seçenek bağlaçları öncesinde iyelikli baş olasılığı")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_l.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_r.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_r.clone().method("starts",vec![ds("AGR_2_")])).yes()){
return seq(vec![di(1),ds("ayrılma tümleci ve emir arasında yalın nesne")]);
}
}else{
if (v_diff.clone().cmp_to("Eq",&ds("ek zinciri"))){
if ((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&v_t.clone().field("end"))&&v_t.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_t.clone().field("p").field("chain").cut(D::Nil,di(-di(1).num())).cmp_to("Eq",&v_q.clone().field("p").field("chain").cut(D::Nil,di(-di(1).num()))))){
if ((v_t.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_q.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&!((v_q.clone().method("starts",vec![ds("CASE_")])).yes())){
if ((v_l.clone().field("nominal")).yes()&&!((v_l.clone().method("starts",vec![ds("CASE_"),ds("POSS_")])).yes())){
if ((v_r.clone().field("nominal")).yes()&&!((v_r.clone().field("tags")).yes())&&(v_s.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&((v_s.clone().method("starts",vec![ds("COP_")])).yes()||(v_u.clone().field("raw").cmp_to("In",&seq(vec![ds("."),ds("!")]))))){
return seq(vec![di(2),ds("tamlamayı izleyen iyelikli ad yüklemi")]);
}
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_s.clone().method("has",vec![ds("CONV_KEN")])).yes()&&(v_m.clone().field("pos").cmp_to("Eq",&ds("DET")))){
return seq(vec![di(2),ds("belirleyicili tamlama ve yeni zarf-fiil öbeği")]);
}
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_s.clone().method("has",vec![ds("NUMBER_PL"),ds("CASE_LOC")])).yes()&&(v_m.clone().field("raw").cmp_to("Eq",&ds(",")))){
return seq(vec![di(1),ds("sıralı ad ve bağlaç")]);
}
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&!((v_r.clone().method("starts",vec![ds("TAM_")])).yes())){
return seq(vec![di(1),ds("ilgeç öncesinde belirtisiz tamlama")]);
}
if ((v_r.clone().field("raw").cmp_to("In",&seq(vec![ds("'"),ds("”"),ds("\"")])))&&(v_l.clone().method("has",vec![ds("A_NESS")])).yes()){
return seq(vec![di(1),ds("tırnak sonunda türemiş tamlayan ve baş")]);
}
}
if ((v_l.clone().method("possible",vec![ds("NOUN")])).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&v_s.clone().field("pos"))&&v_s.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_u.clone().field("raw").method("isdecimal",vec![])).yes()){
return seq(vec![di(2),ds("seçenek ve sayıyla devam eden ad öbeği")]);
}
if ((v_l.clone().method("has",vec![ds("VN_MA")])).yes()&&!((v_l.clone().method("starts",vec![ds("CASE_")])).yes())&&(v_r.clone().field("form").method("endswith",vec![seq(vec![ds("dir"),ds("dır"),ds("dur"),ds("dür")])])).yes()){
return seq(vec![di(1),ds("eylem adı ve bildirme ekli yüklem")]);
}
if ((v_l.clone().field("raw").method("istitle",vec![])).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_s.clone().method("has",vec![ds("CASE_ACC")])).yes()){
return seq(vec![di(1),ds("adlı tamlama ve ilgeç ardından ayrı nesne")]);
}
}
if ((v_t.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_q.clone().method("has",vec![ds("CASE_ACC")])).yes()&&!((v_q.clone().method("starts",vec![ds("POSS_")])).yes())){
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("NUM")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_s.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_u.clone().field("finite")).yes()&&!((v_u.clone().method("has",vec![ds("VOICE_PASS")])).yes())){
return seq(vec![di(2),ds("sayıyla sınırlı nesne ve yönelme tümleçli etken yüklem")]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_s.clone().method("has",vec![ds("CONV_IP")])).yes()&&!((v_s.clone().method("has",vec![ds("VOICE_PASS")])).yes())){
return seq(vec![di(2),ds("sıralı nesne ve yönelme tümleçli zarf-fiil")]);
}
if ((v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().method("has",vec![ds("CONV_KEN")])).yes()&&(v_s.clone().field("part")).yes()&&(v_q.clone().method("has",vec![ds("NUMBER_PL")])).yes()){
return seq(vec![di(1),ds("niteleme ardından çoğul nesne ve zarf-fiil")]);
}
if ((v_l.clone().method("starts",vec![ds("CONV_")])).yes()&&(v_r.clone().method("has",vec![ds("CONV_IP")])).yes()&&!((v_r.clone().method("has",vec![ds("VOICE_PASS")])).yes())){
return seq(vec![di(1),ds("iki zarf-fiil arasında belirtmeli nesne")]);
}
}
}
if ((v_t.clone().field("pos").cmp_to("Eq",&v_q.clone().field("pos"))&&v_q.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING"),ds("CASE_DAT")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_2_SING"),ds("CASE_DAT")])))&&(v_l.clone().field("part")).yes()&&(v_l.clone().method("has",vec![ds("POSS_2_SING")])).yes()&&!((db(({let mut found=false;'search:loop{for item in v_left.clone().cut(D::Nil,di(3)).iter(){let v_w=item;if (v_w.clone().method("has",vec![ds("CASE_GEN")])).yes()==true{found=true;break 'search;}}break;}found}))).yes())){
return seq(vec![di(1),ds("ikinci kişi sıfat-fiili ile yönelme hâlli baş")]);
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&!((v_q.clone().field("tags")).yes())&&(v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING")])))&&(v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().field("p")).yes()&&(v_r.clone().field("p").field("root").cmp_to("Eq",&v_q.clone().field("p").field("root")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_r.clone().method("has",vec![ds("CASE_ACC")])).yes()){
return seq(vec![di(2),ds("tamlayan ardından yinelenen dönüşlülük zamiri")]);
}
}else{
if ((v_diff.clone().cmp_to("Eq",&ds("son tür")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("VERB")))){
if ((v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().method("has",vec![ds("PART_FUT")])).yes()&&(v_t.clone().method("has",vec![ds("TAM_FUT")])).yes()&&(v_q.clone().field("p").field("chain").cut(D::Nil,di(-di(1).num())).cmp_to("Eq",&v_t.clone().field("p").field("chain").cut(D::Nil,di(-di(2).num()))))){
if ((v_r.clone().field("finite")).yes()&&(v_r.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))&&(v_r.clone().method("has",{let mut flat=Vec::new();flat.extend(seq(vec![ds("COP_COND"),ds("TAM_COND")]).iter());flat})).yes()){
return seq(vec![di(2),ds("aynı çatıdaki gelecek sıfat-fiili ve koşullu yardımcı")]);
}
if ((v_q.clone().method("has",vec![ds("POLARITY_NEG")])).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_r.clone().field("form").cmp_to("Eq",&ds("kadar")))){
return seq(vec![di(2),ds("olumsuz gelecek sıfat-fiili ve derece ilgeci")]);
}
if ((v_l.clone().field("nominal")).yes()&&(v_m.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_r.clone().field("form").method("endswith",vec![seq(vec![ds("dedir"),ds("dadır"),ds("tedir"),ds("tadır")])])).yes()){
return seq(vec![di(2),ds("yönelme ve bulunma hâlli ad yüklemi arasında niteleme")]);
}
if ((v_l.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_r.clone().field("raw")).yes()&&(v_s.clone().field("p")).yes()&&(v_s.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))){
return seq(vec![di(1),ds("yönelme tümleci ve yardımcı fiilden önce niteleme")]);
}
}
if ((v_q.clone().field("finite")).yes()&&(v_q.clone().method("has",vec![ds("TAM_EVID")])).yes()&&(v_t.clone().method("has",vec![ds("PART_MIS")])).yes()&&(v_r.clone().field("finite")).yes()&&(v_r.clone().field("p").field("root").cmp_to("Eq",&v_q.clone().field("p").field("root")))){
if ((v_r.clone().method("has",vec![ds("ABILITY")])).yes()&&(v_r.clone().method("starts",vec![ds("AGR_2_")])).yes()){
return seq(vec![di(1),ds("aynı kökte yeterlik bildiren ikinci çekimli fiil")]);
}
}
if ((v_q.clone().method("has",vec![ds("PART_DIK")])).yes()&&(v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_t.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().field("nominal")).yes()&&(v_s.clone().field("finite")).yes()){
return seq(vec![di(1),ds("tamlayan ve yüklem arasındaki sıfat-fiil")]);
}
}
}
}
}
return seq(vec![di(0),ds("yeterli ek bağlam yok")]);
D::Nil }

// k582 L141
#[inline(never)]
pub(super) fn k582_resolve(env:&Frame,args:Vec<D>)->D {
assert!((4..=5).contains(&args.len()));
let mut v_scores=args[0].clone();
let mut v_base_key=args[1].clone();
let mut v_base_paths=args[2].clone();
let mut v_stable=args[3].clone();
let mut v_lock=args.get(4).cloned().unwrap_or_else(|| ds(""));
let mut v_active=D::Nil;
let mut v_best=D::Nil;
let mut v_result=D::Nil;
let mut v_strength=D::Nil;
let mut v_top=D::Nil;

{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("strength"),di(0)),(ds("reason"),ds("")),(ds("mode"),ds("erteleme"))]);v_result=tmp.clone();}
if (v_lock.clone()).yes(){
return dict(vec![(D::Nil,v_result.clone()),(ds("mode"),v_lock.clone())]);
}
if !((v_stable.clone()).yes()){
return dict(vec![(D::Nil,v_result.clone()),(ds("mode"),ds("önceki sıralama değişti"))]);
}
{let tmp=builtin("max_default",vec![({let mut buf=Vec::new();for item in v_scores.clone().iter(){let v_s=item;buf.push(v_s.clone().at(ds("score")));}seq(buf)}),di(0)]);v_strength=tmp.clone();}
if !((v_strength.clone()).yes()){
return v_result.clone();
}
{let tmp=({let mut buf=Vec::new();for item in v_scores.clone().iter(){let v_s=item;if !((v_s.clone().at(ds("score")).cmp_to("Eq",&v_strength.clone()))){continue;}buf.push(v_s.clone());}seq(buf)});v_top=tmp.clone();}
{let tmp=v_strength.clone();v_result.clone().put(ds("strength"),tmp.clone());}
if (builtin("len",vec![v_top.clone()]).cmp_to("NotEq",&di(1))){
return dict(vec![(D::Nil,v_result.clone()),(ds("mode"),ds("ek kanıt eşit"))]);
}
{let tmp=v_top.clone().at(di(0));v_best=tmp.clone();}
v_result.clone().extend_by(vec![(ds("alt"),v_best.clone().at(ds("key"))),(ds("reason"),v_best.clone().at(ds("reason")))]);
if (v_best.clone().at(ds("key")).cmp_to("Eq",&v_base_key.clone())){
return dict(vec![(D::Nil,v_result.clone()),(ds("mode"),ds("taban"))]);
}
if ((builtin("len",vec![v_best.clone().at(ds("paths"))]).cmp_to("NotEq",&di(1)))||!((v_best.clone().at(ds("paths")).at(di(0))).yes())){
return dict(vec![(D::Nil,v_result.clone()),(ds("mode"),ds("tek fiziksel yol yok"))]);
}
if (v_best.clone().at(ds("paths")).at(di(0)).cmp_to("In",&v_base_paths.clone())){
return dict(vec![(D::Nil,v_result.clone()),(ds("mode"),ds("ortak kimlik"))]);
}
{let tmp=(if ((v_strength.clone().cmp_to("Eq",&di(2)))&&(builtin("sum",vec![({let mut buf=Vec::new();for item in v_scores.clone().iter(){let v_x=item;buf.push(db((v_x.clone().at(ds("score")).cmp_to("Gt",&di(0)))));}seq(buf)})]).cmp_to("Eq",&di(1)))){builtin("list",vec![seq(vec![ds("dar"),ds("genis")])])}else{seq(vec![ds("genis")])});v_active=tmp.clone();}
return dict(vec![(D::Nil,v_result.clone()),(ds("mode"),ds("öneri")),(ds("arms"),v_active.clone()),(ds("ids"),v_best.clone().at(ds("paths")).at(di(0)))]);
D::Nil }

// k583 L10
#[inline(never)]
pub(super) fn k583_place(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
return ({let lhs=db((v_t.clone().field("pos").cmp_to("Eq",&v_t.clone().field("end"))&&v_t.clone().field("end").cmp_to("Eq",&ds("NOUN"))));if !lhs.yes(){lhs}else{({let lhs=db((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("PRON"))));if !lhs.yes(){lhs}else{({let lhs=db((v_t.clone().field("p").field("root").cmp_to("Eq",&v_q.clone().field("p").field("root"))));if !lhs.yes(){lhs}else{({let lhs=db((v_q.clone().field("p").field("root").cmp_to("In",&unique(vec![ds("bura"),ds("şura"),ds("ora")]))));if !lhs.yes(){lhs}else{({let lhs=db((v_q.clone().field("tags").cmp_to("Eq",&v_t.clone().field("tags"))));if !lhs.yes(){lhs}else{v_q.clone().method("has",vec![ds("CASE_DAT"),ds("CASE_LOC"),ds("CASE_ABL")])}})}})}})}})}});
D::Nil }

// k583 L15
#[inline(never)]
pub(super) fn k583_location(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_left=args[1].clone();
let mut v_right=args[2].clone();
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_tail=D::Nil;
let mut v_w=D::Nil;
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_l=parts[0].clone();v_m=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_r=parts[0].clone();v_s=parts[1].clone();}
if ((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()||((v_l.clone().field("p")).yes()&&(v_l.clone().field("p").field("root").cmp_to("In",&unique(vec![ds("bura"),ds("şura"),ds("ora")])))&&(v_l.clone().method("has",vec![ds("CASE_ABL")])).yes())){
return seq(vec![db(false),ds("tamlayan veya çıkış ve varış ikilisi")]);
}
if (v_t.clone().method("has",vec![ds("CASE_DAT")])).yes(){
if ((v_r.clone().field("finite")).yes()&&(v_r.clone().method("starts",vec![ds("AGR_3_")])).yes()&&(v_r.clone().field("p").field("root").cmp_to("In",&unique(vec![ds("git"),ds("var"),ds("ulaş"),ds("yönel"),ds("dön")])))&&!((v_r.clone().method("has",vec![ds("VOICE_CAUS"),ds("VOICE_PASS")])).yes())&&(!((v_s.clone().field("raw")).yes())||(v_s.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("!"),ds("?"),ds("…")]))))&&(v_l.clone().field("nominal")).yes()&&(v_m.clone().field("pos").cmp_to("Eq",&ds("DET")))&&!((v_l.clone().method("has",vec![ds("CASE_ACC"),ds("CASE_ABL"),ds("CASE_DAT")])).yes())){
return seq(vec![db(true),ds("belirleyicili ad öbeği ardından yönelme ve son hareket fiili")]);
}
return seq(vec![db(false),ds("yönelme için bağımsız yön ve öbek kanıtı eksik")]);
}
if (v_t.clone().method("has",vec![ds("CASE_LOC")])).yes(){
{let tmp=seq(vec![]);v_tail=tmp.clone();}
for row in v_right.clone().cut(di(2),D::Nil).iter(){v_w=row;{
if ((v_w.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("!"),ds("?"),ds("…")])))||(v_w.clone().field("raw").cmp_to("In",&unique(vec![ds(","),ds("/"),ds(";"),ds(":")])))||(v_w.clone().field("pos").cmp_to("Eq",&ds("CONJ")))){
break;
}
v_tail.clone().method("append",vec![v_w.clone()]);
}}
if ((v_r.clone().method("has",vec![ds("CONV_IP")])).yes()&&(v_s.clone().field("nominal")).yes()&&(v_s.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_tail.clone()).yes()&&(v_tail.clone().at(di(-di(1).num())).field("finite")).yes()&&!((db(({let mut found=false;'search:loop{for item in v_tail.clone().cut(D::Nil,di(-di(1).num())).iter(){let v_w=item;if (v_w.clone().field("finite")).yes()==true{found=true;break 'search;}}break;}found}))).yes())){
return seq(vec![db(true),ds("bulunma hâli, sıralama zarf-fiili, tamlayan ve ayrı yüklem")]);
}
return seq(vec![db(false),ds("bulunma hâlinde yalnız fiil komşuluğu yeterli değil")]);
}
return seq(vec![db(false),ds("ayrılma hâlinde bağımsız yer kanıtı eksik")]);
D::Nil }

// k583 L40
#[inline(never)]
pub(super) fn k583_secondary(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_after=D::Nil;
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_l=parts[0].clone();v_m=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
if (v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN"))){
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING"),ds("CASE_ABL")])))&&(v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().field("part")).yes()&&(v_s.clone().field("nominal")).yes()){
if ((v_r.clone().method("has",vec![ds("VOICE_PASS")])).yes()||(v_u.clone().method("starts",vec![ds("POSS_")])).yes()){
return seq(vec![db(true),ds("tamlayan ve sıfat-fiilli ad öbeği arasında iyelik ve ayrılma")]);
}
}
if ((v_t.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("finite")).yes()&&(v_r.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))){
return seq(vec![db(false),ds("yardımcı fiilden önce sıfat korunur")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_t.clone().field("p").field("root").cmp_to("Eq",&v_q.clone().field("p").field("root")))){
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING"),ds("CASE_DAT")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_2_SING"),ds("CASE_DAT")])))&&(v_l.clone().field("part")).yes()&&(v_l.clone().method("has",vec![ds("POSS_2_SING")])).yes()&&(v_m.clone().field("raw").cmp_to("Eq",&ds(",")))&&(v_r.clone().field("raw").cmp_to("Eq",&ds(",")))){
return seq(vec![db(true),ds("iki sınır arasında ikinci kişi sıfat-fiili ve yönelme")]);
}
if ((v_t.clone().field("p").field("chain").cut(D::Nil,di(-di(1).num())).cmp_to("Eq",&v_q.clone().field("p").field("chain").cut(D::Nil,di(-di(1).num()))))&&(v_t.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_q.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_q.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&!((v_q.clone().method("starts",vec![ds("POSS_")])).yes())&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().method("has",vec![ds("CONV_KEN")])).yes()&&(v_s.clone().field("part")).yes()&&(v_u.clone().method("has",vec![ds("CASE_GEN")])).yes()){
return seq(vec![db(true),ds("çoğul nesne, zarf-fiil ve sonraki tamlayan")]);
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_ACC")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING")])))&&(v_l.clone().field("nominal")).yes()){
if (v_r.clone().field("pos").cmp_to("Eq",&ds("ADP"))){
return seq(vec![db(false),ds("ilgeç etiketi tek başına iyeliği doğrulamıyor")]);
}
if ((v_m.clone().field("raw").cmp_to("Eq",&ds(",")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_s.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_LOC")])).yes()){
return seq(vec![db(true),ds("sıralama ve çekimli çoğul öğe öncesinde tamlama")]);
}
if ((v_l.clone().method("has",vec![ds("A_NESS")])).yes()&&(v_r.clone().field("raw").cmp_to("In",&unique(vec![ds("'"),ds("”"),ds("\""),ds("''"),ds("»")])))){
{let tmp=(if (v_r.clone().field("raw").cmp_to("Eq",&v_s.clone().field("raw"))&&v_s.clone().field("raw").cmp_to("Eq",&ds("'"))){v_right.clone().cut(di(2),D::Nil)}else{v_right.clone().cut(di(1),D::Nil)});v_after=tmp.clone();}
if ((v_after.clone()).yes()&&(v_after.clone().at(di(0)).method("starts",vec![ds("CONV_")])).yes()){
return seq(vec![db(true),ds("tırnakla kapanan türemiş tamlama ve zarf-fiil")]);
}
}
}
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&!((v_q.clone().field("tags")).yes())&&(v_t.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_l.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_l.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_s.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_u.clone().field("nominal")).yes()){
return seq(vec![db(true),ds("ayrılma hâlli zamir ile nitelemeli ad öbeği arasında ilgeç")]);
}
if ((v_q.clone().field("finite")).yes()&&(v_q.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_q.clone().method("starts",vec![ds("AGR_2_")])).yes()&&(v_t.clone().field("nominal")).yes()&&(v_l.clone().method("has",vec![ds("CASE_INS")])).yes()&&(v_l.clone().method("starts",vec![ds("POSS_2_")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(D::Nil,di(5)).iter(){let v_w=item;if ((v_w.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_w.clone().method("starts",vec![ds("AGR_2_")])).yes())==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![db(true),ds("ikinci kişi iyelikli araç tümleci ve sıralı emir")]);
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_l.clone().field("form").cmp_to("Eq",&ds("en")))&&(v_m.clone().method("starts",vec![ds("VN_")])).yes()&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_s.clone().field("nominal")).yes()&&(v_u.clone().method("starts",vec![ds("VN_")])).yes()){
return seq(vec![db(true),ds("iki eylem adı arasında üstünlük ve soru zarfı")]);
}
if ((v_q.clone().field("finite")).yes()&&(v_q.clone().method("has",vec![ds("TAM_EVID")])).yes()&&(v_t.clone().method("has",vec![ds("PART_MIS")])).yes()&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("finite")).yes()&&(v_q.clone().field("p").field("root").cmp_to("Eq",&v_r.clone().field("p").field("root")))&&(v_r.clone().method("has",vec![ds("ABILITY")])).yes()&&(v_r.clone().method("starts",vec![ds("AGR_2_")])).yes()){
return seq(vec![db(true),ds("sıfat ardından aynı kökte yeterlik bildiren çekimli fiil")]);
}
if ((v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().method("has",vec![ds("PART_FUT")])).yes()&&(v_t.clone().method("has",vec![ds("TAM_FUT")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_s.clone().field("finite")).yes()&&(v_s.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))&&(v_s.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_s.clone().method("has",vec![ds("POLARITY_NEG")])).yes()){
if ((v_r.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("CASE_LOC")])).yes()){
return seq(vec![db(true),ds("gelecek sıfat-fiili ve bulunma hâlli ad başı")]);
}
if (!((v_r.clone().field("key")).yes())&&(v_r.clone().field("form").method("endswith",vec![seq(vec![ds("lıkta"),ds("likte"),ds("lukta"),ds("lükte"),ds("lıkda"),ds("likde"),ds("lukda"),ds("lükde")])])).yes()){
return seq(vec![db(true),ds("yönelme ve olumsuz emir arasında türemiş başın yüzey ipucu")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))){
return seq(vec![db(false),ds("ad ve yüklem tek başına belirleyiciyi ayırmıyor")]);
}
return seq(vec![db(false),ds("ek bağlam yetersiz")]);
D::Nil }

// k584 L13
#[inline(never)]
pub(super) fn k584_evidence(env:&Frame,args:Vec<D>)->D {
assert!((6..=6).contains(&args.len()));
let mut v_q=args[0].clone();
let mut v_others=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_before=args[4].clone();
let mut v_parallel=args[5].clone();
let mut v_end=D::Nil;
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_n=D::Nil;
let mut v_r=D::Nil;
let mut v_rivals=D::Nil;
let mut v_root=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;
let mut v_v=D::Nil;

{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_l=parts[0].clone();v_m=parts[1].clone();v_n=parts[2].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(4));let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();v_v=parts[3].clone();}
{let tmp=({let lhs=db(!((v_r.clone().field("raw")).yes()));if lhs.yes(){lhs}else{db((v_r.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("!"),ds("?"),ds("…"),ds(":")]))))}});v_end=tmp.clone();}
{let tmp=v_q.clone().field("p").field("root");v_root=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_others.clone().iter(){let v_o=item;if !((v_o.clone().field("key").cmp_to("NotEq",&v_q.clone().field("key")))){continue;}buf.push(v_o.clone());}seq(buf)});v_rivals=tmp.clone();}
if (v_q.clone().field("pos").cmp_to("Eq",&ds("VERB"))){
if ((v_q.clone().method("has",vec![ds("TAM_PROG1")])).yes()&&(v_q.clone().field("finite")).yes()&&(db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if ((v_z.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_z.clone().field("tags").cmp_to("Eq",&v_q.clone().field("tags")))&&(v_z.clone().field("p").field("root").cmp_to("In",&seq(vec![v_root.clone().plus(ds("e")),v_root.clone().plus(ds("a"))]))))==true{found=true;break 'search;}}break;}found}))).yes()){
if ((v_l.clone().field("part")).yes()&&(v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_l.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("PART")))&&(v_s.clone().field("raw").cmp_to("Eq",&ds("?")))){
return seq(vec![di(2),ds("iyelikli yan cümle nesnesi ve soru parçacığı")]);
}
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_r.clone().field("form").cmp_to("Eq",&ds("ki")))&&(v_s.clone().field("nominal")).yes()){
return seq(vec![di(1),ds("bildirme cümlesini başlatan bağlaç")]);
}
}
if ((v_q.clone().field("part")).yes()&&(v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().method("has",vec![ds("PART_DIK")])).yes()&&(v_q.clone().method("has",vec![ds("POSS_2_SING")])).yes()&&(v_r.clone().method("has",vec![ds("POSS_2_SING")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()){
if (!((v_q.clone().method("starts",vec![ds("VOICE_")])).yes())&&(v_l.clone().field("raw").cmp_to("Eq",&v_s.clone().field("raw"))&&v_s.clone().field("raw").cmp_to("Eq",&ds(",")))){
return seq(vec![di(1),ds("iki sınırda kişi uyumlu ad başı ve yalın fiil kökü")]);
}
}
if ((v_q.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if ((v_z.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_z.clone().field("p").field("root").cmp_to("NotEq",&v_root.clone()))&&!((v_z.clone().method("has",vec![ds("VOICE_PASS")])).yes())&&(v_z.clone().field("p").field("root").method("endswith",vec![ds("n")])).yes())==true{found=true;break 'search;}}break;}found}))).yes()){
if ((v_q.clone().method("has",vec![ds("ABILITY")])).yes()&&(v_q.clone().field("finite")).yes()&&(v_end.clone()).yes()&&(v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().method("has",vec![ds("CASE_DAT")])).yes()){
return seq(vec![di(2),ds("yönelme ve yalın özneyle edilgen yeterlik")]);
}
if ((v_q.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_q.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_l.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_m.clone().field("nominal")).yes()){
return seq(vec![di(2),ds("iyelikli yönelme öbeğini izleyen edilgen eylem adı")]);
}
if ((v_q.clone().method("has",vec![ds("PART_AN")])).yes()&&(v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("nominal")).yes()&&(v_l.clone().field("form").cmp_to("Eq",&ds("satın")))){
return seq(vec![di(1),ds("birleşik eylemden edilgen niteleme")]);
}
}
if ((v_q.clone().field("finite")).yes()&&!((v_q.clone().method("has",vec![ds("VOICE_CAUS")])).yes())&&(db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if ((v_z.clone().method("has",vec![ds("VOICE_CAUS")])).yes()&&(v_z.clone().field("p").field("root").cmp_to("NotEq",&v_root.clone()))&&(builtin("tuple",vec![({let mut buf=Vec::new();for item in v_z.clone().field("tags").iter(){let v_x=item;if !((v_x.clone().cmp_to("NotEq",&ds("VOICE_CAUS")))){continue;}buf.push(v_x.clone());}seq(buf)})]).cmp_to("Eq",&v_q.clone().field("tags"))))==true{found=true;break 'search;}}break;}found}))).yes()){
if ((v_q.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(v_l.clone().method("has",vec![ds("CONV_IP")])).yes()&&(v_l.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(v_end.clone()).yes()){
return seq(vec![di(2),ds("sıralı iki edilgen eylem ve ortak çatı")]);
}
if ((v_q.clone().method("has",vec![ds("ABILITY")])).yes()&&(v_l.clone().method("has",vec![ds("VN_IS")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_end.clone()).yes()){
return seq(vec![di(1),ds("eylem adlı yönelme öbeğinden sonra yeterlik")]);
}
}
if ((v_q.clone().field("finite")).yes()&&(v_q.clone().method("has",vec![ds("TAM_PROG1")])).yes()&&!((v_q.clone().method("starts",vec![ds("VOICE_")])).yes())&&(db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if ((v_z.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(v_z.clone().field("p").field("root").cmp_to("NotEq",&v_root.clone())))==true{found=true;break 'search;}}break;}found}))).yes()&&(v_end.clone()).yes()){
if ((v_m.clone().field("end").cmp_to("Eq",&ds("ADV")))&&!((v_l.clone().field("key")).yes())&&(v_l.clone().field("raw").method("isalpha",vec![])).yes()){
return seq(vec![di(1),ds("derece öbeğinden sonra sözlüksel fiil olasılığı")]);
}
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("TAM_IMP"),ds("AGR_2_SING")])))&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_s.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_v.clone().field("raw").cmp_to("Eq",&ds(":")))){
return seq(vec![di(1),ds("sıralı tarz öbeği ve emir")]);
}
}
if (v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN"))){
if (!((v_q.clone().field("tags")).yes())&&(v_l.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("ADP")))){
return seq(vec![di(2),ds("belirleyici ve ilgeç arasında eksiz ad")]);
}
if (db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if ((v_z.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_z.clone().field("p").field("root").cmp_to("NotEq",&v_root.clone())))==true{found=true;break 'search;}}break;}found}))).yes(){
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_LOC")])))&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("form").cmp_to("Eq",&ds("herkes")))&&(v_s.clone().field("pos").cmp_to("Eq",&ds("PRON")))){
return seq(vec![di(1),ds("niteleyici ardından yer bildiren ad ve yeni özne")]);
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_ABL")])))&&(v_l.clone().field("finite")).yes()&&(v_r.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_s.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("!"),ds("?"),ds("…"),ds(":")])))){
return seq(vec![di(1),ds("bitimli fiil ardından ayrılma ve çoğul ad")]);
}
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_ACC")])))&&(db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if ((v_z.clone().field("p").field("root").cmp_to("Eq",&v_root.clone()))&&(v_z.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING")]))))==true{found=true;break 'search;}}break;}found}))).yes()){
if ((v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_m.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_r.clone().field("end").cmp_to("In",&unique(vec![ds("ADJ"),ds("ADV")])))&&(v_s.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_u.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_u.clone().method("has",vec![ds("POSS_3_SING")])).yes()){
return seq(vec![di(2),ds("sıralı sıfatlar ve eylem adının nesnesi")]);
}
if ((v_l.clone().field("raw").cmp_to("Eq",&ds(",")))&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_s.clone().field("finite")).yes()&&(v_s.clone().method("has",vec![ds("POLARITY_NEG")])).yes()&&(v_s.clone().method("starts",vec![ds("AGR_1_")])).yes()){
return seq(vec![di(2),ds("sınırdan sonra nesne, zarf ve olumsuz birinci kişi")]);
}
if ((v_m.clone().field("raw").method("isdecimal",vec![])).yes()&&(v_r.clone().field("raw").method("isdecimal",vec![])).yes()&&(v_l.clone().field("form").method("endswith",vec![seq(vec![ds("lık"),ds("lik"),ds("luk"),ds("lük"),ds("lığa"),ds("liğe"),ds("luğa"),ds("lüğe")])])).yes()&&(v_s.clone().field("form").method("endswith",vec![seq(vec![ds("lık"),ds("lik"),ds("luk"),ds("lük"),ds("lığa"),ds("liğe"),ds("luğa"),ds("lüğe")])])).yes()){
if ((v_u.clone().method("has",vec![ds("INF_MAK")])).yes()&&(v_v.clone().field("pos").cmp_to("Eq",&ds("ADP")))){
return seq(vec![di(2),ds("iki sayılı ölçü öbeği ve amaç bildiren mastar")]);
}
}
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING")])))&&(db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if ((v_z.clone().field("p").field("root").cmp_to("Eq",&v_root.clone()))&&(v_z.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_ACC")]))))==true{found=true;break 'search;}}break;}found}))).yes()){
if ((v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().method("has",vec![ds("POSS_3_SING")])).yes()){
return seq(vec![di(2),ds("iki adın ardından iyelikli ilişki öbeği")]);
}
if ((v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().field("form").cmp_to("In",&unique(vec![ds("biraz"),ds("birkaç")])))&&((v_r.clone().method("has",vec![ds("TAM_IMP")])).yes()||(!((v_r.clone().field("key")).yes())&&(v_r.clone().field("form").method("endswith",vec![seq(vec![ds("ınız"),ds("iniz"),ds("unuz"),ds("ünüz")])])).yes()))){
return seq(vec![di(1),ds("miktar öbeği ve emir arasında tamlama")]);
}
if ((v_q.clone().field("raw").method("istitle",vec![])).yes()&&(v_l.clone().field("end").cmp_to("Eq",&ds("PROPN")))&&(v_r.clone().field("end").cmp_to("Eq",&ds("PROPN")))&&(v_u.clone().method("starts",vec![ds("COP_")])).yes()){
return seq(vec![di(2),ds("özel adlar arasında iyelikli baş ve ad yüklemi")]);
}
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_r.clone().field("form").cmp_to("Eq",&ds("ile")))&&!((v_l.clone().field("key")).yes())&&(v_l.clone().field("raw").method("isalpha",vec![])).yes()){
if ((v_l.clone().field("raw").cut(di(1),D::Nil).method("lower",vec![]).cmp_to("NotEq",&v_l.clone().field("raw").cut(di(1),D::Nil)))&&(v_s.clone().method("has",vec![ds("CASE_ACC")])).yes()){
return seq(vec![di(2),ds("karma büyük harfli tamlayan ve ilgeçten sonraki nesne")]);
}
if ((v_m.clone().field("pos").cmp_to("Eq",&ds("DET")))&&!((v_s.clone().field("key")).yes())&&(v_s.clone().field("form").method("endswith",vec![seq(vec![ds("ılmaz"),ds("ilmez"),ds("ulmaz"),ds("ülmez")])])).yes()){
return seq(vec![di(1),ds("belirleyicili tamlama ve edilgen olumsuzluk")]);
}
}
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_2_SING"),ds("CASE_DAT")])))&&(v_parallel.clone()).yes()&&(v_r.clone().field("nominal")).yes()&&(v_s.clone().field("finite")).yes()&&(v_s.clone().method("starts",vec![ds("AGR_1_")])).yes()){
if ((v_l.clone().method("has",vec![ds("POSS_2_SING")])).yes()||(!((v_l.clone().field("key")).yes())&&(v_l.clone().field("form").method("endswith",vec![seq(vec![ds("dığın"),ds("diğin"),ds("duğun"),ds("düğün"),ds("tığın"),ds("tiğin"),ds("tuğun"),ds("tüğün")])])).yes())){
return seq(vec![di(1),ds("virgülle sıralı iki ikinci kişi yönelmesi")]);
}
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&!((v_q.clone().field("tags")).yes())){
if ((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().field("part")).yes()&&(v_r.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))&&(v_r.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_s.clone().field("finite")).yes()){
return seq(vec![di(2),ds("tamlayan ve nesne olan yardımcı fiil arasında sıfat")]);
}
if ((v_r.clone().field("part")).yes()&&(v_r.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))&&(v_r.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_u.clone().method("has",vec![ds("CASE_GEN")])).yes()){
return seq(vec![di(1),ds("ayrılma ve ilgeçle kurulan yan cümlede sıfat")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("WITH")])))){
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_s.clone().field("nominal")).yes()&&(v_u.clone().method("has",vec![ds("PART_FUT")])).yes()){
return seq(vec![di(1),ds("belirleyici ve yönelmeli ad arasında türemiş sıfat")]);
}
if ((v_l.clone().field("part")).yes()&&(v_r.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_u.clone().field("pos").cmp_to("Eq",&ds("PART")))){
return seq(vec![di(1),ds("sıfat-fiil ve çoğul nesne arasında türemiş sıfat")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&!((v_q.clone().field("tags")).yes())&&(db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if (v_z.clone().field("pos").cmp_to("Eq",&ds("DET")))==true{found=true;break 'search;}}break;}found}))).yes()){
if ((v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_s.clone().field("p")).yes()&&(v_s.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))&&(v_s.clone().method("has",vec![ds("PART_MIS"),ds("TAM_EVID")])).yes()&&(v_u.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("!"),ds("?"),ds("…"),ds(":")])))){
return seq(vec![di(2),ds("sıfat ve yardımcı eylemden önce bağımsız zamir")]);
}
if (!((v_left.clone()).yes())&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_s.clone().field("pos").cmp_to("Eq",&ds("PROPN")))&&(v_s.clone().method("has",vec![ds("CASE_GEN")])).yes()){
return seq(vec![di(1),ds("cümle başında sonraki tamlayandan ayrı zamir")]);
}
}
if (v_q.clone().field("pos").cmp_to("Eq",&ds("ADV"))){
if ((v_q.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_q.clone().method("has",vec![ds("WITH")])).yes()&&(v_r.clone().field("finite")).yes()&&(v_r.clone().method("has",vec![ds("TAM_COND")])).yes()&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADV")))){
return seq(vec![di(1),ds("koşullu fiil öncesinde tarz okuması")]);
}
if !((v_q.clone().field("tags")).yes()){
if ((v_l.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_s.clone().field("part")).yes()&&(v_u.clone().field("nominal")).yes()&&(v_u.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_v.clone().field("finite")).yes()){
return seq(vec![di(2),ds("soru zarfı ve nitelemeli çoğul baş")]);
}
if ((v_r.clone().field("nominal")).yes()&&(v_s.clone().field("raw").cmp_to("Eq",&ds("-")))&&(v_u.clone().field("nominal")).yes()&&(v_v.clone().method("has",vec![ds("CASE_LOC")])).yes()){
return seq(vec![di(2),ds("aralık bildiren zaman öbeği öncesinde sınırlama")]);
}
if ((v_end.clone()).yes()&&(v_l.clone().method("has",vec![ds("ABILITY")])).yes()&&(v_l.clone().field("finite")).yes()&&(v_m.clone().field("pos").cmp_to("Eq",&ds("CONJ")))){
return seq(vec![di(1),ds("yeterlik eyleminden sonra cümle sonu zarfı")]);
}
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&!((v_q.clone().field("tags")).yes())&&(v_r.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_s.clone().field("nominal")).yes()&&(v_u.clone().field("finite")).yes()){
if (!((v_left.clone()).yes())&&(ds("ABL_END").method("search",vec![v_before.clone()])).yes()&&(v_u.clone().method("has",vec![ds("POLARITY_NEG")])).yes()){
return seq(vec![di(2),ds("korunan aralıktaki ayrılma eki ve olumsuz yüklem")]);
}
}
return seq(vec![di(0),ds("ayırt edici ek kanıt yok")]);
D::Nil }

// k584 L115
#[inline(never)]
pub(super) fn k584_resolve(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_scores=args[0].clone();
let mut v_base_key=args[1].clone();
let mut v_base_paths=args[2].clone();
let mut v_base_score=args[3].clone();
let mut v_hold=args[4].clone();
let mut v_arms=D::Nil;
let mut v_best=D::Nil;
let mut v_d=D::Nil;
let mut v_ids=D::Nil;
let mut v_second=D::Nil;
{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("mode"),ds("erteleme")),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("reason"),ds("destek yok")),(ds("strength"),di(0))]);v_d=tmp.clone();}
if (v_hold.clone()).yes(){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("koruma")),(ds("reason"),v_hold.clone())]);
}
{let tmp=v_scores.clone().ordered("score");let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_best=parts[0].clone();v_second=parts[1].clone();}
if !((v_best.clone().at(ds("score"))).yes()){
return v_d.clone();
}
if (v_best.clone().at(ds("score")).cmp_to("Eq",&v_second.clone().at(ds("score")))){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("eşit")),(ds("reason"),ds("iki aday aynı desteği aldı"))]);
}
v_d.clone().extend_by(vec![(ds("alt"),v_best.clone().at(ds("key"))),(ds("strength"),v_best.clone().at(ds("score"))),(ds("reason"),v_best.clone().at(ds("reason")))]);
if ((v_best.clone().at(ds("key")).cmp_to("Eq",&v_base_key.clone()))||(v_best.clone().at(ds("score")).cmp_to("LtE",&v_base_score.clone()))){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("taban"))]);
}
if ((builtin("len",vec![v_best.clone().at(ds("paths"))]).cmp_to("NotEq",&di(1)))||!((v_best.clone().at(ds("paths")).at(di(0))).yes())){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("tekil yol yok"))]);
}
{let tmp=v_best.clone().at(ds("paths")).at(di(0));v_ids=tmp.clone();}
if ((v_ids.clone().cmp_to("In",&v_base_paths.clone()))||(v_ids.clone().cmp_to("In",&v_second.clone().at(ds("paths"))))){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("ortak dizi"))]);
}
{let tmp=(if ((v_best.clone().at(ds("score")).cmp_to("Eq",&di(2)))&&!((v_second.clone().at(ds("score"))).yes())&&!((v_base_score.clone()).yes())){seq(vec![ds("dar"),ds("genis")])}else{seq(vec![ds("genis")])});v_arms=tmp.clone();}
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("öneri")),(ds("arms"),builtin("list",vec![v_arms.clone()])),(ds("ids"),v_ids.clone())]);
D::Nil }

// k585 L13
#[inline(never)]
pub(super) fn k585_support(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_q=args[0].clone();
let mut v_options=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_end=D::Nil;
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_n=D::Nil;
let mut v_r=D::Nil;
let mut v_rivals=D::Nil;
let mut v_root=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;
let mut v_v=D::Nil;

{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_l=parts[0].clone();v_m=parts[1].clone();v_n=parts[2].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(4));let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();v_v=parts[3].clone();}
{let tmp=({let lhs=db(!((v_r.clone().field("raw")).yes()));if lhs.yes(){lhs}else{db((v_r.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("?"),ds("!"),ds("…"),ds(";")]))))}});v_end=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_options.clone().iter(){let v_x=item;if !((v_x.clone().field("key").cmp_to("NotEq",&v_q.clone().field("key")))){continue;}buf.push(v_x.clone());}seq(buf)});v_rivals=tmp.clone();}
{let tmp=v_q.clone().field("p").field("root");v_root=tmp.clone();}
if (v_q.clone().field("pos").cmp_to("Eq",&ds("VERB"))){
if ((v_q.clone().field("finite")).yes()&&(v_q.clone().method("has",vec![ds("TAM_IMP")])).yes()){
if ((v_q.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(v_q.clone().method("has",vec![ds("AGR_3_SING")])).yes()&&(v_l.clone().method("has",vec![ds("COP_COND")])).yes()&&(v_l.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&((v_l.clone().field("p").field("root").cmp_to("Eq",&v_root.clone()))&&(v_r.clone().method("has",vec![ds("CASE_GEN")])).yes())){
return seq(vec![di(2),ds("koşul ile emir aynı kökü ve edilgen çatıyı paylaşıyor")]);
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("TAM_IMP"),ds("AGR_2_PLUR")])))&&(v_end.clone()).yes()&&(v_l.clone().field("form").method("endswith",vec![seq(vec![ds("de"),ds("da"),ds("te"),ds("ta")])])).yes()){
if ((v_m.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(v_m.clone().field("finite")).yes()&&!((v_l.clone().field("key")).yes())&&(v_q.clone().field("form").method("endswith",vec![seq(vec![ds("ın"),ds("in"),ds("un"),ds("ün")])])).yes()){
return seq(vec![di(1),ds("bulunma biçimi ardından cümle sonu çoğul emir")]);
}
}
if (v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("TAM_IMP"),ds("AGR_2_SING")]))){
if ((v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_m.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_s.clone().field("finite")).yes()&&(v_s.clone().method("has",vec![ds("TAM_PROG1")])).yes()){
return seq(vec![di(1),ds("tarz öbeği ve ikinci yargı arasında emir")]);
}
if ((v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().field("raw").cmp_to("Eq",&ds("&")))&&(v_s.clone().method("has",vec![ds("CASE_GEN")])).yes()){
return seq(vec![di(1),ds("adı izleyen komut ve ayrı bir başlık")]);
}
}
}
if ((v_q.clone().method("has",vec![ds("PART_AN")])).yes()&&(v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))){
if ((v_l.clone().field("nominal")).yes()&&(v_l.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL")])))&&(v_m.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("pos").cmp_to("Eq",&v_s.clone().field("pos"))&&v_s.clone().field("pos").cmp_to("Eq",&ds("PROPN")))){
return seq(vec![di(2),ds("çoğul nesne ve iki parçalı kişi adı arasında sıfat-fiil")]);
}
if ((v_r.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_l.clone().field("raw").method("isalpha",vec![])).yes()&&!((v_l.clone().field("key")).yes())&&(v_m.clone().field("pos").cmp_to("Eq",&ds("PROPN")))){
if (db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if (k585_same_chain(env,vec![v_q.clone(),v_z.clone(),ds("VOICE_CAUS")])).yes()==true{found=true;break 'search;}}break;}found}))).yes(){
return seq(vec![di(1),ds("bulunma hâlli çoğul baş ve daha kısa ek zinciri")]);
}
}
}
if ((v_q.clone().field("finite")).yes()&&!((v_q.clone().method("starts",vec![ds("VOICE_")])).yes())){
if (db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if (k585_same_chain(env,vec![v_q.clone(),v_z.clone(),ds("VOICE_CAUS")])).yes()==true{found=true;break 'search;}}break;}found}))).yes(){
if ((v_end.clone()).yes()&&(v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_l.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_m.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_q.clone().method("has",vec![ds("TAM_FUT")])).yes()){
return seq(vec![di(2),ds("tamlayan ve iyelikli nesne ardından sözlüksel gelecek zaman")]);
}
if ((v_end.clone()).yes()&&(v_l.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_l.clone().method("has",vec![ds("POSS_3_SING"),ds("CASE_ACC")])).yes()&&(v_m.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().method("has",vec![ds("TAM_AOR")])).yes()){
return seq(vec![di(1),ds("nitelemeli çoğul nesne ardından sözlüksel geniş zaman")]);
}
if ((v_q.clone().method("has",vec![ds("TAM_PAST")])).yes()&&(v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_s.clone().method("has",vec![ds("CASE_LOC")])).yes()){
return seq(vec![di(1),ds("yalın nesneli geçmiş zaman ve yeni belirleyici öbeği")]);
}
}
if ((v_end.clone()).yes()&&(v_q.clone().method("has",vec![ds("TAM_PROG1")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if (k585_same_chain(env,vec![v_q.clone(),v_z.clone(),ds("VOICE_PASS")])).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
if ((v_m.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_l.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_l.clone().method("has",vec![ds("NUMBER_PL")])).yes()){
return seq(vec![di(1),ds("zarf ve iyelikli yönelmenin ardından sözlüksel eylem")]);
}
if ((v_m.clone().field("end").cmp_to("Eq",&ds("ADV")))&&!((v_l.clone().field("key")).yes())&&(v_l.clone().field("raw").method("isalpha",vec![])).yes()&&(v_q.clone().field("p").field("root").method("endswith",vec![seq(vec![ds("ıl"),ds("il"),ds("ul"),ds("ül")])])).yes()){
return seq(vec![di(1),ds("derece öbeği ve sözlüksel eylem")]);
}
}
if ((v_q.clone().method("has",vec![ds("POLARITY_NEG")])).yes()&&(v_q.clone().method("has",vec![ds("TAM_AOR")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_l.clone().method("starts",vec![ds("POSS_")])).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("CONJ")))){
if (db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if (k585_same_chain(env,vec![v_q.clone(),v_z.clone(),ds("ABILITY")])).yes()==true{found=true;break 'search;}}break;}found}))).yes(){
return seq(vec![di(2),ds("iyelikli yönelme ile olumsuz geniş zaman, ardından bağlaç")]);
}
}
}
if ((v_q.clone().field("finite")).yes()&&(v_q.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(v_q.clone().method("has",vec![ds("TAM_AOR")])).yes()&&(v_q.clone().method("has",vec![ds("POLARITY_NEG")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_LOC")])).yes()&&((v_m.clone().field("pos").cmp_to("Eq",&ds("PROPN")))&&(v_r.clone().method("has",vec![ds("CASE_EQU")])).yes()&&(v_s.clone().field("raw").cmp_to("Eq",&ds(","))))){
return seq(vec![di(1),ds("bulunma hâli ve görüş bildiren eşitlik öbeği arasında edilgen yüklem")]);
}
}
if (v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN"))){
if !((v_q.clone().field("tags")).yes()){
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("DET")))&&((v_r.clone().field("pos").cmp_to("Eq",&ds("ADP")))||((v_r.clone().field("part")).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().method("has",vec![ds("POSS_3_SING")])).yes()))){
return seq(vec![di(2),ds("belirleyiciden sonra eksiz ad")]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_m.clone().field("nominal")).yes()&&!((v_m.clone().field("tags")).yes())&&(v_r.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_ACC")])).yes()){
if ((v_s.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_s.clone().method("starts",vec![ds("POSS_")])).yes()){
return seq(vec![di(2),ds("ortak iyelikli başı niteleyen iki eş görevli ad")]);
}
}
if ((v_l.clone().field("nominal")).yes()&&(v_l.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_r.clone().method("has",vec![ds("CONV_KEN")])).yes()&&(v_r.clone().field("p").field("root").cmp_to("Eq",&ds("yap")))){
return seq(vec![di(2),ds("iyelikli yönelmeden sonra yardımcı eylemin ad bileşeni")]);
}
if (!((v_l.clone().field("key")).yes())&&(v_l.clone().field("form").method("endswith",vec![seq(vec![ds("dan"),ds("den"),ds("tan"),ds("ten")])])).yes()&&(v_m.clone().field("pos").cmp_to("Eq",&ds("PROPN")))){
if ((v_r.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_r.clone().method("has",vec![ds("AGR_2_PLUR")])).yes()&&(v_s.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("?"),ds("!"),ds("…"),ds(";")])))){
return seq(vec![di(1),ds("ayrılma ve emir arasındaki yalın nesne")]);
}
}
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_GEN")])))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().field("part")).yes()&&(v_s.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))&&(v_m.clone().field("end").cmp_to("Eq",&ds("ADV")))){
if (db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if ((v_z.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_z.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_GEN")])))&&(v_z.clone().field("p").field("root").plus(ds("n")).cmp_to("Eq",&v_root.clone())))==true{found=true;break 'search;}}break;}found}))).yes(){
return seq(vec![di(1),ds("belirleyicili tamlayan ve iyelikli başta uzun kök")]);
}
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING")])))&&(v_l.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_m.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_r.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().method("starts",vec![ds("COP_")])).yes()){
return seq(vec![di(2),ds("iç içe eylem adları ve ilgi ekli zamir yüklemi")]);
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_2_SING")])))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_s.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_s.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))){
return seq(vec![di(2),ds("bağlaç ile sıfat ve üçüncü kişi emri arasında iyelikli özne")]);
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_2_SING")])))&&(v_l.clone().field("raw").cmp_to("Eq",&ds(",")))&&(v_r.clone().field("finite")).yes()&&(v_r.clone().method("has",vec![ds("TAM_AOR")])).yes()&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_u.clone().method("has",vec![ds("INF_MAK")])).yes()){
return seq(vec![di(1),ds("ara sınır ve geniş zaman arasında ikinci kişi öznesi")]);
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_1_SING")])))&&(v_l.clone().method("has",vec![ds("CONV_INCA")])).yes()&&(v_r.clone().method("has",vec![ds("TAM_PROG1")])).yes()&&(v_r.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADV")))){
return seq(vec![di(2),ds("zarf-fiili izleyen iyelikli özne ve üçüncü kişi yüklemi")]);
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_1_PLUR"),ds("CASE_ACC")])))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_m.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_r.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_r.clone().method("has",vec![ds("AGR_2_PLUR")])).yes()){
if (db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if ((v_z.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_z.clone().field("tags").cmp_to("Eq",&v_q.clone().field("tags")))&&(v_root.clone().method("startswith",vec![v_z.clone().field("p").field("root")])).yes()&&(builtin("len",vec![v_root.clone()]).cmp_to("Gt",&builtin("len",vec![v_z.clone().field("p").field("root")]))))==true{found=true;break 'search;}}break;}found}))).yes(){
return seq(vec![di(1),ds("zaman öbeği ve emir arasındaki iyelikli nesnede uzun kök")]);
}
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("CASE_LOC")])))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_m.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().field("nominal")).yes()&&(v_s.clone().field("raw").cmp_to("Eq",&ds(",")))){
if (db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if ((v_z.clone().method("has",vec![ds("A_NESS")])).yes()&&(v_z.clone().method("has",vec![ds("CASE_LOC")])).yes())==true{found=true;break 'search;}}break;}found}))).yes(){
return seq(vec![di(1),ds("sıralı ad öbeğinde sözlüksel çoğul ve bulunma")]);
}
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_DAT")])))&&(v_l.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(v_l.clone().method("has",vec![ds("PART_AN")])).yes()&&(v_m.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_r.clone().field("raw").cut(D::Nil,di(1)).method("isdecimal",vec![])).yes()){
if (db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if ((v_z.clone().method("has",vec![ds("VN_IS")])).yes()&&(v_z.clone().method("has",vec![ds("CASE_DAT")])).yes())==true{found=true;break 'search;}}break;}found}))).yes(){
return seq(vec![di(1),ds("edilgen sıfat-fiil ve sayı arasında sözlüksel yönelme")]);
}
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&!((v_q.clone().field("tags")).yes())){
if ((v_r.clone().method("has",vec![ds("CONV_INCA")])).yes()&&(v_r.clone().field("p").field("root").cmp_to("Eq",&ds("ol")))&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_u.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_l.clone().method("has",vec![ds("CASE_LOC")])).yes()){
return seq(vec![di(1),ds("ol- zarf-fiili ile nitelik ve ardından derece öbeği")]);
}
if (!((v_left.clone()).yes())&&(v_q.clone().field("raw").method("istitle",vec![])).yes()&&(v_r.clone().field("raw").method("istitle",vec![])).yes()&&!((v_r.clone().field("key")).yes())&&(v_s.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_u.clone().method("has",vec![ds("CASE_DAT")])).yes()){
return seq(vec![di(1),ds("başta niteleyici, ardından iyelikli yer öbeği")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("DET")))&&!((v_q.clone().field("tags")).yes())){
if ((v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_l.clone().method("has",vec![ds("WITH")])).yes()&&(v_m.clone().method("has",vec![ds("CASE_INS")])).yes()&&(v_r.clone().field("nominal")).yes()&&(v_s.clone().method("has",vec![ds("ABILITY")])).yes()&&(v_s.clone().method("starts",vec![ds("AGR_1_")])).yes()){
return seq(vec![di(2),ds("ilişki sıfatı, ad başı ve birinci kişi yeterliği")]);
}
if ((v_l.clone().field("part")).yes()&&(v_l.clone().method("has",vec![ds("PART_FUT")])).yes()&&(v_r.clone().field("form").method("endswith",vec![seq(vec![ds("lar"),ds("ler")])])).yes()&&(v_s.clone().field("nominal")).yes()&&(v_u.clone().method("has",vec![ds("VOICE_PASS")])).yes()){
return seq(vec![di(1),ds("sıfat-fiil ve çoğul baş arasında belirleyici")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING")])))&&(v_l.clone().method("starts",vec![ds("COP_")])).yes()&&(v_m.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_s.clone().field("nominal")).yes()){
return seq(vec![di(2),ds("ad yükleminin ardından bağımsız yer zamiri ve yeni ad öbeği")]);
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&!((v_q.clone().field("tags")).yes())){
if (db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_z=item;if (v_z.clone().method("has",vec![ds("COP_COND")])).yes()==true{found=true;break 'search;}}break;}found}))).yes(){
if ((v_r.clone().method("has",vec![ds("CASE_INS")])).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&ds("PART")))&&(v_u.clone().field("raw").cmp_to("Eq",&ds("?")))&&(v_l.clone().field("form").method("endswith",vec![seq(vec![ds("mı"),ds("mi"),ds("mu"),ds("mü")])])).yes()){
return seq(vec![di(2),ds("iki soru seçeneği arasında bağlaç")]);
}
if (!((v_left.clone()).yes())&&(v_r.clone().method("has",vec![ds("TAM_EVID")])).yes()&&(v_s.clone().field("part")).yes()&&(v_s.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_u.clone().field("end").cmp_to("Eq",&ds("ADV")))){
return seq(vec![di(1),ds("cümle başında adlaşmış sıfat-fiilden önce alternatif")]);
}
}
if ((v_l.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_m.clone().field("finite")).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_r.clone().field("form").cmp_to("In",&unique(vec![ds("da"),ds("de")])))&&(v_s.clone().field("nominal")).yes()&&(v_u.clone().field("part")).yes()){
return seq(vec![di(2),ds("yüklemden sonra bağlaç çifti ve ikinci öbek")]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&v_m.clone().field("pos"))&&v_m.clone().field("pos").cmp_to("Eq",&ds("PROPN")))&&((ds("'").cmp_to("In",&v_r.clone().field("raw")))||(ds("’").cmp_to("In",&v_r.clone().field("raw"))))&&(v_s.clone().method("has",vec![ds("REL_KI_ADJ")])).yes()&&(v_u.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_u.clone().method("has",vec![ds("CASE_ACC")])).yes()){
return seq(vec![di(1),ds("özel adları ortak iyelikli başa bağlama")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&!((v_q.clone().field("tags")).yes())){
if ((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().field("nominal")).yes()&&(v_s.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_u.clone().field("part")).yes()&&(v_u.clone().method("has",vec![ds("POSS_3_SING")])).yes()){
return seq(vec![di(2),ds("tamlayan ile yan cümle arasında soru zarfı")]);
}
if (!((v_left.clone()).yes())&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_s.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_s.clone().method("has",vec![ds("COP_PAST")])).yes()&&(v_u.clone().field("pos").cmp_to("Eq",&ds("PRON")))){
return seq(vec![di(2),ds("cümle başında sıfat ve çoğul ad yüklemine derece desteği")]);
}
if ((v_l.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_r.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADV")))){
return seq(vec![di(2),ds("ayrılmalı ve yönelmeli eylem adları arasında tarz zarfı")]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_l.clone().field("form").cmp_to("Eq",&ds("ile")))&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_s.clone().method("has",vec![ds("ABILITY")])).yes()&&(v_u.clone().field("pos").cmp_to("Eq",&ds("PART")))){
return seq(vec![di(2),ds("birliktelik ilgecini izleyen zarf ve yönelme")]);
}
if ((v_l.clone().field("raw").cmp_to("Eq",&ds(",")))&&(v_r.clone().method("has",vec![ds("ZERO_NOUN")])).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().field("nominal")).yes()&&(v_u.clone().field("finite")).yes()){
return seq(vec![di(1),ds("adlaşmış sıfat öncesinde derece belirteci")]);
}
if ((v_l.clone().field("part")).yes()&&(v_l.clone().method("has",vec![ds("PART_FUT")])).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_s.clone().field("nominal")).yes()&&(v_u.clone().method("starts",vec![ds("COP_")])).yes()){
return seq(vec![di(1),ds("sıfat-fiili izleyen nicelik zarfı ve belirleyicili ad")]);
}
if ((v_l.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_l.clone().method("has",vec![ds("AGR_2_SING")])).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_s.clone().field("nominal")).yes()&&(v_u.clone().field("raw").cmp_to("Eq",&ds(":")))){
return seq(vec![di(1),ds("emirden sonra sıralı tarz bildirimi")]);
}
if ((v_m.clone().method("has",vec![ds("REL_KI_ADJ")])).yes()&&(v_l.clone().method("has",vec![ds("WITH")])).yes()&&!((v_r.clone().field("key")).yes())&&(v_r.clone().field("form").method("endswith",vec![seq(vec![ds("ıp"),ds("ip"),ds("up"),ds("üp")])])).yes()&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADJ")))){
return seq(vec![di(1),ds("zarf-fiil biçimi öncesinde yön zarfı")]);
}
}
return seq(vec![di(0),ds("ayırıcı bağlam kanıtı yok")]);
D::Nil }

// k585 L133
#[inline(never)]
pub(super) fn k585_resolve(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_scores=args[0].clone();
let mut v_base_key=args[1].clone();
let mut v_base_paths=args[2].clone();
let mut v_base_score=args[3].clone();
let mut v_hold=args[4].clone();
let mut v_best=D::Nil;
let mut v_d=D::Nil;
let mut v_ids=D::Nil;
let mut v_narrow=D::Nil;
let mut v_second=D::Nil;
let mut v_shared=D::Nil;
{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("mode"),ds("erteleme")),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("reason"),ds("ek kanıt yok")),(ds("strength"),di(0))]);v_d=tmp.clone();}
if (v_hold.clone()).yes(){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("koruma")),(ds("reason"),v_hold.clone())]);
}
{let tmp=v_scores.clone().ordered("score").cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_best=parts[0].clone();v_second=parts[1].clone();}
if !((v_best.clone().at(ds("score"))).yes()){
return v_d.clone();
}
if (v_best.clone().at(ds("score")).cmp_to("Eq",&v_second.clone().at(ds("score")))){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("eşit")),(ds("reason"),ds("liderler arasında destek eşit"))]);
}
v_d.clone().extend_by(vec![(ds("alt"),v_best.clone().at(ds("key"))),(ds("strength"),v_best.clone().at(ds("score"))),(ds("reason"),v_best.clone().at(ds("reason")))]);
if ((v_best.clone().at(ds("key")).cmp_to("Eq",&v_base_key.clone()))||(v_best.clone().at(ds("score")).cmp_to("LtE",&v_base_score.clone()))){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("taban"))]);
}
if ((builtin("len",vec![v_best.clone().at(ds("paths"))]).cmp_to("NotEq",&di(1)))||!((v_best.clone().at(ds("paths")).at(di(0))).yes())){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("tekil yol yok"))]);
}
{let tmp=v_best.clone().at(ds("paths")).at(di(0));v_ids=tmp.clone();}
if (v_ids.clone().cmp_to("In",&v_base_paths.clone())){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("ortak dizi"))]);
}
{let tmp=db(({let mut found=false;'search:loop{for item in v_scores.clone().iter(){let v_z=item;if !((v_z.clone().at(ds("key")).cmp_to("NotEq",&v_best.clone().at(ds("key"))))){continue;}if (v_ids.clone().cmp_to("In",&v_z.clone().at(ds("paths"))))==true{found=true;break 'search;}}break;}found}));v_shared=tmp.clone();}
{let tmp=({let lhs=db((v_best.clone().at(ds("score")).cmp_to("Eq",&di(2))));if !lhs.yes(){lhs}else{({let lhs=db(!((v_second.clone().at(ds("score"))).yes()));if !lhs.yes(){lhs}else{({let lhs=db(!((v_base_score.clone()).yes()));if !lhs.yes(){lhs}else{db(!((v_shared.clone()).yes()))}})}})}});v_narrow=tmp.clone();}
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("öneri")),(ds("arms"),(if (v_narrow.clone()).yes(){builtin("list",vec![seq(vec![ds("dar"),ds("genis")])])}else{seq(vec![ds("genis")])})),(ds("ids"),v_ids.clone())]);
D::Nil }

// k586 L13
#[inline(never)]
pub(super) fn k586_cue(env:&Frame,args:Vec<D>)->D {
assert!((2..=3).contains(&args.len()));
let mut v_left=args[0].clone();
let mut v_right=args[1].clone();
let mut v_adj_hint=args.get(2).cloned().unwrap_or_else(|| db(false));
let mut v_a=D::Nil;
let mut v_b=D::Nil;
let mut v_first=D::Nil;
let mut v_j=D::Nil;
let mut v_l=D::Nil;
let mut v_local=D::Nil;
let mut v_r=D::Nil;
let mut v_rest=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;
let mut v_w=D::Nil;

{let tmp=(if (v_left.clone()).yes(){v_left.clone().at(di(0))}else{env.word(vec![],false)});v_l=tmp.clone();}
{let tmp=seq(vec![]);v_local=tmp.clone();}
for row in v_right.clone().iter(){v_w=row;{
if (v_w.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds(","),ds("!"),ds("?"),ds(";"),ds(":"),ds("…"),ds("—"),ds("("),ds(")"),ds("“"),ds("”"),ds("\"")]))){
break;
}
v_local.clone().method("append",vec![v_w.clone()]);
}}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_local.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
if (v_r.clone().field("form").cmp_to("Eq",&ds("kadar"))){
if ((v_l.clone().field("form").cmp_to("Eq",&ds("her")))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("ADP")))){
for row in builtin("zip",vec![v_local.clone().cut(di(1),D::Nil),v_local.clone().cut(di(2),D::Nil)]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_a=parts[0].clone();v_b=parts[1].clone();{
if ((v_a.clone().method("has",{let mut flat=Vec::new();flat.extend(seq(vec![ds("TAM_COND"),ds("COP_COND")]).iter());flat})).yes()&&(v_b.clone().field("form").cmp_to("In",&unique(vec![ds("da"),ds("de")])))&&(v_b.clone().field("pos").cmp_to("Eq",&ds("CONJ")))){
return seq(vec![ds("her ne kadar"),ds("PRON"),ds("belirleyici, ilgeç, koşul ve bağlaç aynı öbekte")]);
}
}}
return seq(vec![ds("her ne kadar"),ds(""),ds("koşul ve bağlaç birlikte görülmedi")]);
}
return seq(vec![ds("ne kadar"),ds(""),ds("tek başına derece veya soru ifadesi")]);
}
if (v_r.clone().field("form").cmp_to("In",&unique(vec![ds("da"),ds("de")]))){
return seq(vec![ds("ne de"),ds(""),ds("ikinci bağlaç veya kalıp mevcut seçimi korur")]);
}
for row in builtin("enumerate",vec![v_local.clone()]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_j=parts[0].clone();v_w=parts[1].clone();{
if (v_j.clone().cmp_to("Lt",&di(2))){
continue;
}
{let tmp=v_local.clone().cut(D::Nil,v_j.clone());v_first=tmp.clone();}
{let tmp=v_local.clone().cut(v_j.clone().plus(di(1)),D::Nil);v_rest=tmp.clone();}
if ((v_w.clone().field("form").cmp_to("Eq",&ds("ne")))&&(builtin("len",vec![v_rest.clone()]).cmp_to("GtE",&di(2)))&&(v_rest.clone().at(di(0)).field("form").cmp_to("In",&unique(vec![ds("de"),ds("da")])))){
if ((k586_plain(env,vec![v_w.clone(),ds("CONJ")])).yes()&&(v_rest.clone().at(di(0)).field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_r.clone().field("nominal")).yes()&&(v_rest.clone().at(di(1)).field("nominal")).yes()&&(v_r.clone().field("p").field("root").cmp_to("Eq",&v_rest.clone().at(di(1)).field("p").field("root")))&&(db(({let mut found=false;'search:loop{for item in v_first.clone().cut(di(1),D::Nil).iter(){let v_x=item;if (v_x.clone().field("finite")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![ds("ne … ne de"),ds("CONJ"),ds("iki kolda aynı ad, arada yüklem ve doğrulanmış ikinci bağlaç")]);
}
return seq(vec![ds("ne … ne de"),ds(""),ds("paralellik veya ikinci bağın kanıtı eksik")]);
}
if (v_w.clone().field("form").cmp_to("Eq",&ds("nede"))){
if ((v_w.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_w.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_r.clone().field("nominal")).yes()&&(builtin("len",vec![v_rest.clone()]).cmp_to("GtE",&di(3)))&&(v_first.clone().at(di(-di(1).num())).method("has",vec![ds("CASE_DAT")])).yes()&&(v_rest.clone().at(di(0)).method("has",vec![ds("CASE_DAT")])).yes()&&(v_rest.clone().at(di(1)).field("nominal")).yes()&&(v_first.clone().at(di(-di(2).num())).field("finite")).yes()&&(v_rest.clone().at(di(2)).field("finite")).yes()&&(v_first.clone().at(di(-di(2).num())).method("has",vec![ds("TAM_AOR")])).yes()&&(v_rest.clone().at(di(2)).method("has",vec![ds("TAM_AOR")])).yes()){
return seq(vec![ds("ne … nede"),ds("CONJ"),ds("iki geniş zaman yüklemi ve iki yönelme, bitişik komşu sabit")]);
}
return seq(vec![ds("ne … nede"),ds(""),ds("bitişik biçim tek başına yeterli değil")]);
}
}}
if ((!((v_left.clone()).yes())||(v_l.clone().field("raw").cmp_to("In",&unique(vec![ds(","),ds("—"),ds(":")]))))&&(v_s.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_s.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&((v_s.clone().method("has",vec![ds("COP_PAST")])).yes()&&(v_s.clone().method("starts",vec![ds("AGR_")])).yes()&&(v_u.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_u.clone().method("has",vec![ds("NUMBER_PL")])).yes())){
if (v_r.clone().field("end").cmp_to("Eq",&ds("ADJ"))){
return seq(vec![ds("derece"),ds("ADV"),ds("sıfat, çoğul ad yüklemi ve çoğul zamir")]);
}
if (!((v_r.clone().field("key")).yes())&&(v_adj_hint.clone()).yes()){
return seq(vec![ds("derece"),ds("ADV"),ds("BPE komşusunun sıfat adayı, çoğul ad yüklemi ve çoğul zamir")]);
}
}
if (db(({let mut found=false;'search:loop{for item in v_local.clone().iter(){let v_x=item;if (v_x.clone().field("form").cmp_to("Eq",&ds("ne")))==true{found=true;break 'search;}}break;}found}))).yes(){
return seq(vec![ds("tekrar"),ds(""),ds("tekrar tek başına bağlaç kanıtı değil")]);
}
return seq(vec![ds("diğer"),ds(""),ds("yeni bağlam kanıtı yetersiz")]);
D::Nil }

// k586 L9
#[inline(never)]
pub(super) fn k586_plain(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_w=args[0].clone();
let mut v_pos=args[1].clone();
return builtin("bool",vec![({let lhs=v_w.clone().field("key");if !lhs.yes(){lhs}else{({let lhs=db((v_w.clone().field("p").field("root").cmp_to("Eq",&ds("ne"))));if !lhs.yes(){lhs}else{({let lhs=db((v_w.clone().field("pos").cmp_to("Eq",&v_w.clone().field("end"))&&v_w.clone().field("end").cmp_to("Eq",&v_pos.clone())));if !lhs.yes(){lhs}else{db(!((v_w.clone().field("tags")).yes()))}})}})}})]);
D::Nil }

// k587 L15
#[inline(never)]
pub(super) fn k587_support(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_q=args[0].clone();
let mut v_options=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_end=D::Nil;
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;
let mut v_v=D::Nil;

{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_l=parts[0].clone();v_m=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(4));let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();v_v=parts[3].clone();}
{let tmp=({let lhs=db(!((v_r.clone().field("raw")).yes()));if lhs.yes(){lhs}else{db((v_r.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("?"),ds("!"),ds("…"),ds(";")]))))}});v_end=tmp.clone();}
if ((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("ADV")))&&!((v_q.clone().field("tags")).yes())&&(v_q.clone().field("form").cmp_to("Eq",&ds("ne")))){
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_l.clone().field("form").cmp_to("In",&unique(vec![ds("ama"),ds("fakat"),ds("ancak"),ds("oysa"),ds("lakin")])))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&!((v_r.clone().field("tags")).yes())&&(k587_root(env,vec![v_r.clone()]).cmp_to("In",&unique(vec![ds("alaka"),ds("alâka")])))&&(v_m.clone().field("finite")).yes()&&(v_s.clone().field("nominal")).yes()&&(v_u.clone().method("has",vec![ds("CONV_KEN")])).yes()){
return seq(vec![di(2),ds("karşıtlık bağlacından sonra tepki kalıbı ve zarf-fiilli açıklama")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NUM")))&&!((v_q.clone().field("tags")).yes())&&(v_q.clone().field("form").cmp_to("Eq",&ds("bir")))&&(v_r.clone().field("nominal")).yes()&&(k587_root(env,vec![v_r.clone()]).cmp_to("In",&unique(vec![ds("defa"),ds("kere"),ds("kez"),ds("tane")])))){
if (!((v_r.clone().field("tags")).yes())&&(v_l.clone().method("has",vec![ds("CASE_LOC")])).yes()&&((v_s.clone().field("finite")).yes()||((v_s.clone().field("form").cmp_to("Eq",&ds("daha")))&&(v_u.clone().field("finite")).yes()))){
return seq(vec![di(2),ds("bulunma öbeği ve yüklem arasında sayma birimi")]);
}
if (!((v_r.clone().field("tags")).yes())&&(v_l.clone().field("form").cmp_to("In",&unique(vec![ds("de"),ds("da")])))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_s.clone().field("form").cmp_to("Eq",&ds("daha")))&&(v_u.clone().method("has",vec![ds("CASE_DAT")])).yes()){
return seq(vec![di(1),ds("sayma biriminden sonra artış ve yönelme")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("ADP")))&&!((v_q.clone().field("tags")).yes())){
if ((v_q.clone().field("form").cmp_to("Eq",&ds("aşkın")))&&(v_m.clone().field("pos").cmp_to("Eq",&ds("NUM")))&&(k587_root(env,vec![v_l.clone()]).cmp_to("In",&unique(vec![ds("gün"),ds("hafta"),ds("ay"),ds("yıl"),ds("sene"),ds("saat"),ds("dakika")])))&&(v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_r.clone().field("nominal")).yes()&&(v_s.clone().field("finite")).yes()){
return seq(vec![di(2),ds("sayı ve belirtmeli süreden sonra miktar ilgeci")]);
}
if ((v_q.clone().field("form").cmp_to("Eq",&ds("başka")))&&(v_l.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_r.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_s.clone().field("form").cmp_to("In",&unique(vec![ds("da"),ds("de")])))&&(v_u.clone().field("part")).yes()){
return seq(vec![di(2),ds("ayrılma tümleci ile çoğul öbek arasında dışlama")]);
}
if (v_q.clone().field("form").cmp_to("In",&unique(vec![ds("önce"),ds("sonra")]))){
if ((v_l.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_l.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_INS")])).yes()){
return seq(vec![di(2),ds("ayrılmalı eylem adını izleyen zaman ilgeci ve yeni öbek")]);
}
if ((k587_root(env,vec![v_l.clone()]).cmp_to("In",&unique(vec![ds("gün"),ds("hafta"),ds("ay"),ds("yıl"),ds("sene"),ds("saat"),ds("dakika")])))&&(v_l.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_r.clone().field("part")).yes()&&(v_s.clone().method("has",vec![ds("CASE_ACC")])).yes()){
return seq(vec![di(1),ds("çoğul süre ve sıfat-fiil arasında zaman ilgeci")]);
}
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("CONJ")))&&!((v_q.clone().field("tags")).yes())){
if ((v_q.clone().field("form").cmp_to("Eq",&ds("ile")))&&(v_l.clone().field("nominal")).yes()&&(v_r.clone().field("nominal")).yes()&&(v_s.clone().field("form").cmp_to("In",&unique(vec![ds("arasında"),ds("arasındaki")])))){
return seq(vec![di(2),ds("ortak aralık bildiren iki adın bağlanması")]);
}
if ((v_q.clone().field("form").cmp_to("Eq",&ds("yalnız")))&&!((v_left.clone()).yes())&&(v_r.clone().method("has",vec![ds("TAM_OPT")])).yes()&&(v_r.clone().method("starts",vec![ds("AGR_1_")])).yes()&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADJ")))){
return seq(vec![di(1),ds("cümle başında birinci kişi istek kipine geçiş")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("PRON")))&&!((v_q.clone().field("tags")).yes())&&(v_q.clone().field("form").cmp_to("In",&unique(vec![ds("bu"),ds("o"),ds("şu")])))){
if ((v_l.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_l.clone().field("part")).yes()&&(v_r.clone().field("form").cmp_to("In",&unique(vec![ds("yana"),ds("beri")])))&&(v_s.clone().field("raw").cmp_to("Eq",&ds(",")))){
return seq(vec![di(2),ds("ayrılmalı yan cümle ile zaman sınırı arasında gösterme zamiri")]);
}
if ((v_r.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_s.clone().method("starts",vec![ds("COP_")])).yes()&&(v_u.clone().field("raw").cmp_to("Eq",&ds("?")))){
return seq(vec![di(1),ds("ad ve soru yükleminden önce bağımsız gösterme olasılığı")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().method("has",vec![ds("PART_FUT"),ds("PART_DIK")])).yes()&&(v_q.clone().method("starts",vec![ds("POSS_")])).yes()){
if ((v_r.clone().field("nominal")).yes()&&((v_r.clone().method("has",vec![ds("CASE_ACC"),ds("CASE_GEN")])).yes()||(v_s.clone().field("finite")).yes())&&(db(({let mut found=false;'search:loop{for item in v_options.clone().iter(){let v_z=item;if ((v_z.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_z.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_z.clone().field("tags").cmp_to("Eq",&v_q.clone().field("tags")))&&(k587_root(env,vec![v_z.clone()]).cmp_to("Eq",&k587_root(env,vec![v_q.clone()]))))==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(2),ds("çekimli ad başını niteleyen sıfat-fiil, son tür ayrımı")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("VERB")))&&(v_q.clone().method("has",vec![ds("TAM_FUT")])).yes()&&(v_q.clone().field("finite")).yes()){
if ((v_l.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_r.clone().method("has",vec![ds("COP_COND")])).yes()&&(k587_root(env,vec![v_r.clone()]).cmp_to("Eq",&ds("ol")))&&(v_r.clone().method("starts",vec![ds("AGR_1_")])).yes()){
return seq(vec![di(1),ds("yönelme ardından koşullu yardımcı eylem")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("end").cmp_to("Eq",&ds("VERB")))&&(v_q.clone().method("starts",vec![ds("COP_")])).yes()&&(v_l.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_l.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_end.clone()).yes()){
if ((v_m.clone().method("has",vec![ds("CASE_INS")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_options.clone().iter(){let v_z=item;if ((v_z.clone().field("finite")).yes()&&(v_z.clone().method("has",vec![ds("POLARITY_NEG")])).yes())==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(2),ds("eylem adlı öznenin ardından ek fiilli nitelik")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&!((v_q.clone().field("tags")).yes())){
if (!((v_left.clone()).yes())&&(k587_root(env,vec![v_r.clone()]).cmp_to("Eq",&ds("ol")))&&(v_r.clone().method("has",vec![ds("PART_AN")])).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_s.clone().method("starts",vec![ds("COP_")])).yes()&&(v_u.clone().field("form").cmp_to("Eq",&ds("ki")))){
return seq(vec![di(2),ds("adlaşmış yardımcı fiil ve zamir yüklemi önünde nitelik")]);
}
}
if ((v_q.clone().field("pos").cmp_to("Eq",&ds("PROPN")))&&!((v_q.clone().field("tags")).yes())&&(v_q.clone().field("raw").method("istitle",vec![])).yes()&&!((v_left.clone()).yes())){
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("PROPN")))&&(v_r.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_DAT")])).yes()&&!((v_l.clone().field("raw")).yes())){
return seq(vec![di(1),ds("tamlayan ekli özel adın ilk bileşeni")]);
}
}
if (v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN"))){
if (v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING")]))){
if ((v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_r.clone().method("has",vec![ds("TAM_PROG1")])).yes()&&(k587_root(env,vec![v_r.clone()]).cmp_to("Eq",&ds("bulun")))&&(v_end.clone()).yes()){
return seq(vec![di(2),ds("varlık bildiren yüklemden önce belirtisiz tamlama")]);
}
if ((v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(k587_root(env,vec![v_r.clone()]).cmp_to("Eq",&ds("ol")))&&(v_r.clone().method("has",vec![ds("TAM_PAST")])).yes()&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADV")))){
return seq(vec![di(1),ds("yalın ad ve oluş yüklemi arasında iyelikli baş")]);
}
if ((v_l.clone().field("raw").cmp_to("Eq",&ds(",")))&&(v_r.clone().field("nominal")).yes()&&(v_s.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_s.clone().field("form").cmp_to("Eq",&ds("gibi")))&&(v_u.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(k587_root(env,vec![v_v.clone()]).cmp_to("Eq",&ds("ol")))){
return seq(vec![di(2),ds("benzetmeli ad yükleminin öznesinde iyelik")]);
}
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL")])))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_r.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(k587_root(env,vec![v_r.clone()]).cmp_to("Eq",&k587_root(env,vec![v_s.clone()])))&&(v_u.clone().field("finite")).yes()){
return seq(vec![di(2),ds("belirleyicili çoğul özne ve tekrarlı hâl öbeği")]);
}
if (!((v_q.clone().field("tags")).yes())&&(v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_l.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_r.clone().method("has",vec![ds("ABILITY")])).yes()&&(k587_root(env,vec![v_r.clone()]).cmp_to("Eq",&ds("say")))&&(v_end.clone()).yes()){
return seq(vec![di(1),ds("belirtili nesne ardından birleşik yüklemin ad bileşeni")]);
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_ABL")])))&&(v_l.clone().method("has",vec![ds("PART_AN")])).yes()&&(v_m.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_m.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&((v_r.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().method("starts",vec![ds("COP_")])).yes())){
return seq(vec![di(1),ds("iyelikli eylem adından sonra parçayı belirten ayrılma")]);
}
}
return seq(vec![di(0),ds("ayırıcı bağlam yok")]);
D::Nil }

// k587 L85
#[inline(never)]
pub(super) fn k587_resolve(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_scores=args[0].clone();
let mut v_base=args[1].clone();
let mut v_lock=args[2].clone();
let mut v_arm=args[3].clone();
let mut v_best=D::Nil;
let mut v_column=D::Nil;
let mut v_current=D::Nil;
let mut v_d=D::Nil;
let mut v_high=D::Nil;
let mut v_ids=D::Nil;
let mut v_leaders=D::Nil;
let mut v_rivals=D::Nil;

{let tmp=(if (v_arm.clone().cmp_to("Eq",&ds("yerel"))){ds("local")}else{ds("hint")});v_column=tmp.clone();}
{let tmp=builtin("max",vec![({let mut buf=Vec::new();for item in v_scores.clone().iter(){let v_x=item;buf.push(v_x.clone().at(v_column.clone()));}seq(buf)})]);v_high=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_scores.clone().iter(){let v_x=item;if !((v_x.clone().at(v_column.clone()).cmp_to("Eq",&v_high.clone()))){continue;}buf.push(v_x.clone());}seq(buf)});v_leaders=tmp.clone();}
{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("key"),v_base.clone()),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("mode"),ds("erteleme")),(ds("reason"),ds("destek yok")),(ds("strength"),v_high.clone())]);v_d=tmp.clone();}
if (v_lock.clone()).yes(){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("koruma")),(ds("reason"),v_lock.clone())]);
}
if !((v_high.clone()).yes()){
return v_d.clone();
}
if (builtin("len",vec![v_leaders.clone()]).cmp_to("NotEq",&di(1))){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("eşit")),(ds("reason"),ds("birden fazla aday aynı desteği aldı"))]);
}
{let tmp=v_leaders.clone().at(di(0));v_best=tmp.clone();}
v_d.clone().extend_by(vec![(ds("alt"),v_best.clone().at(ds("key"))),(ds("reason"),v_best.clone().at(v_column.clone().plus(ds("_reason"))))]);
if (v_best.clone().at(ds("key")).cmp_to("Eq",&v_base.clone())){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("taban"))]);
}
if ((builtin("len",vec![v_best.clone().at(ds("paths"))]).cmp_to("NotEq",&di(1)))||!((v_best.clone().at(ds("paths")).at(di(0))).yes())){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("tekil yol yok"))]);
}
{let tmp=v_best.clone().at(ds("paths")).at(di(0));v_ids=tmp.clone();}
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in v_scores.clone().iter(){let v_z=item;if !((v_z.clone().at(ds("key")).cmp_to("Eq",&v_base.clone()))){continue;}buf.push(v_z.clone());}seq(buf)})]);v_current=tmp.clone();}
if (v_ids.clone().cmp_to("In",&v_current.clone().at(ds("paths")))){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("ortak dizi"))]);
}
{let tmp=({let mut buf=Vec::new();for item in v_scores.clone().iter(){let v_x=item;if !((v_x.clone().at(ds("key")).cmp_to("NotEq",&v_best.clone().at(ds("key"))))){continue;}buf.push(v_x.clone());}seq(buf)});v_rivals=tmp.clone();}
if ((v_arm.clone().cmp_to("Eq",&ds("yerel")))&&((v_high.clone().cmp_to("Lt",&di(2)))||(db(({let mut found=false;'search:loop{for item in v_rivals.clone().iter(){let v_x=item;if ((v_x.clone().at(v_column.clone())).yes()||(v_ids.clone().cmp_to("In",&v_x.clone().at(ds("paths")))))==true{found=true;break 'search;}}break;}found}))).yes())){
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("sınırlı destek"))]);
}
return dict(vec![(D::Nil,v_d.clone()),(ds("mode"),ds("öneri")),(ds("arms"),seq(vec![v_arm.clone()])),(ds("ids"),v_ids.clone())]);
D::Nil }

// k588 L10
#[inline(never)]
pub(super) fn k588_risky(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_w=args[0].clone();
let mut v_hint=args[1].clone();
let mut v_other=args[2].clone();
return builtin("bool",vec![({let lhs=v_hint.clone();if !lhs.yes(){lhs}else{({let lhs=db((v_w.clone().field("pos").cmp_to("Eq",&v_w.clone().field("end"))&&v_w.clone().field("end").cmp_to("Eq",&ds("NOUN"))));if !lhs.yes(){lhs}else{({let lhs=v_w.clone().method("has",vec![ds("NUMBER_PL")]);if !lhs.yes(){lhs}else{({let lhs=db(!((v_other.clone().method("has",vec![ds("NUMBER_PL")])).yes()));if !lhs.yes(){lhs}else{({let lhs=k588_name_like(env,vec![v_w.clone()]);if !lhs.yes(){lhs}else{k588_name_like(env,vec![v_other.clone()])}})}})}})}})}})]);
D::Nil }

// k588 L16
#[inline(never)]
pub(super) fn k588_role(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();
return seq(vec![v_w.clone().method("has",vec![ds("NUMBER_PL")]),builtin("tuple",vec![({let mut buf=Vec::new();for item in v_w.clone().field("tags").iter(){let v_t=item;if !((v_t.clone().method("startswith",vec![seq(vec![ds("POSS_"),ds("CASE_")])])).yes()){continue;}buf.push(v_t.clone());}seq(buf)})])]);
D::Nil }

// k589 L133
#[inline(never)]
pub(super) fn k589_support(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
if (!((v_t.clone().field("key")).yes())||!((v_q.clone().field("key")).yes())||(v_t.clone().field("key").cmp_to("Eq",&v_q.clone().field("key")))){
return seq(vec![di(0),ds("")]);
}
if ((k589_noun(env,vec![v_t.clone()])).yes()&&(k589_noun(env,vec![v_q.clone()])).yes()){
return k589_ownership(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone()]);
}
if (v_t.clone().field("pos").cmp_to("Eq",&v_q.clone().field("pos"))&&v_q.clone().field("pos").cmp_to("Eq",&ds("VERB"))){
return k589_clause(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone()]);
}
if (ds("NOUN").cmp_to("In",&unique(vec![v_t.clone().field("pos"),v_q.clone().field("pos")]))){
return k589_nominal_rival(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone()]);
}
return k589_modifier(env,vec![v_t.clone(),v_q.clone(),v_left.clone(),v_right.clone()]);
D::Nil }

// k589 L145
#[inline(never)]
pub(super) fn k589_resolve(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_scores=args[1].clone();
let mut v_arm=args[2].clone();
let mut v_lock=args[3].clone();
let mut v_active=D::Nil;
let mut v_col=D::Nil;
let mut v_v=D::Nil;
let mut v_x=D::Nil;
{let tmp=(if (v_arm.clone().cmp_to("Eq",&ds("dar"))){ds("local")}else{ds("wide")});v_col=tmp.clone();}
{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("key"),v_t.clone().field("key")),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("strength"),di(0)),(ds("reason"),ds("ayırıcı kanıt yok")),(ds("mode"),ds("erteleme"))]);v_v=tmp.clone();}
if (v_lock.clone()).yes(){
return dict(vec![(D::Nil,v_v.clone()),(ds("mode"),ds("koruma")),(ds("reason"),v_lock.clone())]);
}
{let tmp=({let mut buf=Vec::new();for item in v_scores.clone().iter(){let v_x=item;if !((v_x.clone().at(v_col.clone())).yes()){continue;}buf.push(v_x.clone());}seq(buf)});v_active=tmp.clone();}
if !((v_active.clone()).yes()){
return v_v.clone();
}
if (builtin("len",vec![v_active.clone()]).cmp_to("NotEq",&di(1))){
return dict(vec![(D::Nil,v_v.clone()),(ds("mode"),ds("rakip")),(ds("reason"),ds("birden çok destekli aday"))]);
}
{let tmp=v_active.clone().at(di(0));v_x=tmp.clone();}
v_v.clone().extend_by(vec![(ds("alt"),v_x.clone().at(ds("key"))),(ds("strength"),v_x.clone().at(v_col.clone())),(ds("reason"),v_x.clone().at(v_col.clone().plus(ds("_reason"))))]);
if ((v_arm.clone().cmp_to("Eq",&ds("dar")))&&(v_x.clone().at(v_col.clone()).cmp_to("Lt",&di(2)))){
return dict(vec![(D::Nil,v_v.clone()),(ds("mode"),ds("zayıf"))]);
}
if ((builtin("len",vec![v_x.clone().at(ds("paths"))]).cmp_to("NotEq",&di(1)))||!((v_x.clone().at(ds("paths")).at(di(0))).yes())){
return dict(vec![(D::Nil,v_v.clone()),(ds("mode"),ds("çoklu yol"))]);
}
if (db(({let mut found=false;'search:loop{for item in v_scores.clone().iter(){let v_y=item;if !((v_y.clone().at(ds("key")).cmp_to("NotEq",&v_x.clone().at(ds("key"))))){continue;}if (v_x.clone().at(ds("paths")).at(di(0)).cmp_to("In",&v_y.clone().at(ds("paths"))))==true{found=true;break 'search;}}break;}found}))).yes(){
return dict(vec![(D::Nil,v_v.clone()),(ds("mode"),ds("ortak dizi"))]);
}
return dict(vec![(D::Nil,v_v.clone()),(ds("arms"),seq(vec![v_arm.clone()])),(ds("ids"),v_x.clone().at(ds("paths")).at(di(0))),(ds("mode"),ds("öneri"))]);
D::Nil }

// k590 L35
#[inline(never)]
pub(super) fn k590_resolve(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_key=args[0].clone();
let mut v_ids=args[1].clone();
let mut v_d=args[2].clone();
let mut v_arm=args[3].clone();
let mut v_alt=D::Nil;
let mut v_col=D::Nil;
let mut v_rival=D::Nil;
let mut v_scores=D::Nil;
let mut v_seq=D::Nil;
let mut v_siblings=D::Nil;
let mut v_supported=D::Nil;
let mut v_vote=D::Nil;
let mut v_x=D::Nil;

{let tmp=dict(vec![(ds("key"),v_key.clone()),(ds("arms"),seq(vec![])),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("siblings"),seq(vec![])),(ds("strength"),di(0)),(ds("mode"),ds("erteleme")),(ds("reason"),ds("ayırt edici fiil desteği yok"))]);v_vote=tmp.clone();}
if ((v_d.clone().at(ds("lock"))).yes()||(v_d.clone().at(ds("key")).cmp_to("NotEq",&v_key.clone()))||(v_d.clone().at(ds("decisions")).at(ds("genis")).at(ds("arms"))).yes()){
return dict(vec![(D::Nil,v_vote.clone()),(ds("mode"),ds("koruma")),(ds("reason"),ds("önceki müdahale sabit"))]);
}
if (env.path(v_key.clone()).field("pos").cmp_to("NotEq",&ds("VERB"))){
return dict(vec![(D::Nil,v_vote.clone()),(ds("mode"),ds("kapsam dışı")),(ds("reason"),ds("taban kökü fiil değil"))]);
}
{let tmp=v_d.clone().at(ds("scores"));v_scores=tmp.clone();}
{let tmp=(if (v_arm.clone().cmp_to("Eq",&ds("dar"))){ds("local")}else{ds("wide")});v_col=tmp.clone();}
{let tmp=({let mut buf=Vec::new();for item in v_scores.clone().iter(){let v_x=item;if !((v_x.clone().at(v_col.clone()).cmp_to("Gt",&di(0)))){continue;}buf.push(v_x.clone());}seq(buf)});v_supported=tmp.clone();}
if !((v_supported.clone()).yes()){
return v_vote.clone();
}
if (builtin("len",vec![v_supported.clone()]).cmp_to("NotEq",&di(1))){
return dict(vec![(D::Nil,v_vote.clone()),(ds("mode"),ds("rakip")),(ds("reason"),ds("birden çok destekli çözümleme"))]);
}
{let tmp=v_supported.clone().at(di(0));v_x=tmp.clone();}
{let tmp=v_x.clone().at(ds("key"));v_alt=tmp.clone();}
v_vote.clone().extend_by(vec![(ds("alt"),v_alt.clone()),(ds("strength"),v_x.clone().at(v_col.clone())),(ds("reason"),v_x.clone().at(v_col.clone().plus(ds("_reason"))))]);
if ((v_arm.clone().cmp_to("Eq",&ds("dar")))&&(v_x.clone().at(v_col.clone()).cmp_to("Lt",&di(2)))){
return dict(vec![(D::Nil,v_vote.clone()),(ds("mode"),ds("zayıf"))]);
}
if ((v_alt.clone().cmp_to("Eq",&v_key.clone()))||(env.path(v_alt.clone()).field("pos").cmp_to("NotEq",&ds("VERB")))||(env.path(v_alt.clone()).field("root").cmp_to("NotEq",&env.path(v_key.clone()).field("root")))){
return dict(vec![(D::Nil,v_vote.clone()),(ds("mode"),ds("kök")),(ds("reason"),ds("aynı fiilin farklı çözümlemesi gerekli"))]);
}
if ((builtin("len",vec![v_x.clone().at(ds("paths"))]).cmp_to("NotEq",&di(1)))||!((v_x.clone().at(ds("paths")).at(di(0))).yes())){
return dict(vec![(D::Nil,v_vote.clone()),(ds("mode"),ds("yol")),(ds("reason"),ds("önerinin tek bir dizisi yok"))]);
}
{let tmp=v_x.clone().at(ds("paths")).at(di(0));v_seq=tmp.clone();}
{let tmp=k590_owners(env,vec![v_scores.clone()]).at(builtin("tuple",vec![v_seq.clone()])).minus(unique(vec![v_alt.clone()])).ordered("normal");v_siblings=tmp.clone();}
{let tmp=v_siblings.clone();v_vote.clone().put(ds("siblings"),tmp.clone());}
if ((v_ids.clone().cmp_to("Eq",&v_seq.clone()))||(v_key.clone().cmp_to("In",&v_siblings.clone()))){
return dict(vec![(D::Nil,v_vote.clone()),(ds("mode"),ds("tabanla ortak")),(ds("reason"),ds("tabanın fiziksel yoluna dokunma"))]);
}
if ((builtin("len",vec![v_siblings.clone()]).cmp_to("NotEq",&di(1)))||!((k590_noun_pair(env,vec![v_alt.clone(),v_siblings.clone().at(di(0))])).yes())){
return dict(vec![(D::Nil,v_vote.clone()),(ds("mode"),ds("ayrı yapı")),(ds("reason"),ds("yalnız aynı fiilin doğrudan ve sıfır ekli adlaşma çifti sınanır"))]);
}
{let tmp=builtin("next",vec![({let mut buf=Vec::new();for item in v_scores.clone().iter(){let v_z=item;if !((v_z.clone().at(ds("key")).cmp_to("Eq",&v_siblings.clone().at(di(0))))){continue;}buf.push(v_z.clone());}seq(buf)})]);v_rival=tmp.clone();}
if ((v_rival.clone().at(ds("local"))).yes()||(v_rival.clone().at(ds("wide"))).yes()||(v_rival.clone().at(ds("paths")).cmp_to("NotEq",&seq(vec![v_seq.clone()])))){
return dict(vec![(D::Nil,v_vote.clone()),(ds("mode"),ds("rakip")),(ds("reason"),ds("eş dizili adayın ayrı desteği veya yolu var"))]);
}
return dict(vec![(D::Nil,v_vote.clone()),(ds("mode"),ds("öneri")),(ds("arms"),seq(vec![v_arm.clone()])),(ds("ids"),v_seq.clone())]);
D::Nil }

// k591 L30
#[inline(never)]
pub(super) fn k591_support(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_kind=args[0].clone();
let mut v_t=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_n=D::Nil;
let mut v_note=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;
let mut v_v=D::Nil;

{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_l=parts[0].clone();v_m=parts[1].clone();v_n=parts[2].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(4));let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();v_v=parts[3].clone();}
if (v_kind.clone().cmp_to("Eq",&ds("WITH"))){
if ((v_r.clone().field("finite")).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_r.clone().method("has",vec![ds("TAM_COND")])).yes()&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADV")))){
return seq(vec![di(2),ds("koşullu yüklemin hemen önünde eylem nitelemesi"),ds("")]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_r.clone().field("nominal")).yes()&&!((v_r.clone().field("tags")).yes())&&(v_s.clone().field("finite")).yes()&&(k587_root(env,vec![v_s.clone()]).cmp_to("In",&unique(vec![ds("et"),ds("eyle")])))&&(!((v_u.clone().field("raw")).yes())||(v_u.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("?"),ds("!"),ds("…"),ds(","),ds(";"),ds(":")]))))){
return seq(vec![di(1),ds("ilgeç öbeğinden sonra birleşik eylemi niteleme"),ds("Yalın ad da sıfatla nitelenebilir")]);
}
}
if ((v_kind.clone().cmp_to("Eq",&ds("PART_FUT")))&&(v_t.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_l.clone().field("nominal")).yes()){
if ((v_r.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_s.clone().method("has",vec![ds("CONV_KEN")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(2),di(5)).iter(){let v_w=item;if ((v_w.clone().field("finite")).yes()&&(v_w.clone().method("has",vec![ds("AGR_2_PLUR")])).yes())==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(2),ds("belirtmeli baş ve zarf-fiilden sonra ikinci çoğul yüklem"),ds("")]);
}
if ((v_r.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_l.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_u.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_v.clone().method("has",vec![ds("VN_MA")])).yes()&&(k587_root(env,vec![v_v.clone()]).cmp_to("Eq",&k587_root(env,vec![v_r.clone()])))){
return seq(vec![di(2),ds("tamlayan eylem adı ve niteleme sonrası tekrarlanan baş"),ds("")]);
}
}
if ((v_kind.clone().cmp_to("Eq",&ds("PART_DIK")))&&(v_t.clone().field("end").cmp_to("Eq",&ds("NOUN")))){
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("PROPN")))&&(v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().field("nominal")).yes()&&!((v_r.clone().field("tags")).yes())&&(v_s.clone().field("finite")).yes()&&!((v_s.clone().method("starts",vec![ds("COP_")])).yes())&&(!((v_u.clone().field("raw")).yes())||(v_u.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("?"),ds("!"),ds("…"),ds(","),ds(";"),ds(":")]))))){
return seq(vec![di(2),ds("özel ad tamlayanı, yalın baş ve ayrı çekimli yüklem"),ds("")]);
}
}
if ((v_kind.clone().cmp_to("Eq",&ds("PART_DIK")))&&(v_t.clone().field("end").cmp_to("Eq",&ds("ADJ")))){
if ((k587_root(env,vec![v_t.clone()]).cmp_to("Eq",&ds("ol")))&&(v_l.clone().field("nominal")).yes()&&(v_l.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().field("nominal")).yes()&&(k587_root(env,vec![v_r.clone()]).cmp_to("In",&unique(vec![ds("gerçek"),ds("bilgi"),ds("haber"),ds("iddia"),ds("görüş"),ds("kanıt"),ds("düşünce"),ds("beklenti"),ds("olasılık")])))&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_ACC"),ds("CASE_GEN"),ds("CASE_DAT"),ds("CASE_LOC"),ds("CASE_ABL")])).yes()){
return seq(vec![di(2),ds("iyelikli içerik adına bağlanan önerme"),ds("")]);
}
{let tmp=ds("Sağdaki ad sıfat-fiilin başı da olabilir");v_note=tmp.clone();}
if ((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_s.clone().field("nominal")).yes()&&(v_s.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_u.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_u.clone().method("has",vec![ds("POSS_3_SING")])).yes()){
return seq(vec![di(1),ds("iç içe iki tamlayan ve iyelikli eylem adı"),v_note.clone()]);
}
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("NUM")))&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_u.clone().field("nominal")).yes()&&(v_u.clone().method("has",vec![ds("CASE_INS")])).yes()&&(v_v.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(4),D::Nil).iter(){let v_w=item;if (v_w.clone().method("has",vec![ds("CASE_GEN")])).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("sayı, niteleme ve araç hâlinden sonra uzayan tamlayan"),v_note.clone()]);
}
if ((v_l.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_r.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_u.clone().method("has",vec![ds("CONV_IP")])).yes()&&(v_v.clone().field("finite")).yes()){
return seq(vec![di(1),ds("ayrılmalı tümleç ve yönelmeli birleşik eylem zinciri"),v_note.clone()]);
}
if ((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_l.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_u.clone().field("nominal")).yes()&&(v_v.clone().field("finite")).yes()){
return seq(vec![di(1),ds("iç nesne, iyelikli yer öbeği ve ayrı yüklem"),v_note.clone()]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_r.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_s.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_u.clone().method("has",vec![ds("CONV_MADAN")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(3),D::Nil).iter(){let v_w=item;if (v_w.clone().field("finite")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("bağlaç sonrası iyelikli ad ve olumsuz zarf-fiil öbeği"),v_note.clone()]);
}
if ((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_m.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_n.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_u.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(3),D::Nil).iter(){let v_w=item;if ((v_w.clone().method("has",vec![ds("PART_DIK")])).yes()&&(v_w.clone().method("has",vec![ds("CASE_ACC")])).yes())==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("sıralı tamlayanlar ardından ikinci iyelikli yan cümle"),v_note.clone()]);
}
}
return seq(vec![di(0),ds("ayırıcı kanıt yok"),ds("")]);
D::Nil }

// k587 L11
#[inline(never)]
pub(super) fn k587_root(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();
return (if (v_w.clone().field("key")).yes(){v_w.clone().field("p").field("root")}else{ds("")});
D::Nil }

// k592 L76
#[inline(never)]
pub(super) fn k592_pair_evidence(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_left=args[1].clone();
let mut v_right=args[2].clone();
let mut v_back=D::Nil;
let mut v_front=D::Nil;
let mut v_i=D::Nil;
let mut v_tail=D::Nil;
let mut v_w=D::Nil;

if ((v_t.clone().field("pos").cmp_to("NotEq",&v_t.clone().field("end")))||(v_t.clone().field("pos").cmp_to("NotEq",&ds("ADJ")))||(v_t.clone().field("tags")).yes()){
return seq(vec![di(0),ds("")]);
}
let f_same=|args:Vec<D>|->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();
return ({let lhs=db((v_w.clone().field("form").cmp_to("Eq",&v_t.clone().field("form"))));if !lhs.yes(){lhs}else{db((v_w.clone().field("key").cmp_to("Eq",&v_t.clone().field("key"))))}});
D::Nil };
{let tmp=builtin("bool",vec![({let lhs=v_right.clone();if !lhs.yes(){lhs}else{f_same(vec![v_right.clone().at(di(0))])}})]);v_front=tmp.clone();}
{let tmp=builtin("bool",vec![({let lhs=v_left.clone();if !lhs.yes(){lhs}else{f_same(vec![v_left.clone().at(di(0))])}})]);v_back=tmp.clone();}
if (v_front.clone().cmp_to("Eq",&v_back.clone())){
return seq(vec![di(0),ds("")]);
}
if (((v_front.clone()).yes()&&(builtin("len",vec![v_right.clone()]).cmp_to("Gt",&di(1)))&&(f_same(vec![v_right.clone().at(di(1))])).yes())||((v_back.clone()).yes()&&(builtin("len",vec![v_left.clone()]).cmp_to("Gt",&di(1)))&&(f_same(vec![v_left.clone().at(di(1))])).yes())){
return seq(vec![di(0),ds("")]);
}
{let tmp=(if (v_front.clone()).yes(){v_right.clone().cut(di(1),D::Nil)}else{v_right.clone()});v_tail=tmp.clone();}
for row in builtin("enumerate",vec![v_tail.clone().cut(D::Nil,di(5))]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_i=parts[0].clone();v_w=parts[1].clone();{
if ((v_w.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("?"),ds("!"),ds("…"),ds(","),ds(";"),ds(":")])))||(v_w.clone().field("pos").cmp_to("Eq",&ds("CONJ")))){
break;
}
if ((v_w.clone().field("part")).yes()||(v_w.clone().field("finite")).yes()||(v_w.clone().method("starts",vec![ds("CONV_")])).yes()){
if ((v_i.clone().cmp_to("GtE",&di(1)))&&(v_w.clone().method("has",vec![ds("PART_AN")])).yes()&&(db(({let mut found=true;'search:loop{for item in v_tail.clone().cut(D::Nil,v_i.clone()).iter(){let v_x=item;if (v_x.clone().field("raw").method("isalpha",vec![])).yes()==false{found=false;break 'search;}}break;}found}))).yes()){
return seq(vec![di(2),ds("ikilemeden sonra araya nesne alan sıfat-fiil")]);
}
if ((v_i.clone().cmp_to("GtE",&di(2)))&&(v_w.clone().field("finite")).yes()&&(db(({let mut found=false;'search:loop{for item in v_tail.clone().cut(D::Nil,v_i.clone()).iter(){let v_x=item;if (v_x.clone().field("nominal")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("ikileme ve araya ad giren çekimli eylem")]);
}
break;
}
}}
return seq(vec![di(0),ds("")]);
D::Nil }

// k592 L38
#[inline(never)]
pub(super) fn k592_support(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_kind=D::Nil;
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_n=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;

{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_l=parts[0].clone();v_m=parts[1].clone();v_n=parts[2].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
{let tmp=k592_group(env,vec![v_t.clone(),v_q.clone()]);v_kind=tmp.clone();}
if ((v_kind.clone().cmp_to("Eq",&ds("root")))&&(v_t.clone().field("pos").cmp_to("Eq",&v_q.clone().field("pos"))&&v_q.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_t.clone().field("end").cmp_to("Eq",&v_q.clone().field("end")))){
if ((v_q.clone().field("p").field("chain").cmp_to("Eq",&seq(vec![seq(vec![ds("VOICE_CAUS"),ds("VERB")])]).plus(v_t.clone().field("p").field("chain"))))&&(k587_root(env,vec![v_t.clone()]).cmp_to("Eq",&k587_root(env,vec![v_q.clone()]).plus(ds("t"))))&&(v_t.clone().method("has",vec![ds("TAM_PROG1")])).yes()&&(v_t.clone().field("finite")).yes()&&(v_r.clone().field("raw").cmp_to("Eq",&ds("?")))&&((v_l.clone().field("end").cmp_to("In",&seq(vec![ds("ADJ"),ds("ADV")])))||((v_l.clone().method("has",vec![ds("VOICE_PASS")])).yes()&&(v_l.clone().method("has",vec![ds("TAM_AOR")])).yes()))){
return seq(vec![di(1),ds("tarz bildiren öğe ve soruda ekli ettirgen okuması")]);
}
if ((v_q.clone().field("p").field("chain").cmp_to("Eq",&seq(vec![seq(vec![ds("VOICE_PASS"),ds("VERB")])]).plus(v_t.clone().field("p").field("chain"))))&&(k587_root(env,vec![v_t.clone()]).cmp_to("In",&({let mut buf=Vec::new();for item in ds("ıiuü").iter(){let v_v=item;buf.push(k587_root(env,vec![v_q.clone()]).plus(v_v.clone()).plus(ds("n")));}unique(buf)})))&&(v_t.clone().method("has",vec![ds("CONV_KEN")])).yes()&&(v_t.clone().method("has",vec![ds("POLARITY_NEG")])).yes()&&(v_l.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(k587_root(env,vec![v_s.clone()]).cmp_to("Eq",&ds("var")))){
return seq(vec![di(1),ds("karşıt varlık ifadesinde edilgen çözümleme olasılığı")]);
}
}
if (v_kind.clone().cmp_to("Eq",&ds("pos"))){
if ((v_t.clone().field("pos").cmp_to("Eq",&v_t.clone().field("end"))&&v_t.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&!((v_t.clone().field("tags")).yes())&&!((v_q.clone().field("tags")).yes())){
if ((v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(k587_root(env,vec![v_r.clone()]).cmp_to("Eq",&ds("ol")))&&(v_r.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_s.clone().field("nominal")).yes()&&(v_u.clone().method("has",vec![ds("CONV_ARAK")])).yes()){
return seq(vec![di(1),ds("tamlayan ile iyelikli olma yapısı arasında ad yüklemi olasılığı")]);
}
if ((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(k587_root(env,vec![v_t.clone()]).cmp_to("Eq",&ds("yok")))&&(k587_root(env,vec![v_r.clone()]).cmp_to("Eq",&ds("say")))&&(v_r.clone().field("finite")).yes()&&(!((v_s.clone().field("raw")).yes())||(v_s.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("?"),ds("!"),ds("…"),ds(","),ds(";"),ds(":")]))))){
return seq(vec![di(1),ds("belirtmeli nesne ve yok saymak kalıbı")]);
}
}
if ((v_t.clone().field("pos").cmp_to("Eq",&v_t.clone().field("end"))&&v_t.clone().field("end").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("CASE_INS")])))&&(v_q.clone().field("p").field("chain").cmp_to("Eq",&seq(vec![seq(vec![ds("ZERO_NOUN"),ds("NOUN")])]).plus(v_t.clone().field("p").field("chain"))))&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_s.clone().method("has",vec![ds("CASE_LOC")])).yes()){
return seq(vec![di(1),ds("araç ekli çoğul ad öbeğinde adlaşmış sıfat olasılığı")]);
}
}
if ((v_kind.clone().cmp_to("Eq",&ds("suffix")))&&(v_t.clone().field("end").cmp_to("Eq",&ds("NOUN")))){
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_t.clone().field("tags").cut(di(-di(3).num()),D::Nil).cmp_to("Eq",&seq(vec![ds("VN_MA"),ds("NUMBER_PL"),ds("POSS_3_SING")])))&&(v_q.clone().field("p").field("chain").cmp_to("Eq",&v_t.clone().field("p").field("chain").cut(D::Nil,di(-di(1).num())).plus(seq(vec![seq(vec![ds("POSS_3_PLUR"),ds("-")])]))))&&(k592_coordinated(env,vec![v_left.clone()])).yes()){
return seq(vec![di(2),ds("sıralı özel ad tamlayanı ve eylem adında çoğul sahip")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_PLUR")])))&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(db(({let mut found=false;'search:loop{for item in v_left.clone().cut(di(1),di(5)).iter(){let v_w=item;if (v_w.clone().field("form").method("startswith",vec![ds("birbir")])).yes()==true{found=true;break 'search;}}break;}found}))).yes()&&((v_r.clone().field("finite")).yes()||(v_r.clone().method("has",vec![ds("NUMBER_PL")])).yes())&&(!((v_s.clone().field("raw")).yes())||(v_s.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("?"),ds("!"),ds("…"),ds(","),ds(";"),ds(":")]))))){
return seq(vec![di(1),ds("işteş zamir ve cümle sonundaki başta dağıtımlı iyelik olasılığı")]);
}
}
return seq(vec![di(0),ds("ayırıcı kanıt yok")]);
D::Nil }

// k592 L10
#[inline(never)]
pub(super) fn k592_group(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
if (k587_root(env,vec![v_t.clone()]).cmp_to("NotEq",&k587_root(env,vec![v_q.clone()]))){
return ds("root");
}
if (seq(vec![v_t.clone().field("pos"),v_t.clone().field("end")]).cmp_to("NotEq",&seq(vec![v_q.clone().field("pos"),v_q.clone().field("end")]))){
return ds("pos");
}
return ds("suffix");
D::Nil }

// k593 L33
#[inline(never)]
pub(super) fn k593_compare(env:&Frame,args:Vec<D>)->D {
assert!((6..=6).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_before=args[4].clone();
let mut v_after=args[5].clone();
let mut v_agent=D::Nil;
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_n=D::Nil;
let mut v_parallel=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_same=D::Nil;
let mut v_u=D::Nil;

{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_l=parts[0].clone();v_m=parts[1].clone();v_n=parts[2].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
{let tmp=db((k587_root(env,vec![v_t.clone()]).cmp_to("Eq",&k587_root(env,vec![v_q.clone()]))));v_same=tmp.clone();}
if (v_t.clone().field("key").cmp_to("Eq",&v_q.clone().field("key"))){
return seq(vec![di(0),ds("taban"),ds("önceki seçim")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&v_t.clone().field("end"))&&v_t.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&!((v_t.clone().field("tags")).yes())&&(v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))){
if ((v_same.clone()).yes()&&!((v_q.clone().field("tags")).yes())&&(v_t.clone().field("raw").method("istitle",vec![])).yes()&&(v_r.clone().field("raw").method("istitle",vec![])).yes()&&(v_r.clone().field("nominal")).yes()&&!((v_r.clone().field("tags")).yes())&&(k593_quoted(env,vec![v_left.clone(),v_right.clone().cut(di(1),D::Nil)])).yes()){
return seq(vec![di(1),ds("başlık"),ds("tırnaklı iki sözcüklü başlıktaki ad okuması, sıfat görevi de mümkün")]);
}
if ((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING")])))&&(k587_root(env,vec![v_t.clone()]).cmp_to("Eq",&k587_root(env,vec![v_q.clone()]).plus(ds("si"))))&&(k593_temporal_head(env,vec![v_r.clone()])).yes()&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(2),D::Nil).iter(){let v_x=item;if (v_x.clone().field("finite")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(2),ds("zaman"),ds("zaman adından önce kök ve iyelik çözümlemesi, ardından zarf ve yüklem")]);
}
}
if ((v_t.clone().field("pos").cmp_to("Eq",&v_t.clone().field("end"))&&v_t.clone().field("end").cmp_to("Eq",&ds("ADV")))&&!((v_t.clone().field("tags")).yes())&&(v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_ABL")])))&&(k587_root(env,vec![v_t.clone()]).cmp_to("In",&unique(vec![k587_root(env,vec![v_q.clone()]).plus(ds("dan")),k587_root(env,vec![v_q.clone()]).plus(ds("den")),k587_root(env,vec![v_q.clone()]).plus(ds("tan")),k587_root(env,vec![v_q.clone()]).plus(ds("ten"))])))&&(k587_root(env,vec![v_q.clone()]).cmp_to("In",&unique(vec![ds("önce"),ds("sonra"),ds("erken"),ds("geç"),ds("evvel")])))&&(v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&((v_r.clone().field("finite")).yes()||(!((v_r.clone().field("key")).yes())&&(v_r.clone().field("form").method("endswith",vec![seq(vec![ds("mistim"),ds("mıştım"),ds("miştim"),ds("mustum"),ds("muştum")])])).yes()))){
return seq(vec![di(1),ds("zaman"),ds("nesne ile yüklem arasında zaman bildiren ayrılma biçimi")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_q.clone().method("has",vec![ds("TAM_OPT")])).yes()&&(v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(k587_root(env,vec![v_l.clone()]).cmp_to("Eq",&ds("göz")))&&(v_r.clone().method("has",vec![ds("VN_IS")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()){
return seq(vec![di(0),ds("eksilti"),ds("yönelme tümleci yok, olası eksik ikilemeden bağımsız istek kipi çıkarılamaz")]);
}
if !(((v_same.clone()).yes()&&(v_t.clone().field("pos").cmp_to("Eq",&v_q.clone().field("pos"))))){
return seq(vec![di(0),ds(""),ds("")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("PART_FUT")])))&&(v_t.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("finite")).yes()&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("TAM_FUT"),ds("AGR_3_SING")])))&&(v_m.clone().field("form").cmp_to("In",&unique(vec![ds("nasıl"),ds("niçin"),ds("neden"),ds("nereden")])))&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_n.clone().field("nominal")).yes()&&(v_r.clone().method("has",vec![ds("CONV_MADAN"),ds("VN_MA")])).yes()&&((v_r.clone().method("has",vec![ds("CASE_ABL")])).yes()||(v_r.clone().method("has",vec![ds("CONV_MADAN")])).yes())&&(v_s.clone().field("finite")).yes()&&(v_s.clone().method("has",vec![ds("POLARITY_NEG")])).yes()){
return seq(vec![di(-di(1).num()),ds("çekimli gelecek"),ds("soru zarfı ve olumsuz üst yüklem arasında çekimli gelecek zaman")]);
}
if ((v_t.clone().field("end").cmp_to("NotEq",&v_q.clone().field("end")))||(v_t.clone().field("end").cmp_to("NotEq",&ds("NOUN")))){
return seq(vec![di(0),ds(""),ds("")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_t.clone().field("tags").cut(di(-di(4).num()),D::Nil).cmp_to("Eq",&seq(vec![ds("PART_DIK"),ds("NUMBER_PL"),ds("POSS_3_PLUR"),ds("CASE_ACC")])))&&(v_q.clone().field("tags").cmp_to("Eq",&v_t.clone().field("tags").cut(D::Nil,di(-di(2).num())).plus(seq(vec![ds("POSS_3_SING"),ds("CASE_ACC")]))))&&(v_r.clone().field("raw").cmp_to("Eq",&ds(",")))){
{let tmp=db(({let mut found=false;'search:loop{for item in builtin("zip",vec![v_after.clone(),v_after.clone().cut(di(1),D::Nil)]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_w=parts[0].clone();let v_z=parts[1].clone();if ((v_w.clone().field("tags").cut(di(-di(4).num()),D::Nil).cmp_to("Eq",&seq(vec![ds("PART_DIK"),ds("NUMBER_PL"),ds("POSS_3_PLUR"),ds("CASE_ACC")])))&&(v_z.clone().field("finite")).yes()&&(v_z.clone().method("has",vec![ds("AGR_3_PLUR")])).yes())==true{found=true;break 'search;}}break;}found}));v_parallel=tmp.clone();}
if (v_parallel.clone()).yes(){
return seq(vec![di(0),ds("paralel"),ds("virgülden sonraki paralel adlaşma ve çoğul yüklem tekil sahip değişimini desteklemiyor")]);
}
return seq(vec![di(0),ds("iyelik"),ds("aktaranın sayısı tek başına yan cümledeki kişi ve sayıyı belirlemiyor")]);
}
if (v_t.clone().field("pos").cmp_to("NotEq",&ds("NOUN"))){
return seq(vec![di(0),ds(""),ds("")]);
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("CASE_ACC")])))&&(v_l.clone().method("has",vec![ds("PART_AN")])).yes()&&(v_r.clone().method("has",vec![ds("PART_DIK")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING"),ds("POSS_3_PLUR")])).yes()&&(v_s.clone().field("finite")).yes()){
return seq(vec![di(-di(1).num()),ds("belirtme"),ds("niteleyiciden sonra iç nesne, iyelikli yan cümle ve ayrı üst yüklem")]);
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING"),ds("CASE_DAT")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_2_SING"),ds("CASE_DAT")])))&&(v_r.clone().field("raw").cmp_to("In",&unique(vec![ds("'"),ds("\""),ds("“"),ds("”"),ds("‘"),ds("’"),ds("«"),ds("»")])))){
return seq(vec![di(0),ds("kişi"),ds("alıntı sonu, ikinci kişi için açık tamlayan kanıtı aranmalı")]);
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_GEN")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_PLUR"),ds("CASE_GEN")])))){
{let tmp=db(({let mut found=false;'search:loop{for item in v_left.clone().cut(di(1),di(7)).iter(){let v_w=item;if ((k587_root(env,vec![v_w.clone()]).cmp_to("Eq",&k587_root(env,vec![v_t.clone()])))&&(v_w.clone().method("has",vec![ds("N_AGENT")])).yes()&&(v_w.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_w.clone().method("has",vec![ds("CASE_LOC"),ds("CASE_GEN")])).yes())==true{found=true;break 'search;}}break;}found}));v_agent=tmp.clone();}
if ((v_agent.clone()).yes()&&(v_l.clone().method("has",vec![ds("TAM_COND")])).yes()&&((v_r.clone().method("has",vec![ds("CASE_ACC")])).yes()||(v_r.clone().field("form").method("endswith",vec![seq(vec![ds("ını"),ds("ini"),ds("unu"),ds("ünü")])])).yes())&&(v_s.clone().field("nominal")).yes()&&((v_u.clone().method("has",vec![ds("VN_MA")])).yes()||(v_u.clone().field("form").method("endswith",vec![seq(vec![ds("mesi"),ds("ması")])])).yes())){
return seq(vec![di(1),ds("ortak kök"),ds("aynı kökten çoğul kişi adı ve onu izleyen iyelik zinciri")]);
}
if ((v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().field("raw").cmp_to("Eq",&ds(",")))&&(v_before.clone()).yes()&&(v_before.clone().at(di(0)).field("nominal")).yes()&&!((v_before.clone().at(di(0)).field("tags")).yes())&&(k587_root(env,vec![v_l.clone()]).cmp_to("NotEq",&k587_root(env,vec![v_before.clone().at(di(0))])))&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_s.clone().field("end").cmp_to("Eq",&ds("ADJ")))){
return seq(vec![di(1),ds("sıralama"),ds("virgülle sıralı iki ad ve iyelikli yönelme başı, ortak sahip yorumu")]);
}
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_PLUR")])))){
if ((v_l.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_m.clone().field("form").cmp_to("Eq",&ds("gibi")))&&(v_n.clone().field("nominal")).yes()&&(builtin("len",vec![v_left.clone()]).cmp_to("GtE",&di(5)))&&(v_left.clone().at(di(3)).field("form").cmp_to("Eq",&ds("ve")))&&(v_left.clone().at(di(4)).field("nominal")).yes()&&(v_r.clone().field("raw").cmp_to("In",&unique(vec![ds(";"),ds(",")])))){
return seq(vec![di(1),ds("örnekleme"),ds("gibi öncesinde birden çok ad ve sonrasında eylem adlı tamlama")]);
}
if ((v_l.clone().field("form").cmp_to("Eq",&ds("ve")))&&(v_m.clone().field("nominal")).yes()&&(v_n.clone().field("nominal")).yes()){
return seq(vec![di(0),ds("eş görev"),ds("eş görevli başlar tek başına çoğul sahip kanıtı sağlamıyor")]);
}
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_INS")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_PLUR"),ds("CASE_INS")])))&&(v_l.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_l.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_m.clone().field("nominal")).yes()){
return seq(vec![di(0),ds("iç içe öbek"),ds("iç tamlamadaki ad çoğulu ile dış tamlamanın sahibi ayrı tutuldu")]);
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_DAT")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_PLUR"),ds("CASE_DAT")])))&&(v_l.clone().field("raw").cmp_to("In",&unique(vec![ds("#"),ds("*")])))&&(v_r.clone().method("starts",vec![ds("CONV_")])).yes()){
return seq(vec![di(0),ds("işaret dizisi"),ds("işaret dizisindeki çokluk sahibin sayısını göstermiyor")]);
}
return seq(vec![di(0),ds(""),ds("")]);
D::Nil }

// k594 L28
#[inline(never)]
pub(super) fn k594_evidence_for(env:&Frame,args:Vec<D>)->D {
assert!((3..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_left=args[1].clone();
let mut v_right=args[2].clone();
let mut v_after=args.get(3).cloned().unwrap_or_else(|| seq(vec![]));
let mut v_clause=D::Nil;
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_n=D::Nil;
let mut v_person=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;

{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_l=parts[0].clone();v_m=parts[1].clone();v_n=parts[2].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_r=parts[0].clone();v_s=parts[1].clone();}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADP")))&&(v_t.clone().field("form").cmp_to("Eq",&ds("göre")))){
if ((v_l.clone().method("has",vec![ds("CASE_DAT")])).yes()&&((v_l.clone().field("nominal")).yes()||(v_l.clone().field("end").cmp_to("Eq",&ds("PRON"))))){
return seq(vec![di(2),ds("ilgeç"),ds("yönelme tümleci ilgeci destekliyor")]);
}
if ((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_r.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("!")])))&&(db(({let mut found=false;'search:loop{for item in v_left.clone().cut(di(1),D::Nil).iter(){let v_x=item;if !((v_x.clone().field("key")).yes()){continue;}if (v_x.clone().field("form").cmp_to("In",&unique(vec![ds("dilerim"),ds("inşallah"),ds("keşke")])))==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("istek"),ds("dilek ifadesi, belirtili nesne ve cümle sonu")]);
}
if ((k587_root(env,vec![v_l.clone()]).cmp_to("Eq",&ds("göz")))&&(v_r.clone().method("has",vec![ds("VN_IS")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()){
return seq(vec![di(0),ds("eksilti"),ds("olası eksik ikileme, yönelme tümleci ve bağımsız dilek kanıtı yok")]);
}
return seq(vec![di(0),ds(""),ds("")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("PART_FUT")])))&&(v_t.clone().field("end").cmp_to("Eq",&ds("ADJ")))){
if ((v_m.clone().field("form").cmp_to("In",&unique(vec![ds("nasıl"),ds("niçin"),ds("neden"),ds("nereden")])))&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_n.clone().field("nominal")).yes()&&((v_r.clone().method("has",vec![ds("CONV_MADAN")])).yes()||((v_r.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_ABL")])).yes()))&&(v_s.clone().field("finite")).yes()&&(v_s.clone().method("has",vec![ds("POLARITY_NEG")])).yes()){
return seq(vec![di(-di(1).num()),ds("çekimli gelecek"),ds("soru zarfı ve olumsuz üst yüklem arasında çekimli gelecek olasılığı")]);
}
if ((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_r.clone().field("nominal")).yes()&&!((v_r.clone().field("tags")).yes())&&(v_s.clone().field("finite")).yes()){
return seq(vec![di(2),ds("sıfat-fiil"),ds("açık ad başı ve ayrı çekimli yüklem")]);
}
if ((v_l.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_m.clone().field("form").cmp_to("Eq",&ds("kim")))&&(v_r.clone().field("raw").cmp_to("Eq",&ds("?")))){
return seq(vec![di(-di(1).num()),ds("çekimli gelecek"),ds("soru zamiri ve nesne ardından gelecek zaman yüklemi")]);
}
return seq(vec![di(0),ds(""),ds("")]);
}
{let tmp=({let lhs=db((v_t.clone().field("pos").cmp_to("Eq",&ds("VERB"))));if !lhs.yes(){lhs}else{({let lhs=db((v_t.clone().field("end").cmp_to("Eq",&ds("NOUN"))));if !lhs.yes(){lhs}else{db((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("PART_DIK"),ds("NUMBER_PL"),ds("POSS_3_PLUR"),ds("CASE_ACC")]))))}})}});v_clause=tmp.clone();}
if !(((v_clause.clone()).yes()||((v_t.clone().field("pos").cmp_to("Eq",&v_t.clone().field("end"))&&v_t.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_t.clone().field("tags").cmp_to("In",&unique(vec![seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_INS")]),seq(vec![ds("POSS_3_SING"),ds("CASE_DAT")]),seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_DAT")]),seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING")])])))))){
return seq(vec![di(0),ds(""),ds("")]);
}
{let tmp=k594_owner(env,vec![v_l.clone()]);v_person=tmp.clone();}
if (v_person.clone()).yes(){
if ((v_m.clone().field("form").cmp_to("In",&unique(vec![ds("ve"),ds("veya"),ds("ile")])))||(v_m.clone().method("has",vec![ds("CASE_GEN")])).yes()){
return seq(vec![di(0),ds("zincir"),ds("birden çok tamlayan olasılığı")]);
}
return seq(vec![di(2),v_person.clone(),ds("hemen soldaki tamlayanın kişi ve sayı bilgisi")]);
}
if (v_clause.clone()).yes(){
if ((v_r.clone().field("raw").cmp_to("Eq",&ds(",")))&&(db(({let mut found=false;'search:loop{for item in builtin("zip",vec![v_after.clone(),v_after.clone().cut(di(1),D::Nil)]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_w=parts[0].clone();let v_z=parts[1].clone();if ((v_w.clone().field("tags").cmp_to("Eq",&seq(vec![ds("PART_DIK"),ds("NUMBER_PL"),ds("POSS_3_PLUR"),ds("CASE_ACC")])))&&(v_z.clone().field("finite")).yes()&&(v_z.clone().method("has",vec![ds("AGR_3_PLUR")])).yes())==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(0),ds("paralel"),ds("paralel yan cümle ve çoğul yüklem, örtük öznenin tekilliği belirsiz")]);
}
return seq(vec![di(0),ds("yan cümle"),ds("aktaran kişinin sayısı, yan cümlenin öznesini belirlemiyor")]);
}
if (v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING")]))){
if ((v_l.clone().method("has",vec![ds("PART_AN")])).yes()&&(v_r.clone().method("has",vec![ds("PART_DIK")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING"),ds("POSS_3_PLUR")])).yes()&&(v_s.clone().field("finite")).yes()){
return seq(vec![di(-di(1).num()),ds("CASE_ACC"),ds("niteleyici ve adlaşmış yüklem arasında iç nesne olasılığı")]);
}
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_l.clone().field("form").cmp_to("In",&unique(vec![ds("bu"),ds("şu")])))&&(v_r.clone().field("finite")).yes()&&(v_r.clone().method("starts",vec![ds("AGR_1_")])).yes()){
return seq(vec![di(-di(1).num()),ds("CASE_ACC"),ds("gösterme belirleyicisi ve birinci kişi yüklemi önünde nesne olasılığı")]);
}
if ((v_l.clone().field("form").cmp_to("Eq",&ds("ve")))&&(v_m.clone().field("nominal")).yes()&&(v_n.clone().field("nominal")).yes()&&!((v_m.clone().field("tags")).yes())&&!((v_n.clone().field("tags")).yes())){
if ((v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(1),D::Nil).iter(){let v_w=item;if (v_w.clone().field("nominal")).yes()==true{found=true;break 'search;}}break;}found}))).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(1),D::Nil).iter(){let v_w=item;if (v_w.clone().field("finite")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("POSS_3_PLUR"),ds("risk sınaması, ortak tamlayanlı eş görevli iki baştan çoğul sahip çıkarımı")]);
}
return seq(vec![di(0),ds("eş görev"),ds("eş görevli başların sayısı sahip sayısını göstermiyor")]);
}
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_INS")])))&&(v_l.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING")])))&&(v_m.clone().field("nominal")).yes()&&!((v_m.clone().field("tags")).yes())){
if ((v_n.clone().field("form").cmp_to("Eq",&ds("ve")))&&(builtin("len",vec![v_left.clone()]).cmp_to("Gt",&di(3)))&&(v_left.clone().at(di(3)).field("nominal")).yes()&&(v_left.clone().at(di(3)).method("has",vec![ds("NUMBER_PL")])).yes()){
return seq(vec![di(1),ds("POSS_3_PLUR"),ds("risk sınaması, eş görevli çoğul öbeklerden dış başa çoğul sahip aktarımı")]);
}
return seq(vec![di(0),ds("iç öbek"),ds("iç baştaki çoğul tek başına dış sahibi belirlemiyor")]);
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING"),ds("CASE_DAT")])))&&(v_r.clone().field("raw").cmp_to("In",&unique(vec![ds("'"),ds("\""),ds("“"),ds("”"),ds("‘"),ds("’"),ds("«"),ds("»")])))){
return seq(vec![di(0),ds("alıntı"),ds("alıntı sonunda ikinci kişi için açık tamlayan yok")]);
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_DAT")])))&&(v_l.clone().field("raw").cmp_to("In",&unique(vec![ds("#"),ds("*")])))&&(v_r.clone().method("starts",vec![ds("CONV_")])).yes()){
return seq(vec![di(0),ds("işaret"),ds("tuş dizisindeki işaretler sahibin sayısını göstermiyor")]);
}
return seq(vec![di(0),ds(""),ds("")]);
D::Nil }

// k594 L111
#[inline(never)]
pub(super) fn k594_compare(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_signal=args[2].clone();
let mut v_role=D::Nil;
let mut v_score=D::Nil;
let mut v_why=D::Nil;
{let tmp=v_signal.clone();let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_score=parts[0].clone();v_role=parts[1].clone();v_why=parts[2].clone();}
if (!((v_role.clone()).yes())||(v_t.clone().field("key").cmp_to("Eq",&v_q.clone().field("key")))){
return seq(vec![di(0),ds(""),ds("")]);
}
if (v_score.clone().cmp_to("Eq",&di(0))){
return (if ((v_q.clone().field("pos").cmp_to("Eq",&v_t.clone().field("pos")))||(v_role.clone().cmp_to("Eq",&ds("eksilti")))){v_signal.clone()}else{seq(vec![di(0),ds(""),ds("")])});
}
if (k594_compatible(env,vec![v_t.clone(),v_q.clone(),v_role.clone()])).yes(){
if ((v_score.clone().cmp_to("Eq",&di(1)))&&(v_role.clone().cmp_to("Eq",&ds("POSS_3_PLUR")))&&(v_t.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&!((v_q.clone().method("has",vec![ds("NUMBER_PL")])).yes())){
return seq(vec![di(0),v_role.clone(),ds("zayıf ipucuyla adın çokluğu da değiştirilemez")]);
}
return v_signal.clone();
}
if (k594_compatible(env,vec![v_t.clone(),v_t.clone(),v_role.clone()])).yes(){
return seq(vec![di(0),v_role.clone(),v_why.clone()]);
}
return seq(vec![di(0),ds(""),ds("")]);
D::Nil }

// k595 L98
#[inline(never)]
pub(super) fn k595_decide(env:&Frame,args:Vec<D>)->D {
assert!((8..=10).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_ids=args[1].clone();
let mut v_paths=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_sl=args[5].clone();
let mut v_sr=args[6].clone();
let mut v_lock=args[7].clone();
let mut v_before=args.get(8).cloned().unwrap_or_else(|| seq(vec![]));
let mut v_after=args.get(9).cloned().unwrap_or_else(|| seq(vec![]));
let mut v_arm=D::Nil;
let mut v_bucket=D::Nil;
let mut v_evidence=D::Nil;
let mut v_hint=D::Nil;
let mut v_holds=D::Nil;
let mut v_k=D::Nil;
let mut v_kind=D::Nil;
let mut v_local=D::Nil;
let mut v_main=D::Nil;
let mut v_options=D::Nil;
let mut v_q=D::Nil;
let mut v_review=D::Nil;
let mut v_score=D::Nil;
let mut v_soft=D::Nil;
let mut v_v=D::Nil;
let mut v_votes=D::Nil;
let mut v_why=D::Nil;
let mut v_wide=D::Nil;

{let tmp=dict(vec![]);v_evidence=tmp.clone();}
{let tmp=k595_evidence_for(env,vec![v_t.clone(),v_left.clone(),v_right.clone(),v_after.clone()]);v_main=tmp.clone();}
{let tmp=(if ((v_sl.clone().cmp_to("NotEq",&v_left.clone()))||(v_sr.clone().cmp_to("NotEq",&v_right.clone()))){k595_evidence_for(env,vec![v_t.clone(),v_sl.clone(),v_sr.clone(),v_after.clone()])}else{v_main.clone()});v_wide=tmp.clone();}
for row in v_paths.clone().ordered("normal").iter(){v_k=row;{
if ((v_k.clone().cmp_to("Eq",&v_t.clone().field("key")))||(v_lock.clone()).yes()){
continue;
}
{let tmp=env.word(vec![v_t.clone().field("raw"),v_k.clone()],false);v_q=tmp.clone();}
{let tmp=k595_compare(env,vec![v_t.clone(),v_q.clone(),v_main.clone()]);v_local=tmp.clone();}
{let tmp=(if (v_wide.clone().cmp_to("NotEq",&v_main.clone())){k595_compare(env,vec![v_t.clone(),v_q.clone(),v_wide.clone()])}else{v_local.clone()});v_soft=tmp.clone();}
if ((v_local.clone().at(di(1))).yes()||(v_soft.clone().at(di(1))).yes()){
{let tmp=seq(vec![v_local.clone(),v_soft.clone()]);v_evidence.clone().put(v_k.clone(),tmp.clone());}
}
}}
{let tmp=dict(vec![]);v_votes=tmp.clone();}
for row in seq(vec![ds("dar"),ds("genis")]).iter(){v_arm=row;{
{let tmp=dict(vec![(ds("arms"),seq(vec![])),(ds("key"),v_t.clone().field("key")),(ds("alt"),ds("")),(ds("ids"),seq(vec![])),(ds("strength"),di(0)),(ds("mode"),ds("erteleme")),(ds("family"),ds("")),(ds("reason"),ds("ayırıcı kanıt yok")),(ds("hint"),db(false))]);v_v=tmp.clone();}
{let tmp=v_v.clone();v_votes.clone().put(v_arm.clone(),tmp.clone());}
if (v_lock.clone()).yes(){
v_v.clone().extend_by(vec![(ds("mode"),ds("koruma")),(ds("reason"),v_lock.clone())]);
continue;
}
{let tmp=seq(vec![seq(vec![]),seq(vec![]),seq(vec![])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_options=parts[0].clone();v_review=parts[1].clone();v_holds=parts[2].clone();}
for row in v_evidence.clone().method("items",vec![]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_k=parts[0].clone();let parts_1=parts[1].clone().iter();assert_eq!(parts_1.len(),2);v_local=parts_1[0].clone();v_soft=parts_1[1].clone();{
{let tmp=({let lhs=db((v_arm.clone().cmp_to("Eq",&ds("genis"))));if !lhs.yes(){lhs}else{({let lhs=db(!((v_local.clone().at(di(1))).yes()));if !lhs.yes(){lhs}else{builtin("bool",vec![v_soft.clone().at(di(1))])}})}});v_hint=tmp.clone();}
{let tmp=(if (v_hint.clone()).yes(){v_soft.clone()}else{v_local.clone()});let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_score=parts[0].clone();v_kind=parts[1].clone();v_why=parts[2].clone();}
if (v_kind.clone()).yes(){
{let tmp=(if (v_score.clone().cmp_to("Gt",&di(0))){v_options.clone()}else{(if (v_score.clone().cmp_to("Eq",&di(-di(1).num()))){v_review.clone()}else{v_holds.clone()})});v_bucket=tmp.clone();}
v_bucket.clone().method("append",vec![seq(vec![v_k.clone(),v_score.clone(),v_kind.clone(),v_why.clone(),v_hint.clone()])]);
}
}}
if (v_review.clone()).yes(){
v_v.clone().extend_by(vec![(ds("mode"),ds("inceleme")),(ds("family"),v_review.clone().at(di(0)).at(di(2))),(ds("reason"),v_review.clone().at(di(0)).at(di(3))),(ds("hint"),v_review.clone().at(di(0)).at(di(4)))]);
}else{
if (builtin("len",vec![v_options.clone()]).cmp_to("Gt",&di(1))){
v_v.clone().extend_by(vec![(ds("mode"),ds("rakip")),(ds("family"),v_options.clone().at(di(0)).at(di(2))),(ds("reason"),v_options.clone().at(di(0)).at(di(3)).plus(ds(", birden çok uyumlu aday")))]);
}else{
if (v_options.clone()).yes(){
{let tmp=v_options.clone().at(di(0));let parts=tmp.clone().iter();assert_eq!(parts.len(),5);v_k=parts[0].clone();v_score=parts[1].clone();v_kind=parts[2].clone();v_why=parts[3].clone();v_hint=parts[4].clone();}
v_v.clone().extend_by(vec![(ds("alt"),v_k.clone()),(ds("strength"),v_score.clone()),(ds("family"),v_kind.clone()),(ds("reason"),v_why.clone()),(ds("hint"),v_hint.clone())]);
if ((v_arm.clone().cmp_to("Eq",&ds("dar")))&&(v_score.clone().cmp_to("Lt",&di(2)))){
v_v.clone().extend_by(vec![(ds("mode"),ds("zayıf"))]);
}else{
if (!((v_ids.clone()).yes())||(v_ids.clone().cmp_to("NotIn",&v_paths.clone().method("get",vec![v_t.clone().field("key"),seq(vec![])])))||(builtin("len",vec![v_paths.clone().at(v_k.clone())]).cmp_to("NotEq",&di(1)))||!((v_paths.clone().at(v_k.clone()).at(di(0))).yes())){
v_v.clone().extend_by(vec![(ds("mode"),ds("belirsiz yol"))]);
}else{
if !((k595_admitted(env,vec![v_t.clone(),v_ids.clone(),v_paths.clone(),v_arm.clone(),v_v.clone()])).yes()){
v_v.clone().extend_by(vec![(ds("mode"),ds("ortak dizi"))]);
}else{
v_v.clone().extend_by(vec![(ds("arms"),seq(vec![v_arm.clone()])),(ds("mode"),ds("öneri")),(ds("ids"),v_paths.clone().at(v_k.clone()).at(di(0)))]);
if (k595_paired(env,vec![v_k.clone(),v_paths.clone()])).yes(){
v_v.clone().put(ds("reason"),v_v.clone().at(ds("reason")).plus(ds(", iki adlaşma yolunda da yalnız iyelik değişti")));
}
}
}
}
}else{
if (v_holds.clone()).yes(){
v_v.clone().extend_by(vec![(ds("family"),v_holds.clone().at(di(0)).at(di(2))),(ds("reason"),v_holds.clone().at(di(0)).at(di(3))),(ds("hint"),v_holds.clone().at(di(0)).at(di(4)))]);
}
}
}
}
}}
return seq(vec![v_votes.clone(),v_evidence.clone()]);
D::Nil }

// k596 L9
#[inline(never)]
pub(super) fn k596_link(env:&Frame,args:Vec<D>)->D {
assert!((5..=5).contains(&args.len()));
let mut v_arm=args[0].clone();
let mut v_t=args[1].clone();
let mut v_v=args[2].clone();
let mut v_left=args[3].clone();
let mut v_right=args[4].clone();
let mut v_l=D::Nil;
let mut v_r=D::Nil;

{let tmp=(if (v_left.clone()).yes(){v_left.clone().at(di(0))}else{env.word(vec![],false)});v_l=tmp.clone();}
{let tmp=(if (v_right.clone()).yes(){v_right.clone().at(di(0))}else{env.word(vec![],false)});v_r=tmp.clone();}
if ((v_v.clone().at(ds("hint"))).yes()||!((v_l.clone().field("key")).yes())||(k594_owner(env,vec![v_l.clone()]).cmp_to("NotEq",&v_v.clone().at(ds("family"))))||(v_v.clone().at(ds("strength")).cmp_to("NotEq",&di(2)))){
return seq(vec![db(false),ds("tamlayan"),ds("doğrudan kabul edilmiş ilgi ekli tamlayan yok")]);
}
if (!((v_r.clone().field("finite")).yes())||(v_r.clone().method("starts",vec![ds("COP_")])).yes()){
return seq(vec![db(false),ds("yüklem"),ds("hemen sağda kabul edilmiş çekimli fiil yok")]);
}
if (v_r.clone().method("starts",vec![ds("PART_"),ds("CONV_"),ds("VN_")])).yes(){
return seq(vec![db(false),ds("fiilimsi"),ds("sağ komşuda ek bir fiilimsi katmanı var")]);
}
if (!((v_t.clone().method("has",vec![ds("CASE_ACC"),ds("CASE_DAT"),ds("CASE_INS")])).yes())&&!((v_r.clone().method("starts",vec![ds("AGR_3_")])).yes())){
return seq(vec![db(false),ds("kişi"),ds("yalın başla üçüncü kişi yüklem uyumu yok")]);
}
if ((v_arm.clone().cmp_to("Eq",&ds("dar")))&&(v_l.clone().field("pos").cmp_to("NotEq",&ds("PRON")))){
return seq(vec![db(false),ds("ad"),ds("dar kol zamir tamlayan arar")]);
}
return seq(vec![db(true),ds("bağ"),ds("açık tamlayan ve bitişik çekimli fiil")]);
D::Nil }

// k595 L25
#[inline(never)]
pub(super) fn k595_same_head(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_first=D::Nil;
{let tmp=k595_frame(env,vec![v_t.clone()]);v_first=tmp.clone();}
return ({let lhs=db((v_first.clone().cmp_to("IsNot",&D::Nil)));if !lhs.yes(){lhs}else{db((v_first.clone().cmp_to("Eq",&k595_frame(env,vec![v_q.clone()]))))}});
D::Nil }

// k595 L12
#[inline(never)]
pub(super) fn k595_poss(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();
let mut v_found=D::Nil;
{let tmp=({let mut buf=Vec::new();for item in v_w.clone().field("tags").iter(){let v_s=item;if !((v_s.clone().method("startswith",vec![ds("POSS_")])).yes()){continue;}buf.push(v_s.clone());}seq(buf)});v_found=tmp.clone();}
return (if (builtin("len",vec![v_found.clone()]).cmp_to("Eq",&di(1))){v_found.clone().at(di(0))}else{ds("")});
D::Nil }

// k595 L74
#[inline(never)]
pub(super) fn k595_paired_change(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_paths=args[2].clone();
let mut v_a=D::Nil;
let mut v_b=D::Nil;
if ((v_t.clone().field("pos").cmp_to("NotEq",&ds("VERB")))||!((k595_same_head(env,vec![v_t.clone(),v_q.clone()])).yes())||(k595_poss(env,vec![v_t.clone()]).cmp_to("Eq",&k595_poss(env,vec![v_q.clone()])))||(v_paths.clone().method("get",vec![v_t.clone().field("key")]).cmp_to("Eq",&v_paths.clone().method("get",vec![v_q.clone().field("key")])))){
return db(false);
}
{let tmp=seq(vec![k595_paired(env,vec![v_t.clone().field("key"),v_paths.clone()]),k595_paired(env,vec![v_q.clone().field("key"),v_paths.clone()])]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_a=parts[0].clone();v_b=parts[1].clone();}
return builtin("bool",vec![({let lhs=v_a.clone();if !lhs.yes(){lhs}else{({let lhs=v_b.clone();if !lhs.yes(){lhs}else{k595_same_head(env,vec![env.word(vec![v_t.clone().field("raw"),v_a.clone()],false),env.word(vec![v_t.clone().field("raw"),v_b.clone()],false)])}})}})]);
D::Nil }

// k597 L35
#[inline(never)]
pub(super) fn k597_rival(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_paths=args[1].clone();
let mut v_end=D::Nil;
let mut v_options=D::Nil;
let mut v_other=D::Nil;
let mut v_pos=D::Nil;
let mut v_root=D::Nil;
let mut v_tags=D::Nil;

if (!((v_t.clone().field("key")).yes())||(v_t.clone().field("key").cmp_to("NotIn",&v_paths.clone()))){
return ds("");
}
{let tmp=env.parse(v_t.clone().field("key"));let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_root=parts[0].clone();v_pos=parts[1].clone();v_tags=parts[2].clone();v_end=parts[3].clone();}
{let tmp=dict(vec![(ds("DET"),ds("PRON")),(ds("ADJ"),ds("PROPN"))]).method("get",vec![v_pos.clone()]);v_other=tmp.clone();}
if ((v_tags.clone()).yes()||!((v_other.clone()).yes())||(v_end.clone().cmp_to("NotEq",&v_pos.clone()))){
return ds("");
}
{let tmp=({let mut buf=Vec::new();for item in v_paths.clone().iter(){let v_k=item;if !((env.parse(v_k.clone()).cmp_to("Eq",&seq(vec![v_root.clone(),v_other.clone(),seq(vec![]),v_other.clone()])))){continue;}buf.push(v_k.clone());}seq(buf)});v_options=tmp.clone();}
if ((builtin("len",vec![v_options.clone()]).cmp_to("NotEq",&di(1)))||(builtin("len",vec![({let mut buf=Vec::new();for item in v_paths.clone().at(v_options.clone().at(di(0))).iter(){let v_p=item;if !((v_p.clone()).yes()){continue;}buf.push(builtin("tuple",vec![v_p.clone()]));}unique(buf)})]).cmp_to("Lt",&di(2)))){
return ds("");
}
return v_options.clone().at(di(0));
D::Nil }

// k597 L49
#[inline(never)]
pub(super) fn k597_evidence(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_left=args[1].clone();
let mut v_right=args[2].clone();
let mut v_l=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;

{let tmp=(if (v_left.clone()).yes(){v_left.clone().at(di(0))}else{env.word(vec![],true)});v_l=tmp.clone();}
{let tmp=builtin("list",vec![v_right.clone().cut(D::Nil,di(3))]).plus(seq(vec![env.word(vec![],true)]).times(di(3))).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
if (v_t.clone().field("end").cmp_to("Eq",&ds("DET"))){
if (v_r.clone().field("finite3")).yes(){
return seq(vec![di(2),ds("yüklem"),ds("bitişik üçüncü tekil çekimli fiil")]);
}
if ((v_r.clone().field("end").cmp_to("In",&seq(vec![ds("NOUN"),ds("ADV")])))&&(v_r.clone().field("tags").cut(di(-di(3).num()),D::Nil).cmp_to("Eq",&seq(vec![ds("PART_DIK"),ds("POSS_3_SING"),ds("CASE_LOC")])))&&(!((v_left.clone()).yes())||(v_l.clone().field("end").cmp_to("Eq",&ds("CONJ")))||(v_l.clone().field("raw").cmp_to("In",&unique(vec![ds(","),ds(";"),ds(":")]))))){
return seq(vec![di(1),ds("zaman"),ds("öbek başında üçüncü tekil iyelikli zaman yan cümlesi")]);
}
if ((v_r.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(db(({let mut found=false;'search:loop{for item in v_r.clone().field("keys").iter(){let v_k=item;if ((env.parse(v_k.clone()).at(di(3)).cmp_to("Eq",&ds("NOUN")))&&(env.parse(v_k.clone()).at(di(2)).cut(di(-di(1).num()),D::Nil).cmp_to("Eq",&seq(vec![ds("CASE_ACC")]))))==true{found=true;break 'search;}}break;}found}))).yes()&&(v_s.clone().field("end").cmp_to("In",&seq(vec![ds("NOUN"),ds("PRON"),ds("PROPN")])))&&(ds("CASE_DAT").cmp_to("In",&v_s.clone().field("tags")))&&(v_u.clone().field("finite3")).yes()&&(!((v_left.clone()).yes())||(v_l.clone().field("raw").cmp_to("In",&unique(vec![ds(","),ds(";"),ds(":")]))))){
return seq(vec![di(1),ds("nesne"),ds("öbek başı, belirtme adayı, yönelme ve üçüncü tekil yüklem")]);
}
if (v_r.clone().field("end").cmp_to("In",&seq(vec![ds("NOUN"),ds("PROPN"),ds("ADJ")]))){
return seq(vec![di(0),ds("ad"),ds("sağda ad öbeği olası, zamir için bağımsız kanıt yok")]);
}
return seq(vec![di(0),ds("sınır"),ds("bağlı bir yüklem bulunmadı")]);
}
if !((v_t.clone().field("raw").method("istitle",vec![])).yes()){
return seq(vec![di(0),ds("yazım"),ds("özel ad için baş harf koşulu sağlanmadı")]);
}
if ((v_r.clone().field("raw").method("istitle",vec![])).yes()&&(v_r.clone().field("end").cmp_to("Eq",&ds("PROPN")))&&(v_l.clone().field("end").cmp_to("Eq",&ds("PROPN")))&&(v_l.clone().field("raw").method("istitle",vec![])).yes()){
return seq(vec![di(2),ds("ad dizisi"),ds("iki yanda büyük harfli özel ad")]);
}
if ((v_r.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&!((v_r.clone().field("tags")).yes())&&(v_r.clone().field("raw").method("islower",vec![])).yes()&&(v_s.clone().field("raw").method("istitle",vec![])).yes()&&(v_s.clone().field("end").cmp_to("In",&seq(vec![ds("NOUN"),ds("PROPN")])))&&(ds("POSS_3_SING").cmp_to("In",&v_s.clone().field("tags")))&&(v_l.clone().field("key")).yes()&&(v_l.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(db(({let mut found=false;'search:loop{for item in v_l.clone().field("tags").iter(){let v_x=item;if (v_x.clone().method("startswith",vec![ds("PART_")])).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("terim"),ds("sıfat-fiilden sonra yalın ad ve büyük harfli iyelikli baş, özel ad yorumu tartışmalı")]);
}
if (v_r.clone().field("end").cmp_to("Eq",&ds("PRON"))){
return seq(vec![di(0),ds("niceleme"),ds("sağdaki zamirle niceleme olası, özel ad kanıtı yetersiz")]);
}
return seq(vec![di(0),ds("niteleme"),ds("baş harf tek başına özel adı doğrulamıyor")]);
D::Nil }

// k570 L17
#[inline(never)]
pub(super) fn k570_plural_keys(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_key=args[0].clone();
let mut v_keys=args[1].clone();
let mut v_p=D::Nil;
{let tmp=env.path(v_key.clone());v_p=tmp.clone();}
return builtin("tuple",vec![({let mut buf=Vec::new();for item in v_keys.clone().iter(){let v_k=item;if !(((env.path(v_k.clone()).field("pos").cmp_to("Eq",&env.path(v_k.clone()).field("end"))&&env.path(v_k.clone()).field("end").cmp_to("Eq",&ds("NOUN")))&&(env.path(v_k.clone()).field("root").cmp_to("Eq",&v_p.clone().field("root")))&&(env.path(v_k.clone()).field("chain").cut(D::Nil,di(-di(1).num())).cmp_to("Eq",&v_p.clone().field("chain").cut(D::Nil,di(-di(1).num()))))&&(env.path(v_k.clone()).field("tags").cut(di(-di(1).num()),D::Nil).cmp_to("Eq",&seq(vec![ds("POSS_3_PLUR")]))))){continue;}buf.push(v_k.clone());}seq(buf)})]);
D::Nil }

// k580 L12
#[inline(never)]
pub(super) fn k580_quoted(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_before=args[0].clone();
let mut v_after=args[1].clone();
let mut v_heads=args[2].clone();
let mut v_opening=D::Nil;
let mut v_rest=D::Nil;
let mut v_spaced=D::Nil;
let mut v_word=D::Nil;
{let tmp=ds("OPEN").method("search",vec![v_before.clone()]);v_opening=tmp.clone();}
if !((v_opening.clone()).yes()){
return db(false);
}
{let tmp=v_after.clone();v_rest=tmp.clone();}
for row in v_heads.clone().iter(){v_word=row;{
{let tmp=v_rest.clone().method("lstrip",vec![ds(" \t ")]);v_spaced=tmp.clone();}
if (!((v_word.clone().field("raw")).yes())||(v_spaced.clone().cmp_to("Eq",&v_rest.clone()))||!((v_spaced.clone().method("startswith",vec![v_word.clone().field("raw")])).yes())){
return db(false);
}
{let tmp=v_spaced.clone().cut(builtin("len",vec![v_word.clone().field("raw")]),D::Nil);v_rest=tmp.clone();}
}}
return v_rest.clone().method("lstrip",vec![ds(" \t ")]).method("startswith",vec![dict(vec![(ds("``"),ds("''")),(ds("''"),ds("''")),(ds("\""),ds("\"")),(ds("“"),ds("”")),(ds("‘"),ds("’")),(ds("«"),ds("»"))]).at(v_opening.clone().at(di(1)))]);
D::Nil }

// k585 L8
#[inline(never)]
pub(super) fn k585_same_chain(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_q=args[0].clone();
let mut v_z=args[1].clone();
let mut v_skip=args[2].clone();
return ({let lhs=db((v_z.clone().field("pos").cmp_to("Eq",&v_q.clone().field("pos"))&&v_q.clone().field("pos").cmp_to("Eq",&ds("VERB"))));if !lhs.yes(){lhs}else{({let lhs=db((v_z.clone().field("end").cmp_to("Eq",&v_q.clone().field("end"))));if !lhs.yes(){lhs}else{({let lhs=db((v_z.clone().field("p").field("root").cmp_to("NotEq",&v_q.clone().field("p").field("root"))));if !lhs.yes(){lhs}else{({let lhs=v_z.clone().method("has",vec![v_skip.clone()]);if !lhs.yes(){lhs}else{db((builtin("tuple",vec![({let mut buf=Vec::new();for item in v_z.clone().field("tags").iter(){let v_tag=item;if !((v_tag.clone().cmp_to("NotEq",&v_skip.clone()))){continue;}buf.push(v_tag.clone());}seq(buf)})]).cmp_to("Eq",&v_q.clone().field("tags"))))}})}})}})}});
D::Nil }

// k588 L6
#[inline(never)]
pub(super) fn k588_name_like(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();
return ({let lhs=db((v_w.clone().field("pos").cmp_to("Eq",&ds("PROPN"))));if lhs.yes(){lhs}else{({let lhs=v_w.clone().field("raw").method("istitle",vec![]);if lhs.yes(){lhs}else{v_w.clone().field("raw").method("isupper",vec![])}})}});
D::Nil }

// k589 L13
#[inline(never)]
pub(super) fn k589_noun(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();
return db((v_w.clone().field("pos").cmp_to("Eq",&v_w.clone().field("end"))&&v_w.clone().field("end").cmp_to("Eq",&ds("NOUN"))));
D::Nil }

// k589 L22
#[inline(never)]
pub(super) fn k589_ownership(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_n=D::Nil;
let mut v_o=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;

if (k587_root(env,vec![v_t.clone()]).cmp_to("NotEq",&k587_root(env,vec![v_q.clone()]))){
return seq(vec![di(0),ds("")]);
}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(4));let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_l=parts[0].clone();v_m=parts[1].clone();v_n=parts[2].clone();v_o=parts[3].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
if ((v_t.clone().field("tags").cut(D::Nil,di(2)).cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_PLUR")]).plus(v_t.clone().field("tags").cut(di(2),D::Nil))))){
if ((v_l.clone().method("has",vec![ds("REL_KI_ADJ")])).yes()&&(k589_named_gen(env,vec![v_m.clone()])).yes()&&(v_n.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_n.clone().field("form").cmp_to("In",&unique(vec![ds("ve"),ds("ile")])))&&(v_o.clone().field("pos").cmp_to("Eq",&ds("PROPN")))&&(v_q.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_r.clone().method("has",vec![ds("INF_MAK")])).yes()){
return seq(vec![di(2),ds("iki özel adın ortak tamlananı ve belirtmeli nesne")]);
}
if ((v_l.clone().field("part")).yes()&&(v_m.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_n.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_n.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_r.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_r.clone().field("form").cmp_to("Eq",&ds("ve")))&&(v_s.clone().field("nominal")).yes()&&(v_s.clone().method("has",vec![ds("POSS_3_SING"),ds("POSS_3_PLUR")])).yes()&&(v_u.clone().field("finite")).yes()&&(v_u.clone().method("has",vec![ds("VOICE_PASS")])).yes()){
return seq(vec![di(1),ds("çoğul tamlayan, sıfat-fiil ve edilgen yüklemden önce bağlı iki ad")]);
}
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("CASE_ACC")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_PLUR")])))&&(v_l.clone().field("form").cmp_to("Eq",&ds("ve")))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_m.clone().field("nominal")).yes()&&(v_m.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&(v_t.clone().field("raw").method("istitle",vec![])).yes()&&(v_m.clone().field("raw").method("istitle",vec![])).yes()&&(v_r.clone().field("raw").cmp_to("In",&unique(vec![ds("'"),ds("\""),ds("’"),ds("”"),ds("»")])))&&(db(({let mut found=false;'search:loop{for item in v_left.clone().cut(di(2),di(5)).iter(){let v_w=item;if (v_w.clone().field("raw").cmp_to("In",&unique(vec![ds("'"),ds("\""),ds("’"),ds("”"),ds("»")])))==true{found=true;break 'search;}}break;}found}))).yes()&&(v_s.clone().method("has",vec![ds("CASE_LOC")])).yes()){
return seq(vec![di(1),ds("alıntı başlığında çoğul ilk ad ve ona bağlı ikinci ad")]);
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("CASE_GEN")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("POSS_2_SING")])))&&(v_l.clone().field("pos").cmp_to("Eq",&ds("PART")))&&(v_m.clone().field("finite")).yes()&&(v_l.clone().field("form").cmp_to("In",&unique(vec![ds("mi"),ds("mı"),ds("mu"),ds("mü")])))&&((v_r.clone().field("raw").cmp_to("Eq",&ds("?")))||((v_s.clone().field("raw").cmp_to("Eq",&ds("?")))&&((v_r.clone().field("end").cmp_to("Eq",&ds("ADV")))||(v_r.clone().field("form").method("startswith",vec![seq(vec![ds("böyl"),ds("şöyl"),ds("öyl")])])).yes())))){
return seq(vec![di(1),ds("soru yükleminden sonra tamlananı bulunmayan ikinci kişi")]);
}
if ((v_t.clone().field("tags").cmp_to("In",&seq(vec![seq(vec![ds("POSS_3_SING")]),seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING")])])))&&(v_q.clone().field("tags").cmp_to("Eq",&v_t.clone().field("tags").cut(D::Nil,di(-di(1).num())).plus(seq(vec![ds("CASE_ACC")]))))){
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&(v_l.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(k587_root(env,vec![v_l.clone()]).cmp_to("In",&unique(vec![ds("biz"),ds("siz")])))&&(v_r.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_DAT")])).yes()&&!((v_r.clone().method("starts",vec![ds("POSS_")])).yes())){
return seq(vec![di(1),ds("kişi uyumsuzluğu ve yönelme ekli eylem adından önce nesne")]);
}
if ((v_l.clone().method("has",vec![ds("PART_DIK")])).yes()&&(v_l.clone().method("has",vec![ds("POSS_2_PLUR")])).yes()&&(v_l.clone().method("has",vec![ds("CASE_LOC")])).yes()&&((v_r.clone().method("has",vec![ds("CONV_IP")])).yes()||(!((v_r.clone().field("key")).yes())&&(v_r.clone().field("form").method("endswith",vec![seq(vec![ds("ıp"),ds("ip"),ds("up"),ds("üp")])])).yes()))&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(1),di(4)).iter(){let v_w=item;if (v_w.clone().method("has",vec![ds("CASE_ACC")])).yes()==true{found=true;break 'search;}}break;}found}))).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(2),D::Nil).iter(){let v_w=item;if ((v_w.clone().method("has",vec![ds("TAM_IMP")])).yes()&&(v_w.clone().method("has",vec![ds("AGR_2_PLUR")])).yes())==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("ikinci kişili zaman öbeği, zarf-fiil ve yönergede ikinci nesne")]);
}
if ((v_l.clone().method("has",vec![ds("PART_AN")])).yes()&&(v_r.clone().field("raw").cmp_to("In",&unique(vec![ds("-"),ds("–")])))&&!((db(({let mut found=false;'search:loop{for item in v_left.clone().iter(){let v_w=item;if (v_w.clone().method("has",vec![ds("CASE_GEN")])).yes()==true{found=true;break 'search;}}break;}found}))).yes())&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(1),di(5)).iter(){let v_w=item;if ((k589_noun(env,vec![v_w.clone()])).yes()&&!((v_w.clone().field("tags")).yes())&&(k587_root(env,vec![v_w.clone()]).cmp_to("Eq",&k587_root(env,vec![v_t.clone()]))))==true{found=true;break 'search;}}break;}found}))).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(2),D::Nil).iter(){let v_w=item;if (v_w.clone().field("raw").cmp_to("Eq",&v_r.clone().field("raw")))==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("sıfat-fiil sonrası ara sözde yinelenen yalın ad ve nesne olasılığı")]);
}
}
return seq(vec![di(0),ds("")]);
D::Nil }

// k589 L59
#[inline(never)]
pub(super) fn k589_clause(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;

{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_l=parts[0].clone();v_m=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_r=parts[0].clone();v_s=parts[1].clone();}
if ((v_t.clone().field("end").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(k587_root(env,vec![v_t.clone()]).cmp_to("Eq",&k587_root(env,vec![v_q.clone()])))&&(v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("PART_DIK"),ds("NUMBER_PL"),ds("POSS_3_PLUR"),ds("CASE_ACC")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("PART_DIK"),ds("POSS_3_PLUR"),ds("CASE_ACC")])))&&(v_l.clone().method("has",vec![ds("CASE_DAT")])).yes()&&!((v_l.clone().method("starts",vec![ds("POSS_")])).yes())&&(v_r.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_r.clone().field("form").cmp_to("In",&unique(vec![ds("ama"),ds("ancak"),ds("fakat"),ds("oysa")])))&&((v_s.clone().field("form").cmp_to("In",&unique(vec![ds("saat"),ds("gün"),ds("yıl")])))||(v_s.clone().field("pos").cmp_to("Eq",&ds("NUM"))))){
return seq(vec![di(2),ds("yönelme tümleci, karşıtlık ve yeni zaman öbeğiyle tek olay")]);
}
if ((v_t.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(k587_root(env,vec![v_t.clone()]).cmp_to("Eq",&k587_root(env,vec![v_q.clone()])))&&(v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("PART_DIK"),ds("POSS_3_PLUR")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("PART_DIK"),ds("NUMBER_PL"),ds("POSS_3_PLUR")])))&&(v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().field("form").cmp_to("Eq",&ds("da")))&&(builtin("len",vec![v_left.clone()]).cmp_to("Gt",&di(2)))&&(v_left.clone().at(di(2)).field("form").cmp_to("Eq",&ds("ya")))&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().method("has",vec![ds("PART_AN")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_left.clone().cut(di(3),D::Nil).iter(){let v_w=item;if (v_w.clone().field("key").cmp_to("Eq",&v_t.clone().field("key")))==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("ya da ile sıralanan aynı biçim ve ardından ayrı sıfat-fiil öbeği")]);
}
return seq(vec![di(0),ds("")]);
D::Nil }

// k589 L76
#[inline(never)]
pub(super) fn k589_nominal_rival(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
let mut v_u=D::Nil;
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_l=parts[0].clone();v_m=parts[1].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(3));let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_r=parts[0].clone();v_s=parts[1].clone();v_u=parts[2].clone();}
if ((k587_root(env,vec![v_t.clone()]).cmp_to("Eq",&k587_root(env,vec![v_q.clone()])))&&(v_t.clone().field("end").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))){
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(k589_noun(env,vec![v_q.clone()])).yes()&&(v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("ZERO_NOUN"),ds("POSS_3_SING")])))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING")])))){
if ((v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().method("has",vec![ds("CASE_LOC")])).yes()&&(v_r.clone().field("finite")).yes()&&(k587_root(env,vec![v_r.clone()]).cmp_to("Eq",&ds("bulun")))&&(db(({let mut found=false;'search:loop{for item in v_left.clone().cut(di(2),di(5)).iter(){let v_w=item;if ((v_w.clone().field("pos").cmp_to("Eq",&ds("NUM")))||(v_w.clone().field("raw").method("isdigit",vec![])).yes())==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(2),ds("sayılı miktar öbeği, yalın tamlayan ve varlık yüklemi")]);
}
if ((v_r.clone().method("has",vec![ds("CASE_GEN")])).yes()&&(v_s.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().method("has",vec![ds("CASE_DAT")])).yes()&&(v_u.clone().method("has",vec![ds("CONV_IP")])).yes()&&(v_l.clone().field("form").method("endswith",vec![seq(vec![ds("kaşığı"),ds("bardak"),ds("fincan"),ds("avuç"),ds("kova")])])).yes()){
return seq(vec![di(1),ds("ölçü birimi ardından miktar adı ve yönelmeli tamlama")]);
}
}
if ((k589_noun(env,vec![v_t.clone()])).yes()&&(v_q.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("ZERO_NOUN")]).plus(v_t.clone().field("tags"))))){
if ((v_t.clone().field("tags").cmp_to("In",&seq(vec![seq(vec![ds("POSS_1_PLUR"),ds("CASE_LOC")]),seq(vec![ds("POSS_1_SING"),ds("CASE_LOC")])])))&&(((v_l.clone().field("end").cmp_to("Eq",&ds("ADV")))&&(v_r.clone().field("finite")).yes()&&(k587_root(env,vec![v_r.clone()]).cmp_to("Eq",&ds("ol"))))||((v_r.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&(v_s.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_u.clone().field("nominal")).yes()&&!((v_u.clone().field("tags")).yes())))){
return seq(vec![di(1),ds("iyelik ve bulunma ekli konum bildiren adlaşmış nitelik")]);
}
if ((v_t.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_GEN")])))&&(v_l.clone().field("raw").cmp_to("In",&unique(vec![ds(";"),ds(":")])))&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(v_s.clone().field("raw").cmp_to("Eq",&ds(",")))){
return seq(vec![di(1),ds("liste başında adlaşmış tamlayan ve iyelikli baş")]);
}
}
}
if ((v_t.clone().field("pos").cmp_to("Eq",&v_t.clone().field("end"))&&v_t.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&!((v_t.clone().field("tags")).yes())&&(k589_noun(env,vec![v_q.clone()])).yes()&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_SING")])))&&(k587_root(env,vec![v_t.clone()]).cmp_to("Eq",&k587_root(env,vec![v_q.clone()]).plus(v_t.clone().field("form").cut(di(-di(1).num()),D::Nil))))&&(k587_root(env,vec![v_q.clone()]).cmp_to("In",&unique(vec![ds("benzer"),ds("eş"),ds("aynı")])))&&(v_r.clone().field("nominal")).yes()){
if ((v_l.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_l.clone().field("form").cmp_to("Eq",&ds("ve")))&&(v_m.clone().field("form").cmp_to("In",&unique(vec![ds("bu"),ds("şu"),ds("o")])))&&(v_r.clone().method("has",vec![ds("NUMBER_PL")])).yes()){
return seq(vec![di(2),ds("gösterme sözüyle sıralanmış iyelikli benzetme adı ve çoğul baş")]);
}
if ((k589_noun(env,vec![v_l.clone()])).yes()&&!((v_l.clone().field("tags")).yes())&&!((v_r.clone().field("tags")).yes())){
return seq(vec![di(1),ds("yalın iki ad arasında iyelikli benzetme")]);
}
}
if ((k589_noun(env,vec![v_t.clone()])).yes()&&!((v_t.clone().field("tags")).yes())&&(v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("ADJ")))&&!((v_q.clone().field("tags")).yes())&&(k587_root(env,vec![v_t.clone()]).cmp_to("Eq",&k587_root(env,vec![v_q.clone()])))&&(v_l.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_l.clone().method("has",vec![ds("VN_MA")])).yes()&&(v_m.clone().method("has",vec![ds("TAM_COND")])).yes()&&(v_r.clone().method("has",vec![ds("VOICE_CAUS")])).yes()&&(v_r.clone().field("finite")).yes()&&(v_s.clone().field("raw").cmp_to("In",&unique(vec![ds("."),ds("?"),ds("!"),ds("…")])))){
return seq(vec![di(1),ds("koşul ve zarf-fiilden sonra ettirgen yüklemin sonuç niteliği")]);
}
if ((k589_noun(env,vec![v_t.clone()])).yes()&&!((v_t.clone().field("tags")).yes())&&(v_q.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_q.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("VOICE_CAUS"),ds("VN_MA")])))&&(v_l.clone().field("nominal")).yes()&&!((v_l.clone().field("tags")).yes())&&(v_m.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_r.clone().field("pos").cmp_to("Eq",&ds("NOUN")))&&(v_r.clone().method("has",vec![ds("POSS_3_SING")])).yes()&&(k587_root(env,vec![v_r.clone()]).cmp_to("In",&unique(vec![ds("oyun"),ds("ders"),ds("kurs"),ds("eğitim"),ds("etkinlik")])))){
return seq(vec![di(2),ds("yalın nesne ve etkinlik adı arasında eylem adı")]);
}
return seq(vec![di(0),ds("")]);
D::Nil }

// k589 L111
#[inline(never)]
pub(super) fn k589_modifier(env:&Frame,args:Vec<D>)->D {
assert!((4..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_left=args[2].clone();
let mut v_right=args[3].clone();
let mut v_l=D::Nil;
let mut v_m=D::Nil;
let mut v_n=D::Nil;
let mut v_o=D::Nil;
let mut v_r=D::Nil;
let mut v_s=D::Nil;
if ((k587_root(env,vec![v_t.clone()]).cmp_to("NotEq",&k587_root(env,vec![v_q.clone()])))||(v_t.clone().field("tags")).yes()||(v_q.clone().field("tags")).yes()||(v_t.clone().field("end").cmp_to("NotEq",&v_t.clone().field("pos")))||(v_q.clone().field("end").cmp_to("NotEq",&v_q.clone().field("pos")))){
return seq(vec![di(0),ds("")]);
}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_left.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(4));let parts=tmp.clone().iter();assert_eq!(parts.len(),4);v_l=parts[0].clone();v_m=parts[1].clone();v_n=parts[2].clone();v_o=parts[3].clone();}
{let tmp=seq({let mut flat=Vec::new();flat.extend(v_right.clone().iter());flat.push(env.word(vec![],false));flat.push(env.word(vec![],false));flat}).cut(D::Nil,di(2));let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_r=parts[0].clone();v_s=parts[1].clone();}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_l.clone().field("form").cmp_to("Eq",&v_o.clone().field("form"))&&v_o.clone().field("form").cmp_to("Eq",&ds("daha")))&&(v_m.clone().field("pos").cmp_to("Eq",&ds("CONJ")))&&(v_m.clone().field("form").cmp_to("In",&unique(vec![ds("veya"),ds("ya"),ds("ve")])))&&(v_n.clone().field("end").cmp_to("In",&unique(vec![ds("ADJ"),ds("ADV")])))&&(v_r.clone().field("form").cmp_to("In",&unique(vec![ds("da"),ds("de")])))&&(k587_root(env,vec![v_s.clone()]).cmp_to("Eq",&ds("ol")))&&(v_s.clone().field("finite")).yes()){
return seq(vec![di(2),ds("iki paralel derece öbeği ve olasılık yüklemi")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("DET")))&&(v_t.clone().field("form").cmp_to("In",&unique(vec![ds("bütün"),ds("tüm")])))&&((v_r.clone().field("pos").cmp_to("Eq",&ds("PROPN")))||(!((v_r.clone().field("key")).yes())&&(v_r.clone().field("raw").method("istitle",vec![])).yes()&&(v_r.clone().field("form").method("endswith",vec![seq(vec![ds("a"),ds("e")])])).yes()))&&(v_s.clone().method("has",vec![ds("CASE_ACC")])).yes()&&(v_s.clone().method("starts",vec![ds("POSS_")])).yes()){
return seq(vec![di(1),ds("özel ad önünde bütünlük bildiren belirleyici")]);
}
if ((v_t.clone().field("pos").cmp_to("Eq",&ds("ADJ")))&&(v_q.clone().field("pos").cmp_to("Eq",&ds("ADV")))&&(v_l.clone().field("nominal")).yes()&&(v_l.clone().method("has",vec![ds("NUMBER_PL")])).yes()&&!((v_l.clone().method("starts",vec![ds("POSS_"),ds("CASE_")])).yes())){
if ((v_r.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_r.clone().method("has",vec![ds("PART_DIK")])).yes()&&(v_r.clone().method("has",vec![ds("CASE_ABL")])).yes()&&(v_r.clone().method("has",vec![ds("POSS_3_SING"),ds("POSS_3_PLUR")])).yes()){
return seq(vec![di(2),ds("çoğul özne ve nedensel yan cümle arasında fiil nitelemesi")]);
}
if (!((v_r.clone().field("key")).yes())&&(v_r.clone().field("form").method("endswith",vec![seq(vec![ds("diginden"),ds("diğinden"),ds("dığından"),ds("duğundan"),ds("düğünden")])])).yes()&&(v_s.clone().method("has",vec![ds("CASE_INS")])).yes()&&(db(({let mut found=false;'search:loop{for item in v_right.clone().cut(di(2),D::Nil).iter(){let v_w=item;if (v_w.clone().field("finite")).yes()==true{found=true;break 'search;}}break;}found}))).yes()){
return seq(vec![di(1),ds("eksik yazımlı yan cümle önünde zarf olasılığı")]);
}
}
return seq(vec![di(0),ds("")]);
D::Nil }

// k590 L6
#[inline(never)]
pub(super) fn k590_owners(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_scores=args[0].clone();
let mut v_ids=D::Nil;
let mut v_result=D::Nil;
let mut v_x=D::Nil;

{let tmp=dict(vec![]);v_result=tmp.clone();}
for row in v_scores.clone().iter(){v_x=row;{
for row in v_x.clone().at(ds("paths")).iter(){v_ids=row;{
if (v_ids.clone()).yes(){
v_result.clone().method("setdefault",vec![builtin("tuple",vec![v_ids.clone()]),builtin("set",vec![])]).method("add",vec![v_x.clone().at(ds("key"))]);
}
}}
}}
return v_result.clone();
D::Nil }

// k590 L16
#[inline(never)]
pub(super) fn k590_noun_pair(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_a=args[0].clone();
let mut v_b=args[1].clone();
let mut v_i=D::Nil;
let mut v_p=D::Nil;
let mut v_q=D::Nil;
let mut v_unit=D::Nil;

{let tmp=seq(vec![env.path(v_a.clone()),env.path(v_b.clone())]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_p=parts[0].clone();v_q=parts[1].clone();}
if !(((v_p.clone().field("pos").cmp_to("Eq",&v_q.clone().field("pos"))&&v_q.clone().field("pos").cmp_to("Eq",&ds("VERB")))&&(v_p.clone().field("root").cmp_to("Eq",&v_q.clone().field("root")))&&(v_p.clone().field("end").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("NOUN"))))){
return db(false);
}
if (builtin("len",vec![v_p.clone().field("chain")]).cmp_to("Gt",&builtin("len",vec![v_q.clone().field("chain")]))){
{let tmp=seq(vec![v_q.clone(),v_p.clone()]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_p=parts[0].clone();v_q=parts[1].clone();}
}
if (builtin("len",vec![v_q.clone().field("chain")]).cmp_to("NotEq",&builtin("len",vec![v_p.clone().field("chain")]).plus(di(1)))){
return db(false);
}
for row in builtin("enumerate",vec![v_p.clone().field("chain")]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_i=parts[0].clone();v_unit=parts[1].clone();{
if (v_unit.clone().cmp_to("Eq",&seq(vec![ds("PART_DIK"),ds("NOUN")]))){
return ({let lhs=db((v_q.clone().field("chain").cmp_to("Eq",&v_p.clone().field("chain").cut(D::Nil,v_i.clone()).plus(seq(vec![seq(vec![ds("PART_DIK"),ds("ADJ")]),seq(vec![ds("ZERO_NOUN"),ds("NOUN")])])).plus(v_p.clone().field("chain").cut(v_i.clone().plus(di(1)),D::Nil)))));if !lhs.yes(){lhs}else{db(({let mut found=false;'search:loop{for item in v_p.clone().field("tags").cut(v_i.clone().plus(di(1)),D::Nil).iter(){let v_t=item;if (v_t.clone().method("startswith",vec![ds("POSS_")])).yes()==true{found=true;break 'search;}}break;}found}))}});
}
}}
return db(false);
D::Nil }

// k592 L25
#[inline(never)]
pub(super) fn k592_coordinated(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_left=args[0].clone();
let mut v_i=D::Nil;
let mut v_j=D::Nil;
let mut v_name=D::Nil;
let mut v_w=D::Nil;
for row in builtin("enumerate",vec![v_left.clone().cut(D::Nil,di(3))]).iter(){let parts=row.iter();assert_eq!(parts.len(),2);v_i=parts[0].clone();v_w=parts[1].clone();{
if (!((k592_gen_name(env,vec![v_w.clone()])).yes())||(db(({let mut found=false;'search:loop{for item in v_left.clone().cut(D::Nil,v_i.clone()).iter(){let v_v=item;if (v_v.clone().field("end").cmp_to("NotEq",&ds("ADJ")))==true{found=true;break 'search;}}break;}found}))).yes()){
continue;
}
for row in builtin("range",vec![v_i.clone().plus(di(1)),builtin("min",vec![v_i.clone().plus(di(4)),builtin("len",vec![v_left.clone()]).minus(di(1))])]).iter(){v_j=row;{
{let tmp=v_left.clone().at(v_j.clone().plus(di(1)));v_name=tmp.clone();}
if ((v_left.clone().at(v_j.clone()).field("form").cmp_to("Eq",&ds("ve")))&&((v_name.clone().field("pos").cmp_to("Eq",&ds("PROPN")))||(v_name.clone().field("raw").method("istitle",vec![])).yes())){
return db(true);
}
if !(((v_left.clone().at(v_j.clone()).field("pos").cmp_to("Eq",&ds("PROPN")))||(v_left.clone().at(v_j.clone()).field("raw").method("istitle",vec![])).yes())){
break;
}
}}
}}
return db(false);
D::Nil }

// k593 L14
#[inline(never)]
pub(super) fn k593_quoted(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_left=args[0].clone();
let mut v_right=args[1].clone();
let mut v_n=D::Nil;
let f_width=|args:Vec<D>|->D {
assert!((1..=1).contains(&args.len()));
let mut v_side=args[0].clone();
let mut v_n=D::Nil;
let mut v_w=D::Nil;
{let tmp=di(0);v_n=tmp.clone();}
for row in v_side.clone().iter(){v_w=row;{
if (v_w.clone().field("raw").cmp_to("NotIn",&unique(vec![ds("'"),ds("\""),ds("“"),ds("”"),ds("‘"),ds("’"),ds("«"),ds("»")]))){
break;
}
v_n=v_n.clone().plus(di(1));
}}
return v_n.clone();
D::Nil };
{let tmp=f_width(vec![v_left.clone()]);v_n=tmp.clone();}
return ({let lhs=db((v_n.clone().cmp_to("In",&seq(vec![di(1),di(2)]))));if !lhs.yes(){lhs}else{({let lhs=db((v_n.clone().cmp_to("Eq",&f_width(vec![v_right.clone()]))));if !lhs.yes(){lhs}else{({let lhs=db((builtin("len",vec![v_right.clone()]).cmp_to("Gt",&v_n.clone())));if !lhs.yes(){lhs}else{v_right.clone().at(v_n.clone()).field("finite")}})}})}});
D::Nil }

// k593 L26
#[inline(never)]
pub(super) fn k593_temporal_head(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();
if (v_w.clone().field("nominal")).yes(){
return db((k587_root(env,vec![v_w.clone()]).cmp_to("In",&unique(vec![ds("gün"),ds("hafta"),ds("ay"),ds("yıl"),ds("sabah"),ds("akşam"),ds("gece"),ds("sene"),ds("hafta sonu")]))));
}
return ({let lhs=db(!((v_w.clone().field("key")).yes()));if !lhs.yes(){lhs}else{db((v_w.clone().field("form").cmp_to("In",&unique(vec![ds("gun"),ds("gunde"),ds("gün"),ds("günde"),ds("günü"),ds("sabah"),ds("gece")]))))}});
D::Nil }

// k594 L14
#[inline(never)]
pub(super) fn k594_owner(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();

if (v_w.clone().field("tags").cmp_to("NotIn",&seq(vec![seq(vec![ds("CASE_GEN")]),seq(vec![ds("NUMBER_PL"),ds("CASE_GEN")])]))){
return ds("");
}
if (v_w.clone().field("pos").cmp_to("Eq",&v_w.clone().field("end"))&&v_w.clone().field("end").cmp_to("Eq",&ds("PRON"))){
if ((k587_root(env,vec![v_w.clone()]).cmp_to("Eq",&ds("sen")))&&(v_w.clone().field("tags").cmp_to("Eq",&seq(vec![ds("CASE_GEN")])))){
return ds("POSS_2_SING");
}
if (k587_root(env,vec![v_w.clone()]).cmp_to("NotEq",&ds("o"))){
return ds("");
}
}else{
if !(((v_w.clone().field("nominal")).yes()&&(v_w.clone().field("pos").cmp_to("Eq",&v_w.clone().field("end"))))){
return ds("");
}
}
return (if (v_w.clone().method("has",vec![ds("NUMBER_PL")])).yes(){ds("POSS_3_PLUR")}else{ds("POSS_3_SING")});
D::Nil }

// k594 L84
#[inline(never)]
pub(super) fn k594_compatible(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_role=args[2].clone();
let mut v_prefix=D::Nil;
let mut v_tail=D::Nil;

if (v_role.clone().cmp_to("Eq",&ds("istek"))){
return ({let lhs=db((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("VERB"))));if !lhs.yes(){lhs}else{({let lhs=db((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("TAM_OPT"),ds("AGR_3_SING")]))));if !lhs.yes(){lhs}else{db((k587_root(env,vec![v_q.clone()]).cmp_to("Eq",&ds("gör"))))}})}});
}
if (v_role.clone().cmp_to("Eq",&ds("ilgeç"))){
return ({let lhs=db((v_q.clone().field("pos").cmp_to("Eq",&v_q.clone().field("end"))&&v_q.clone().field("end").cmp_to("Eq",&ds("ADP"))));if !lhs.yes(){lhs}else{db((v_q.clone().field("key").cmp_to("Eq",&v_t.clone().field("key"))))}});
}
if ((k587_root(env,vec![v_t.clone()]).cmp_to("NotEq",&k587_root(env,vec![v_q.clone()])))||(v_t.clone().field("pos").cmp_to("NotEq",&v_q.clone().field("pos")))){
return db(false);
}
if (v_role.clone().cmp_to("Eq",&ds("çekimli gelecek"))){
return ({let lhs=v_q.clone().field("finite");if !lhs.yes(){lhs}else{db((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("TAM_FUT"),ds("AGR_3_SING")]))))}});
}
if (v_role.clone().cmp_to("Eq",&ds("sıfat-fiil"))){
return ({let lhs=db((v_q.clone().field("end").cmp_to("Eq",&ds("ADJ"))));if !lhs.yes(){lhs}else{db((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("PART_FUT")]))))}});
}
if ((v_t.clone().field("end").cmp_to("NotEq",&v_q.clone().field("end")))||(v_q.clone().field("end").cmp_to("NotEq",&ds("NOUN")))){
return db(false);
}
if (v_role.clone().cmp_to("Eq",&ds("CASE_ACC"))){
return ({let lhs=db((v_q.clone().field("pos").cmp_to("Eq",&ds("NOUN"))));if !lhs.yes(){lhs}else{db((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("NUMBER_PL"),ds("CASE_ACC")]))))}});
}
if (v_role.clone().cmp_to("NotIn",&unique(vec![ds("POSS_2_SING"),ds("POSS_3_SING"),ds("POSS_3_PLUR")]))){
return db(false);
}
if (v_t.clone().field("pos").cmp_to("Eq",&ds("VERB"))){
return db((v_q.clone().field("tags").cmp_to("In",&seq(vec![seq(vec![ds("PART_DIK"),ds("NUMBER_PL"),v_role.clone(),ds("CASE_ACC")]),seq(vec![ds("PART_DIK"),ds("ZERO_NOUN"),ds("NUMBER_PL"),v_role.clone(),ds("CASE_ACC")])]))));
}
if (v_t.clone().field("tags").cmp_to("NotIn",&unique(vec![seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_INS")]),seq(vec![ds("POSS_3_SING"),ds("CASE_DAT")]),seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_DAT")]),seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING")])]))){
return db(false);
}
{let tmp=seq(vec![v_t.clone().field("tags").cut(D::Nil,v_t.clone().field("tags").method("index",vec![ds("POSS_3_SING")])),v_t.clone().field("tags").cut(v_t.clone().field("tags").method("index",vec![ds("POSS_3_SING")]).plus(di(1)),D::Nil)]);let parts=tmp.clone().iter();assert_eq!(parts.len(),2);v_prefix=parts[0].clone();v_tail=parts[1].clone();}
return ({let lhs=db((v_q.clone().field("tags").cmp_to("Eq",&v_prefix.clone().plus(seq(vec![v_role.clone()])).plus(v_tail.clone()))));if lhs.yes(){lhs}else{({let lhs=db((v_prefix.clone().cmp_to("Eq",&seq(vec![ds("NUMBER_PL")]))));if !lhs.yes(){lhs}else{({let lhs=db((v_role.clone().cmp_to("Eq",&ds("POSS_3_PLUR"))));if !lhs.yes(){lhs}else{db((v_q.clone().field("tags").cmp_to("Eq",&seq(vec![ds("POSS_3_PLUR")]).plus(v_tail.clone()))))}})}})}});
D::Nil }

// k595 L30
#[inline(never)]
pub(super) fn k595_evidence_for(env:&Frame,args:Vec<D>)->D {
assert!((3..=4).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_left=args[1].clone();
let mut v_right=args[2].clone();
let mut v_after=args.get(3).cloned().unwrap_or_else(|| seq(vec![]));
let mut v_base=D::Nil;
let mut v_role=D::Nil;
let mut v_source=D::Nil;
{let tmp=k594_evidence_for(env,vec![v_t.clone(),v_left.clone(),v_right.clone(),v_after.clone()]);v_base=tmp.clone();}
if ((v_base.clone().at(di(1))).yes()||!(((v_t.clone().field("pos").cmp_to("Eq",&v_t.clone().field("end"))&&v_t.clone().field("end").cmp_to("Eq",&ds("NOUN")))&&(v_t.clone().field("tags").cmp_to("In",&unique(vec![seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_INS")]),seq(vec![ds("POSS_3_SING"),ds("CASE_DAT")]),seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING"),ds("CASE_DAT")]),seq(vec![ds("NUMBER_PL"),ds("POSS_3_SING")])])))))){
return v_base.clone();
}
if ((builtin("len",vec![v_left.clone()]).cmp_to("GtE",&di(2)))&&(v_left.clone().at(di(0)).field("pos").cmp_to("Eq",&v_left.clone().at(di(0)).field("end"))&&v_left.clone().at(di(0)).field("end").cmp_to("Eq",&ds("ADJ")))&&!((v_left.clone().at(di(0)).field("tags")).yes())){
{let tmp=v_left.clone().at(di(1));v_source=tmp.clone();}
{let tmp=k594_owner(env,vec![v_source.clone()]);v_role=tmp.clone();}
if ((v_role.clone()).yes()&&(v_source.clone().field("pos").cmp_to("Eq",&ds("PRON")))&&!(((builtin("len",vec![v_left.clone()]).cmp_to("Gt",&di(2)))&&((v_left.clone().at(di(2)).method("has",vec![ds("CASE_GEN")])).yes()||(v_left.clone().at(di(2)).field("form").cmp_to("In",&unique(vec![ds("ve"),ds("ile"),ds("veya")]))))))){
return seq(vec![di(1),v_role.clone(),ds("yalın sıfat öncesinde ilgi ekli kişi zamiri")]);
}
}
return v_base.clone();
D::Nil }

// k595 L44
#[inline(never)]
pub(super) fn k595_compare(env:&Frame,args:Vec<D>)->D {
assert!((3..=3).contains(&args.len()));
let mut v_t=args[0].clone();
let mut v_q=args[1].clone();
let mut v_signal=args[2].clone();
let mut v_role=D::Nil;
let mut v_score=D::Nil;
let mut v_why=D::Nil;
{let tmp=v_signal.clone();let parts=tmp.clone().iter();assert_eq!(parts.len(),3);v_score=parts[0].clone();v_role=parts[1].clone();v_why=parts[2].clone();}
if (!((v_role.clone()).yes())||(v_t.clone().field("key").cmp_to("Eq",&v_q.clone().field("key")))){
return seq(vec![di(0),ds(""),ds("")]);
}
if (v_score.clone().cmp_to("Eq",&di(0))){
return (if ((v_q.clone().field("pos").cmp_to("Eq",&v_t.clone().field("pos")))||(v_role.clone().cmp_to("Eq",&ds("eksilti")))){v_signal.clone()}else{seq(vec![di(0),ds(""),ds("")])});
}
if (k594_compatible(env,vec![v_t.clone(),v_q.clone(),v_role.clone()])).yes(){
if (v_role.clone().cmp_to("In",&unique(vec![ds("POSS_2_SING"),ds("POSS_3_SING"),ds("POSS_3_PLUR")]))){
if (v_t.clone().method("has",vec![ds("NUMBER_PL")]).cmp_to("NotEq",&v_q.clone().method("has",vec![ds("NUMBER_PL")]))){
return seq(vec![di(0),v_role.clone(),ds("sahip kanıtı adın ayrı çoğul ekini değiştiremez")]);
}
if !((k595_same_head(env,vec![v_t.clone(),v_q.clone()])).yes()){
return seq(vec![di(0),v_role.clone(),ds("iyelik değişimi adlaşma yolunu veya ek zincirini değiştiremez")]);
}
return seq(vec![v_score.clone(),v_role.clone(),v_why.clone().plus(ds(", adın sayısı ve kalan çözümleme sabit"))]);
}
return v_signal.clone();
}
if (k594_compatible(env,vec![v_t.clone(),v_t.clone(),v_role.clone()])).yes(){
return seq(vec![di(0),v_role.clone(),v_why.clone()]);
}
return seq(vec![di(0),ds(""),ds("")]);
D::Nil }

// k595 L63
#[inline(never)]
pub(super) fn k595_paired(env:&Frame,args:Vec<D>)->D {
assert!((2..=2).contains(&args.len()));
let mut v_key=args[0].clone();
let mut v_paths=args[1].clone();
let mut v_peers=D::Nil;
let mut v_seqs=D::Nil;

{let tmp=v_paths.clone().method("get",vec![v_key.clone(),seq(vec![])]);v_seqs=tmp.clone();}
if ((builtin("len",vec![v_seqs.clone()]).cmp_to("NotEq",&di(1)))||!((v_seqs.clone().at(di(0))).yes())){
return D::Nil;
}
{let tmp=({let mut buf=Vec::new();for item in v_paths.clone().method("items",vec![]).iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_k=parts[0].clone();let v_seq=parts[1].clone();if !(((v_k.clone().cmp_to("NotEq",&v_key.clone()))&&(v_seqs.clone().at(di(0)).cmp_to("In",&v_seq.clone())))){continue;}buf.push(v_k.clone());}seq(buf)});v_peers=tmp.clone();}
if ((builtin("len",vec![v_peers.clone()]).cmp_to("Eq",&di(1)))&&(v_paths.clone().at(v_peers.clone().at(di(0))).cmp_to("Eq",&v_seqs.clone()))&&(k590_noun_pair(env,vec![v_key.clone(),v_peers.clone().at(di(0))])).yes()){
return v_peers.clone().at(di(0));
}
return D::Nil;
D::Nil }

// k595 L17
#[inline(never)]
pub(super) fn k595_frame(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();

if (!((v_w.clone().field("key")).yes())||(v_w.clone().field("end").cmp_to("NotEq",&ds("NOUN")))||(k595_poss(env,vec![v_w.clone()]).cmp_to("NotIn",&unique(vec![ds("POSS_2_SING"),ds("POSS_3_SING"),ds("POSS_3_PLUR")])))){
return D::Nil;
}
return seq(vec![v_w.clone().field("p").field("root"),v_w.clone().field("pos"),builtin("tuple",vec![({let mut buf=Vec::new();for item in v_w.clone().field("p").field("chain").iter(){let parts=item.iter();assert_eq!(parts.len(),2);let v_tag=parts[0].clone();let v_dest=parts[1].clone();buf.push(seq(vec![(if (v_tag.clone().cmp_to("In",&unique(vec![ds("POSS_2_SING"),ds("POSS_3_SING"),ds("POSS_3_PLUR")]))){ds("*")}else{v_tag.clone()}),v_dest.clone()]));}seq(buf)})]),v_w.clone().field("end")]);
D::Nil }

// k589 L17
#[inline(never)]
pub(super) fn k589_named_gen(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();
return ({let lhs=({let lhs=v_w.clone().method("has",vec![ds("CASE_GEN")]);if !lhs.yes(){lhs}else{db((v_w.clone().field("pos").cmp_to("Eq",&ds("PROPN"))))}});if lhs.yes(){lhs}else{({let lhs=v_w.clone().field("raw").cut(D::Nil,di(1)).method("isupper",vec![]);if !lhs.yes(){lhs}else{v_w.clone().field("form").method("endswith",vec![seq(vec![ds("'in"),ds("'ın"),ds("'un"),ds("'ün")])])}})}});
D::Nil }

// k592 L18
#[inline(never)]
pub(super) fn k592_gen_name(env:&Frame,args:Vec<D>)->D {
assert!((1..=1).contains(&args.len()));
let mut v_w=args[0].clone();
let mut v_parts=D::Nil;
{let tmp=v_w.clone().field("form").method("replace",vec![ds("’"),ds("'")]).method("rsplit",vec![ds("'"),di(1)]);v_parts=tmp.clone();}
return ({let lhs=({let lhs=db((v_w.clone().field("pos").cmp_to("Eq",&ds("PROPN"))));if !lhs.yes(){lhs}else{v_w.clone().method("has",vec![ds("CASE_GEN")])}});if lhs.yes(){lhs}else{({let lhs=({let lhs=v_w.clone().field("raw").method("istitle",vec![]);if lhs.yes(){lhs}else{v_w.clone().field("raw").cut(D::Nil,di(1)).method("isupper",vec![])}});if !lhs.yes(){lhs}else{({let lhs=db((builtin("len",vec![v_parts.clone()]).cmp_to("Eq",&di(2))));if !lhs.yes(){lhs}else{({let lhs=v_parts.clone().at(di(0));if !lhs.yes(){lhs}else{db((v_parts.clone().at(di(1)).cmp_to("In",&unique(vec![ds("ın"),ds("in"),ds("un"),ds("ün"),ds("nın"),ds("nin"),ds("nun"),ds("nün")]))))}})}})}})}});
D::Nil }
