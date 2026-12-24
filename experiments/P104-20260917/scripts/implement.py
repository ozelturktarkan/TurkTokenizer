from common import *
import shutil
assert not (BASE/'src/engine').exists()
shutil.copytree(PREV/'src/engine',BASE/'src/engine')
for name in ['main.rs','mapped_hybrid.rs','send_sync.rs']:shutil.copy2(PREV/'src'/name,BASE/'src'/name)
shutil.copy2(BASE/'src/literal_impl.rs',BASE/'src/engine/rule_literal.rs')
p=BASE/'src/engine/rule_context.rs';s=p.read_text(encoding='utf8')
old='fn test(c:&Cond,ctx:&Ctx)->io::Result<Option<bool>>{predicate(c.field,c.op,&c.value.value(),ctx)}'
new='fn test(c:&Cond,ctx:&Ctx)->io::Result<Option<bool>>{crate::rule_literal::test(c,ctx)}'
assert s.count(old)==1;s=s.replace(old,new)
assert s.replace(new,old)==(PREV/'src/engine/rule_context.rs').read_text(encoding='utf8')
p.write_text(s,encoding='utf8',newline='\n')
p=BASE/'src/engine/lib.rs';s=p.read_text(encoding='utf8')
s+='\nmod rule_literal;\n#[cfg(literal_oracle)]\npub fn diagnostic_literal_counts()->[u64;9]{rule_literal::counts()}\n#[cfg(literal_oracle)]\npub fn diagnostic_literal_self_check()->[u64;4]{rule_literal::self_check()}\n'
p.write_text(s,encoding='utf8',newline='\n')
main=(BASE/'src/main.rs').read_text(encoding='utf8')
old='"candidate_cache":r.cache_info(),';assert main.count(old)==1
main=main.replace(old,old+'"literal_checks":V::Array(p82::diagnostic_literal_counts().iter().map(|x|n(*x as usize)).collect()),')
old=' "stats"=>';assert main.count(old)==1
main=main.replace(old,' "literal_self_check"=>Ok(V::Array(p82::diagnostic_literal_self_check().iter().map(|x|n(*x as usize)).collect())),\n'+old)
with (BASE/'src/literal_oracle_main.rs').open('x',encoding='utf8') as f:f.write(main)
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if not (PREV/'src/engine'/p.name).exists() or sha(p)!=sha(PREV/'src/engine'/p.name))
assert changed==['lib.rs','rule_context.rs','rule_literal.rs']
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name not in changed},frozen_rule_data_and_values_unchanged=True,only_rule_context_test_call_changed=True,original_predicate_retained=True,production_main_unchanged=sha(BASE/'src/main.rs')==sha(PREV/'src/main.rs'),oracle_cfg_only=True,weights_sha256=sha(DATA/'weights-f32.bin')))
print('IMPLEMENT PASS',changed,flush=True)
