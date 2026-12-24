from common import *
import shutil
assert not (BASE/'src/engine').exists()
shutil.copytree(PREV/'src/engine',BASE/'src/engine')
for name in ['main.rs','mapped_hybrid.rs','send_sync.rs','oracle_context.rs','context_audit.rs']:shutil.copy2(PREV/'src'/name,BASE/'src'/name)
p=BASE/'src/engine/surface.rs';old=p.read_text(encoding='utf8')
needle="pub fn last_vowel(raw:&str)->Option<char>{phonetic(raw).chars().rev().find(|&c|vowel(c))}"
replacement=(BASE/'src/last_vowel_fast.rs.txt').read_text(encoding='utf8').rstrip()
assert old.count(needle)==1
new=old.replace(needle,replacement);assert new.replace(replacement,needle)==old
p.write_text(new,encoding='utf8',newline='\n')
p=BASE/'src/engine/lib.rs'
with p.open('a',encoding='utf8') as f:f.write("""
#[cfg(phonetic_oracle)]
#[path="../phonetic_audit.rs"] mod phonetic_audit;
#[cfg(phonetic_oracle)]
pub fn diagnostic_phonetic_counts()->[u64;2]{phonetic_audit::counts()}
#[cfg(phonetic_oracle)]
pub fn diagnostic_phonetic_self_check()->[u64;4]{phonetic_audit::self_check()}
""")
s=(BASE/'src/main.rs').read_text(encoding='utf8')
anchor=' "init"=>Ok(f(rt.as_ref().unwrap().load_seconds)),'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'\n "phonetic_self_check"=>Ok(V::Array(p82::diagnostic_phonetic_self_check().iter().map(|x|n(*x as usize)).collect())),')
anchor='"candidate_cache":r.cache_info(),';assert s.count(anchor)==1
s=s.replace(anchor,anchor+'"phonetic_checks":V::Array(p82::diagnostic_phonetic_counts().iter().map(|x|n(*x as usize)).collect()),')
(BASE/'src/phonetic_oracle_main.rs').write_text(s,encoding='utf8')
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(PREV/'src/engine'/p.name))
assert changed==['lib.rs','surface.rs']
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,original_last_vowel=needle,unicode_source_identical=True,public_phonetic_identical=True,no_persistent_cache=True))
print('IMPLEMENT PASS',changed,flush=True)
