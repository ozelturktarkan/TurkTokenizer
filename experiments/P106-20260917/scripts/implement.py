from common import *
import shutil,re
assert not (BASE/'src/engine').exists()
shutil.copytree(PREV/'src/engine',BASE/'src/engine')
for name in ['main.rs','mapped_hybrid.rs','send_sync.rs']:shutil.copy2(PREV/'src'/name,BASE/'src'/name)
shutil.copy2(PREV/'src/engine/rule_context.rs',BASE/'src/oracle_context.rs')
def edit(name,before,after):
 p=BASE/'src/engine'/name;s=p.read_text(encoding='utf8');assert s.count(before)==1,(name,before,s.count(before));p.write_text(s.replace(before,after),encoding='utf8',newline='\n')
edit('rule_values.rs','pub type Ctx=Vec<(String,Val)>;',"pub type Ctx=Vec<(std::borrow::Cow<'static,str>,Val)>;")
edit('rule_values.rs','c.push((key.into(),v));','c.push((key.to_owned().into(),v));')
edit('rule_values.rs','c.push((k,v));','c.push((k.into(),v));')
p=BASE/'src/engine/rule_values.rs';s=p.read_text(encoding='utf8');assert s.count('find(|(k,_)|k==key)')==2;s=s.replace('find(|(k,_)|k==key)','find(|(k,_)|k.as_ref()==key)');p.write_text(s,encoding='utf8',newline='\n')
edit('search_state.rs','key=="lexeme"||row.left.iter().chain(row.right.iter()).any(|c|c.field==key)','key.as_ref()=="lexeme"||row.left.iter().chain(row.right.iter()).any(|c|c.field==key.as_ref())')

edit('rule_transition.rs','(k.to_string(),Val::s(v))','(k.to_string().into(),Val::s(v))')
edit('projection.rs','(k.clone(),Val::s(v.text()))','(k.clone().into(),Val::s(v.text()))')
p=BASE/'src/engine/rule_context.rs';s=p.read_text(encoding='utf8');old=s
start=s.index(' let mut c=Vec::new();');end=s.index('\n}',start);body=s[start:end]
keys=re.findall(r'(?:ps|pv|pb|put)\(&mut c,"([^"]+)"',body)
assert len(keys)==len(set(keys))==26
new=body.replace('Vec::new();','Vec::with_capacity(26);',1)
for a,b in [('ps','seed_s'),('pv','seed_v'),('pb','seed_b'),('put','seed_value')]:new=new.replace(a+'(&mut c,',b+'(&mut c,')
assert s.count(body)==1;s=s.replace(body,new)
helpers=r"""// Only the fresh initializer uses these: all 26 field names are unique literals.
fn seed_value(c:&mut Ctx,k:&'static str,v:Val){c.push((std::borrow::Cow::Borrowed(k),v));}
fn seed_s(c:&mut Ctx,k:&'static str,v:&str){seed_value(c,k,Val::s(v));}
fn seed_b(c:&mut Ctx,k:&'static str,b:bool){seed_value(c,k,Val::Bool(b));}
fn seed_v(c:&mut Ctx,k:&'static str,v:Option<char>){seed_value(c,k,v.map_or(Val::Null,|v|Val::s(&v.to_string())));}
"""
anchor='fn base(';assert s.count(anchor)==1;s=s.replace(anchor,helpers+anchor)
start=s.index('pub fn context(');end=s.index('pub fn phonology(',start);section=s[start:end]
assert section.count(' Ok(c)')==1
hook=""" #[cfg(context_oracle)] {
  let original=crate::oracle_context::context(n,e,r,mid,s,target)?;
  crate::context_audit::check(&c,&original);
 }
"""
section2=section.replace(' Ok(c)',hook+' Ok(c)')
s=s[:start]+section2+s[end:]
# Reverse the intentional replacements to prove expressions and override logic stayed exact.
assert s.replace(section2,section).replace(helpers,'').replace(new,body)==old
p.write_text(s,encoding='utf8',newline='\n')
p=BASE/'src/engine/lib.rs';s=p.read_text(encoding='utf8')
s+="""
#[cfg(context_oracle)]
#[path="../oracle_context.rs"] mod oracle_context;
#[cfg(context_oracle)]
#[path="../context_audit.rs"] mod context_audit;
#[cfg(context_oracle)]
pub fn diagnostic_context_counts()->[u64;9]{context_audit::counts()}
#[cfg(context_oracle)]
pub fn diagnostic_context_self_check()->[u64;5]{context_audit::self_check()}
"""
p.write_text(s,encoding='utf8',newline='\n')
main=(BASE/'src/main.rs').read_text(encoding='utf8');anchor='"candidate_cache":r.cache_info(),';assert main.count(anchor)==1
main=main.replace(anchor,anchor+'"context_checks":V::Array(p82::diagnostic_context_counts().iter().map(|x|n(*x as usize)).collect()),')
anchor=' "stats"=>';assert main.count(anchor)==1
main=main.replace(anchor,' "context_self_check"=>Ok(V::Array(p82::diagnostic_context_self_check().iter().map(|x|n(*x as usize)).collect())),\n'+anchor)
with (BASE/'src/context_oracle_main.rs').open('x',encoding='utf8') as f:f.write(main)
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(PREV/'src/engine'/p.name))
assert changed==['lib.rs','projection.rs','rule_context.rs','rule_transition.rs','rule_values.rs','search_state.rs'],changed
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name not in changed},initial_context_fields=keys,field_values_and_override_expressions_unchanged=True,oracle_source_sha256=sha(BASE/'src/oracle_context.rs'),old_context_source_sha256=sha(PREV/'src/engine/rule_context.rs'),production_main_unchanged=sha(BASE/'src/main.rs')==sha(PREV/'src/main.rs'),dynamic_keys_owned=True,initial_static_feature_keys_may_also_borrow=True,oracle_cfg_only=True,weights_sha256=sha(DATA/'weights-f32.bin')))
print('IMPLEMENT PASS',changed,flush=True)
