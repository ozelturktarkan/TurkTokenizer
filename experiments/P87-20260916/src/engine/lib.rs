//! Python-free inference with the frozen P21 behavior contract.
mod search;mod search_state;mod search_json;mod search_metadata;
mod rule_values;mod rule_data;mod rule_transition;mod rule_context;mod rules;
mod surface;mod lexicon;mod raw;mod raw_props;mod codec;mod boundary;mod text_props;
mod wire;mod math;mod tables;mod ranking;mod gate;mod unicode;mod features;mod numeric;
pub mod json;mod projection;pub mod runtime;mod integrity;

pub use runtime::Runtime as Tokenizer;


pub mod paged_file;
