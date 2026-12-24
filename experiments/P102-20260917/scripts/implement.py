from common import *
p=BASE/'src/engine/json.rs';s=p.read_text(encoding='utf8')
old="""                    let c=self.text[self.at..].chars().next().unwrap();self.at+=c.len_utf8();out.push(c);"""
new="""                    // ASCII delimiters cannot occur inside a UTF8 continuation.
                    // Copy the unchanged span once; escape handling stays above.
                    let start=self.at;let bytes=self.text.as_bytes();
                    while self.at<bytes.len() && bytes[self.at]>=32 && bytes[self.at]!=b'"' && bytes[self.at]!=b'\\\\' {self.at+=1;}
                    out.push_str(&self.text[start..self.at]);"""
assert s.count(old)==1;s=s.replace(old,new);p.write_text(s,encoding='utf8')
assert s.replace(new,old,1)==(P100/'src/engine/json.rs').read_text(encoding='utf8')
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P100/'src/engine'/p.name))
assert changed==['json.rs']
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name!='json.rs'},only_unescaped_string_branch_changed=True,escape_number_container_and_serializer_code_unchanged=True,a1_ranker_gate_numeric_runtime_sources_unchanged=True,weights_sha256=sha(DATA/'weights-f32.bin'),hypothesis='Copy consecutive unescaped UTF8 bytes as one span rather than chars().next()/String::push per scalar. Stop only on ASCII quote, backslash or control; boundaries remain valid UTF8. Preserve original escape/surrogate/error rules.'))
