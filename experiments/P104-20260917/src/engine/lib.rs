//! Python-free inference with the frozen P21 behavior contract.
mod search;mod search_state;mod search_json;mod search_metadata;
mod rule_values;mod rule_data;mod rule_transition;mod rule_context;mod rules;
mod surface;mod lexicon;mod raw;mod raw_props;mod codec;mod boundary;mod text_props;
mod wire;mod math;mod tables;mod ranking;mod gate;mod unicode;mod features;mod numeric;
pub mod json;mod projection;pub mod runtime;mod integrity;

pub use runtime::Runtime as Tokenizer;


pub mod paged_file;

pub mod suffix_filter;

/// Research-only raw-search inspection, with the original frozen limit bounds.
pub fn diagnostic_search(rt:&mut Tokenizer,raw:&str,limits:[u32;3])->std::io::Result<(json::V,json::V)>{
 if limits[0]>20000||limits[1]>256||limits[2]>20{return Err(json::err("frozen search limit range"));}
 let(a,b)=search::search(raw,limits,&mut rt.provider.lex,&mut rt.provider.config)?;
 Ok((json::parse(&a)?,json::parse(&b)?))
}

#[cfg(node_oracle)]
pub fn diagnostic_node_reuse_checks()->[u64;4]{search_state::node_checks()}

mod rule_literal;
#[cfg(literal_oracle)]
pub fn diagnostic_literal_counts()->[u64;9]{rule_literal::counts()}
#[cfg(literal_oracle)]
pub fn diagnostic_literal_self_check()->[u64;4]{rule_literal::self_check()}
