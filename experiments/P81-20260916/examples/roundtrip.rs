use std::{io,path::Path};
use turktokenizer_p81::Tokenizer;
fn main()->io::Result<()>{
    let args:Vec<String>=std::env::args().collect();
    let data=args.get(1).map_or("data",String::as_str);
    let text=args.get(2).map_or("Çocuklar sessizce geldiler.",String::as_str);
    let mut tokenizer=Tokenizer::open(Path::new(data),8*1024*1024)?;
    let ids=tokenizer.encode(text)?;
    assert_eq!(tokenizer.decode(&ids)?,text);
    let (analysis,_)=tokenizer.analyze(text,false)?;
    let expected:Vec<u32>=analysis.get("input_ids").array().iter().map(|n|n.usize().unwrap() as u32).collect();
    assert_eq!(ids,expected);
    println!("{:?}",ids);
    Ok(())
}
