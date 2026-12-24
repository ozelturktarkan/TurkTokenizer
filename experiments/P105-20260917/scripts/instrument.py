from common import *
import shutil
assert not (BASE/'src/engine').exists() and not (BASE/'src/profile').exists()
shutil.copytree(PREV/'src/engine',BASE/'src/engine');shutil.copytree(PREV/'src/engine',BASE/'src/profile')
for name in ['main.rs','mapped_hybrid.rs','send_sync.rs']:shutil.copy2(PREV/'src'/name,BASE/'src'/name)
root=BASE/'src/profile'
labels=['candidate_provider','search','search_expansion','replay','provider_json_parse','ranking','gate','rule_apply','transition','surface_change','surface_prefix','next_constraints','exact_license','context_build','record_constraints','literal_predicate','final_constraints','state_node','state_children','state_seen','surface_node','search_analysis','lexicon_seeds','context_base','phonetic_scan','phonology']
assert len(labels)==26 and len(set(labels))==len(labels)
def timer(label):return 'crate::profile::Timer::start('+str(labels.index(label))+')'
def edit(file,before,after):
 p=root/file;s=p.read_text(encoding='utf8');assert s.count(before)==1,(file,before,s.count(before));p.write_text(s.replace(before,after),encoding='utf8',newline='\n')
def function(file,signature,label):
 p=root/file;s=p.read_text(encoding='utf8');assert s.count(signature)==1,(file,signature)
 at=s.index('{',s.index(signature));s=s[:at+1]+'let _p105_timer='+timer(label)+';'+s[at+1:];p.write_text(s,encoding='utf8',newline='\n')
profile=r"""use std::{cell::Cell,time::Instant};
use crate::{json::{V,n,f,s},obj};
const LABELS:[&str;COUNT]=LABELS_VALUE;
struct Entry{ns:Cell<u128>,calls:Cell<u64>}
thread_local!{static BUCKETS:[Entry;COUNT]=const{[const{Entry{ns:Cell::new(0),calls:Cell::new(0)}};COUNT]};}
pub struct Timer{index:usize,start:Instant}
impl Timer{pub fn start(index:usize)->Self{Self{index,start:Instant::now()}}}
impl Drop for Timer{fn drop(&mut self){let elapsed=self.start.elapsed().as_nanos();BUCKETS.with(|xs|{let x=&xs[self.index];x.ns.set(x.ns.get()+elapsed);x.calls.set(x.calls.get()+1);});}}
pub fn reset(){BUCKETS.with(|xs|for x in xs{x.ns.set(0);x.calls.set(0);});}
pub fn snapshot()->V{BUCKETS.with(|xs|V::Array(xs.iter().enumerate().map(|(i,x)|obj!("name":s(LABELS[i]),"calls":n(x.calls.get()as usize),"seconds":f(x.ns.get()as f64/1e9))).collect()))}
"""
profile=profile.replace('COUNT',str(len(labels))).replace('LABELS_VALUE',json.dumps(labels))
(root/'profile.rs').write_text(profile,encoding='utf8',newline='\n')
p=root/'lib.rs';p.write_text(p.read_text(encoding='utf8')+'\npub mod profile;\n',encoding='utf8',newline='\n')
edit('runtime.rs','let result=self.provider.candidates(raw)?;','let result={let _t='+timer('candidate_provider')+';self.provider.candidates(raw)?};')
function('search.rs','pub fn search(', 'search')
function('search.rs','pub fn replay(', 'replay')
edit('search.rs','stats.expansions+=1;let sn=n.surface_node();','stats.expansions+=1;let sn=n.surface_node();let _expansion_timer='+timer('search_expansion')+';')
edit('projection.rs','let output=json::parse(&output)?;','let output={let _t='+timer('provider_json_parse')+';json::parse(&output)?};')
function('ranking.rs','fn rank_impl(', 'ranking')
function('gate.rs','pub fn decide(', 'gate')
function('rules.rs','pub fn apply(', 'rule_apply')
function('rule_transition.rs','pub fn transition(', 'transition')
function('surface.rs','pub fn changed(', 'surface_change')
function('surface.rs','pub fn prefix(', 'surface_prefix')
function('rule_context.rs','pub fn next_ok(', 'next_constraints')
edit('rules.rs','row.exact()&&!cfg.licensed(row.id,&n.surface,&text)?','row.exact()&&!{let _t='+timer('exact_license')+';cfg.licensed(row.id,&n.surface,&text)?}')
function('rule_context.rs','pub fn context(', 'context_build')
function('rule_context.rs','pub fn check_record(', 'record_constraints')
function('rule_literal.rs' if (root/'rule_literal.rs').exists() else 'rule_context.rs','pub fn test(' if (root/'rule_literal.rs').exists() else 'fn test(', 'literal_predicate')
function('rule_context.rs','pub fn final_ok(', 'final_constraints')
function('search_state.rs',"pub fn node_reuse<'a>", 'state_node')
function('search_state.rs','pub fn children(', 'state_children')
function('search_state.rs','pub fn seen(', 'state_seen')
function('rule_values.rs','pub fn surface_node(', 'surface_node')
function('search.rs','fn analysis(', 'search_analysis')
edit('search.rs','let (_,seeds)=lex.seeds(&target)?;','let (_,seeds)={let _t='+timer('lexicon_seeds')+';lex.seeds(&target)?};')
function('rule_context.rs','fn base(', 'context_base')
function('surface.rs','pub fn phonetic(', 'phonetic_scan')
function('rule_context.rs','pub fn phonology(', 'phonology')
s=(BASE/'src/main.rs').read_text(encoding='utf8')
assert s.count('"candidate_cache":r.cache_info(),')==s.count('"reset_profile"=>{')==1
s=s.replace('"candidate_cache":r.cache_info(),','"deep_profile":p82::profile::snapshot(),"candidate_cache":r.cache_info(),').replace('"reset_profile"=>{','"reset_profile"=>{p82::profile::reset();')
(BASE/'src/profile_main.rs').write_text(s,encoding='utf8',newline='\n')
changed=sorted(p.name for p in root.glob('*.rs') if p.name!='profile.rs' and sha(p)!=sha(PREV/'src/engine'/p.name))
expected=['gate.rs','lib.rs','projection.rs','ranking.rs','rule_context.rs','rule_transition.rs','rule_values.rs','rules.rs','runtime.rs','search.rs','search_state.rs','surface.rs']
if (root/'rule_literal.rs').exists():expected.append('rule_literal.rs')
assert changed==sorted(expected),(changed,expected)
assert all(sha(p)==sha(PREV/'src/engine'/p.name) for p in (BASE/'src/engine').glob('*.rs'))
write(BASE/'results/source-scope.json',dict(status='PASS',production_copy_hash_identical=True,instrumented_changes=changed,new_diagnostic_file='profile.rs',labels=labels,public_default_changed=False,arithmetic_and_control_flow='Only scoped timers and diagnostic snapshot/reset in the profile copy; original source copy and baseline binary untouched. Timing buckets update individual thread-local cells. Every result/candidate/cache counter must match. Inclusive times cannot be added; profiler overhead must be measured.'))
print('P105 diagnostic prepared',len(labels),'stages; production copy unchanged',flush=True)
