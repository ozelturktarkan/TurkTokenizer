mod search;mod search_state;mod search_json;mod search_metadata;
mod rule_values;mod rule_data;mod rule_transition;mod rule_context;mod rules;
mod surface;
mod lexicon;
mod raw;mod raw_props;mod codec;mod boundary;mod text_props;mod wire;mod math;mod tables;mod ranking;mod gate;mod unicode;mod features;mod numeric;
use std::fs::File;
use std::io::{self,Read,Write,BufReader,BufWriter};
use std::ffi::c_void;
use std::path::Path;
use wire::*;
#[repr(C)]
#[derive(Default)]
struct Counters{cb:u32,faults:u32,peak:usize,working:usize,peak_paged:usize,paged:usize,peak_nonpaged:usize,nonpaged:usize,commit:usize,peak_commit:usize}
#[link(name="kernel32")]
extern "system"{fn GetCurrentProcess()->*mut c_void;fn K32GetProcessMemoryInfo(handle:*mut c_void,data:*mut Counters,bytes:u32)->i32;}
fn memory<W:Write>(out:&mut W)->io::Result<()>{
    let mut c=Counters::default();c.cb=std::mem::size_of::<Counters>()as u32;let size=c.cb;
    if unsafe{K32GetProcessMemoryInfo(GetCurrentProcess(),&mut c,size)}==0{return Err(io::Error::last_os_error());}
    for n in [c.working,c.commit,c.peak]{out.write_all(&(n as u64).to_le_bytes())?;}out.flush()
}
fn limit(n:u32)->io::Result<usize>{if n>100000{return Err(io::Error::other("prototype batch bound"));}Ok(n as usize)}
fn run()->io::Result<()>{
    if !cfg!(target_endian="little"){return Err(io::Error::other("little endian required"));}
    let args:Vec<_>=std::env::args_os().collect();if args.len()!=6{return Err(io::Error::other("weights and tables directory required"));}
    let mut file=File::open(&args[1])?;if file.metadata()?.len()!=4194304{return Err(io::Error::other("weights dimensions"));}
    let mut weights=vec![0.0_f32;1048576];let bytes=unsafe{std::slice::from_raw_parts_mut(weights.as_mut_ptr()as *mut u8,4194304)};file.read_exact(bytes)?;
    if !weights.iter().all(|v|v.is_finite()){return Err(io::Error::other("nonfinite weights"));}
    let dir=Path::new(&args[2]);let mut freq=tables::Frequencies{words:tables::Table::open(&dir.join("words.bin"))?,paths:tables::Table::open(&dir.join("paths.bin"))?};
    let mut native_codec=codec::Codec::open(Path::new(&args[3]))?;let mut lex=lexicon::Store::open(Path::new(&args[4]))?;let mut surface=surface::Config::open(Path::new(&args[5]))?;let stdin=io::stdin();let stdout=io::stdout();let mut input=BufReader::new(stdin.lock());let mut out=BufWriter::new(stdout.lock());
    out.write_all(b"P79A23v1")?;memory(&mut out)?;
    loop{
        let cmd=u32_in(&mut input)?;
        match cmd{
            u32::MAX=>{memory(&mut out)?;break;},
            35..=37=>search::command(cmd,&mut input,&mut out,&mut lex,&mut surface)?,
            29..=34=>rules::command(cmd,&mut input,&mut out,&mut lex,&mut surface)?,
            1|3=>{
                let count=limit(u32_in(&mut input)?)?;let index=u32_in(&mut input)?as usize;let codec=u32_in(&mut input)?!=0;let paths=limit(u32_in(&mut input)?)?;
                let mut words=Vec::with_capacity(count);for _ in 0..count{words.push(text_in(&mut input)?);}
                let mut candidates=Vec::with_capacity(paths);
                for _ in 0..paths{
                    let key=text_in(&mut input)?;let preference=text_in(&mut input)?;let parts=codec::parts_in(&mut input)?;let encodable=codec && native_codec.encodable(&parts)?;let flags=u32_in(&mut input)?;
                    let first_surface=text_in(&mut input)?;let lexeme_id=text_in(&mut input)?;
                    let forced=if cmd==3{Some([f32::from_bits(u32_in(&mut input)?)as f64,f32::from_bits(u32_in(&mut input)?)as f64,f32::from_bits(u32_in(&mut input)?)as f64])}else{None};
                    candidates.push(ranking::Candidate{key,preference,encodable,flags,first_surface,lexeme_id,forced});
                }
                for p in &candidates{u32_out(&mut out,p.encodable as u32)?;}let r=ranking::rank(&words,index,&candidates,codec,&weights)?;
                u32_out(&mut out,r.ordered.len()as u32)?;
                for(j,scores)in &r.ordered{u32_out(&mut out,*j as u32)?;for s in scores{u32_out(&mut out,(*s as f32).to_bits())?;}}
                u32_out(&mut out,r.selected.map_or(u32::MAX,|j|j as u32))?;
                if let Some(selected)=r.selected{
                    f64_out(&mut out,r.ordered.iter().find(|(j,_)|*j==selected).unwrap().1[0])?;
                    u32_out(&mut out,r.margin.is_some()as u32)?;if let Some(v)=r.margin{f64_out(&mut out,v)?;}
                    f64_out(&mut out,r.probability)?;map_out(&mut out,&r.evidence)?;
                    u32_out(&mut out,r.conflicts.len()as u32)?;
                    for j in &r.conflicts{u32_out(&mut out,*j as u32)?;text_out(&mut out,&candidates[*j].lexeme_id)?;}
                }out.flush()?;
            },
            2=>{
                let raw=text_in(&mut input)?;let present=u32_in(&mut input)?!=0;let complete=u32_in(&mut input)?!=0;let encodable=u32_in(&mut input)?!=0;
                let decision=if present{
                    let key=text_in(&mut input)?;let count=u32_in(&mut input)?as usize;let margin=if u32_in(&mut input)?!=0{Some(f64_in(&mut input)?)}else{None};
                    let probability=f64_in(&mut input)?;let flags=u32_in(&mut input)?;let safety=u32_in(&mut input)?;
                    let evidence=if u32_in(&mut input)?!=0{Some(map_in(&mut input)?)}else{None};
                    Some(gate::Decision{key,count,margin,probability,flags,safety,evidence})
                }else{None};
                let a=gate::decide(&raw,decision.as_ref(),complete,encodable,&mut freq)?;
                text_out(&mut out,a.reason)?;u32_out(&mut out,a.accepted as u32)?;u32_out(&mut out,a.risk.is_some()as u32)?;
                if let Some(risk)=a.risk{
                    f64_out(&mut out,risk)?;u32_out(&mut out,a.threshold.is_some()as u32)?;if let Some(t)=a.threshold{f64_out(&mut out,t)?;}
                    f64_out(&mut out,a.logit)?;map_out(&mut out,&a.baseline)?;map_out(&mut out,&a.evidence)?;
                }out.flush()?;
            },
            4=>{
                let kind=u32_in(&mut input)?;let count=limit(u32_in(&mut input)?)?;let mut keys=Vec::new();for _ in 0..count{keys.push(text_in(&mut input)?);}
                for key in keys{
                    let value=if kind==0{freq.words.get(&key)?}else{freq.paths.get(&key)?};
                    u32_out(&mut out,value.is_some()as u32)?;if let Some(b)=value{bytes_out(&mut out,&b)?;}
                }out.flush()?;
            },
            5=>{
                let n=limit(u32_in(&mut input)?)?;let mut xs=Vec::new();for _ in 0..n{xs.push([f64_in(&mut input)?,f64_in(&mut input)?,f64_in(&mut input)?]);}
                for x in xs{for v in [math::exp(x[0]),math::log(x[1]),math::log1p(x[2])]{f64_out(&mut out,v)?;}}out.flush()?;
            },
            6=>{
                let n=limit(u32_in(&mut input)?)?;let mut strings=Vec::new();for _ in 0..n{strings.push(text_in(&mut input)?);}
                for s in strings{u32_out(&mut out,unicode::all_upper(&s)as u32)?;}out.flush()?;
            },
            7=>memory(&mut out)?,8..=13=>codec::command(cmd,&mut input,&mut out,&mut native_codec)?,14=>boundary::command(&mut input,&mut out)?,15=>{let n=limit(u32_in(&mut input)?)?;let mut cps=Vec::with_capacity(n);for _ in 0..n{cps.push(u32_in(&mut input)?);}for cp in cps{let c=char::from_u32(cp).ok_or_else(||io::Error::other("invalid scalar"))?;u32_out(&mut out,text_props::flags(c))?;text_out(&mut out,&text_props::casefold(&c.to_string()))?;}out.flush()?;},
            16..=19=>raw::command(cmd,&mut input,&mut out)?,20..=23=>lexicon::command(cmd,&mut input,&mut out,&mut lex)?,24..=28=>surface::command(cmd,&mut input,&mut out,&mut surface)?,_=>return Err(io::Error::other("unknown command"))
        }
    }Ok(())
}
fn main(){if let Err(e)=run(){eprintln!("P79: {e}");std::process::exit(2);}}
