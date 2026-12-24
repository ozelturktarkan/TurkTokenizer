from common import *
p=BASE/'src/engine/json.rs';s=p.read_text(encoding='utf8')
start=s.index('    pub fn dump_with_spaces(');end=s.index('    pub fn retained_bytes(',start)
old=s[start:end]
new="""    pub fn dump_with_spaces(&self, spaces: bool) -> String {
        let mut out=String::new();self.dump_into(&mut out,spaces);out
    }
    // Container assembly shares one output buffer. Escaping and number spelling
    // are unchanged; String capacities are still counted by the existing cache.
    fn dump_into(&self, out: &mut String, spaces: bool) {
        let comma=if spaces {", "}else{","};let colon=if spaces {": "}else{":"};
        match self {
            V::Null=>out.push_str("null"),
            V::Bool(b)=>out.push_str(if *b {"true"}else{"false"}),
            V::Number(s)=>out.push_str(s),
            V::String(s)=>out.push_str(&crate::search_json::quote(s)),
            V::Array(xs)=>{
                out.push('[');
                for (i,v) in xs.iter().enumerate(){if i>0{out.push_str(comma);}v.dump_into(out,spaces);}
                out.push(']');
            },
            V::Object(m)=>{
                out.push('{');
                for (i,(k,v)) in m.iter().enumerate(){
                    if i>0{out.push_str(comma);}out.push_str(&crate::search_json::quote(k));out.push_str(colon);v.dump_into(out,spaces);
                }
                out.push('}');
            },
        }
    }
"""
s=s[:start]+new+s[end:];p.write_text(s,encoding='utf8')
assert s.replace(new,old,1)==(P98/'src/engine/json.rs').read_text(encoding='utf8')
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if sha(p)!=sha(P98/'src/engine'/p.name))
assert changed==['json.rs']
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,unchanged_files={p.name:sha(p) for p in (BASE/'src/engine').glob('*.rs') if p.name!='json.rs'},only_json_dump_methods_changed=True,parser_and_string_escape_unchanged=True,a1_ranker_gate_numeric_runtime_sources_unchanged=True,weights_sha256=sha(DATA/'weights-f32.bin'),hypothesis='Replace recursive container intermediate String/Vec/join assembly with one output buffer. Leaves use unchanged escaping/number text. Exact compact/spaced bytes required. Allocation capacity may change and existing cache accounts actual capacities; budgets unchanged.'))
