extern crate turktokenizer_p82 as p82;
fn require_send_sync<T:Send+Sync>(){}
fn main(){require_send_sync::<p82::Tokenizer>();}
