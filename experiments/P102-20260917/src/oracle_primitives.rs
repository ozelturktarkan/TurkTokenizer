// Exact quote/float source extracted from frozen P98 search_json.rs.
pub fn quote(s:&str)->String{
 let mut o=String::with_capacity(s.len()+2);o.push('"');
 for c in s.chars(){match c{'"'=>o.push_str("\\\""),'\\'=>o.push_str("\\\\"),'\n'=>o.push_str("\\n"),'\r'=>o.push_str("\\r"),'\t'=>o.push_str("\\t"),'\u{8}'=>o.push_str("\\b"),'\u{c}'=>o.push_str("\\f"),c if (c as u32)<32=>{use std::fmt::Write;write!(o,"\\u{:04x}",c as u32).unwrap();},_=>o.push(c)}}o.push('"');o
}
pub fn float(x:f64)->String{let s=x.to_string();if s.contains('.')||s.contains('e'){s}else{format!("{s}.0")}}
