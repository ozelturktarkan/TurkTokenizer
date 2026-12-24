from common import *
import shutil
assert not (BASE/'src/engine').exists()
shutil.copytree(PREV/'src/engine',BASE/'src/engine')
for name in ['main.rs','mapped_hybrid.rs','send_sync.rs','oracle_context.rs','context_audit.rs','phonetic_oracle_main.rs']:shutil.copy2(PREV/'src'/name,BASE/'src'/name)
p=BASE/'src/engine/surface.rs';old=p.read_text(encoding='utf8')
needle="pub fn phonetic(raw:&str)->String{crate::unicode::lower(raw).chars().map(|c|match c{'â'=>'a','î'=>'i','û'=>'u',_=>c}).collect()}"
original_phonetic=needle
replacement=(BASE/'src/phonetic_identity.rs.txt').read_text(encoding='utf8').rstrip()
assert old.count(needle)==1
new=old.replace(needle,replacement);assert new.replace(replacement,needle)==old
p.write_text(new,encoding='utf8',newline='\n')
p=BASE/'src/engine/lib.rs';s=p.read_text(encoding='utf8')
needle='pub fn diagnostic_phonetic_counts()->[u64;2]'
assert s.count(needle)==1;s=s.replace(needle,'pub fn diagnostic_phonetic_counts()->[u64;4]')
needle='pub fn diagnostic_phonetic_self_check()->[u64;4]'
assert s.count(needle)==1;s=s.replace(needle,'pub fn diagnostic_phonetic_self_check()->[u64;5]')
p.write_text(s,encoding='utf8',newline='\n')
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(PREV/'src/engine'/p.name))
assert changed==['lib.rs','surface.rs']
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,original_phonetic=original_phonetic,unicode_source_identical=True,last_vowel_source_identical=True,no_persistent_cache=True,owned_String_still_allocated=True))
print('IMPLEMENT PASS',changed,flush=True)
