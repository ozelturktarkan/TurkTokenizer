from common import *
import datetime
RUST=Path('C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe')
opts=['--edition=2021','-C','opt-level=3','-C','panic=abort','-C','codegen-units=1']
commands=[]
# Preserve and verify completed history before any build or model derivation.
for old in [PREV,BASE.parent/'P110-20260923']:
 r=read(old/'release-receipt.json');assert r['status']=='COMPLETE' and r['engineering']=='PASS'
 for rel,h in r['files_sha256'].items():assert sha(old/rel)==h,(old,rel)
 for path,h in r['external_files_sha256'].items():assert sha(path)==h,path
changed=sorted(p.name for p in (BASE/'src/engine').glob('*.rs') if not (PREV/'src/engine'/p.name).exists() or sha(p)!=sha(PREV/'src/engine'/p.name))
assert changed==['codec.rs','lib.rs','lookup_index.rs'],changed
# Precisely reversible source edits; all semantics beyond lookup are unchanged.
a=(BASE/'src/engine/codec.rs').read_text(encoding='utf8')
a=a.replace('\n#[cfg(not(lookup_index))] use crate::tables::Table as Lookup;\n#[cfg(lookup_index)] use crate::lookup_index::Lookup;','')
a=a.replace('lookup:Lookup','lookup:crate::tables::Table')
assert a==(PREV/'src/engine/codec.rs').read_text(encoding='utf8')
assert (BASE/'src/engine/lib.rs').read_text(encoding='utf8').removesuffix('\n#[cfg(lookup_index)] pub mod lookup_index;\n')==(PREV/'src/engine/lib.rs').read_text(encoding='utf8')
main=(BASE/'src/main.rs').read_text(encoding='utf8')
main=main.replace(' #[cfg(lookup_profile)]\n "lookup_profile"=>Ok(V::Array(p82::lookup_index::profile().iter().map(|x|n(*x as usize)).collect())),\n','')
assert main==(PREV/'src/main.rs').read_text(encoding='utf8')
for name in ['mapped_hybrid.rs','send_sync.rs']:assert sha(BASE/'src'/name)==sha(PREV/'src'/name)
write(BASE/'results/source-scope.json',dict(status='PASS',changed=changed,unchanged_engine_files=len(list((PREV/'src/engine').glob('*.rs')))-2,codec_changes_reversible=True,all_search_rank_f32_rule_unicode_sources_unchanged=True))
def build(name,args):
 command=[str(RUST),*args];commands.append(command)
 with (BASE/'logs'/(name+'.log')).open('x',encoding='utf8') as log:r=subprocess.run(command,cwd=BASE,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 if r.returncode:print((BASE/'logs'/(name+'.log')).read_text(encoding='utf8'),flush=True)
 assert r.returncode==0,name
build('lookup-tool',[str(BASE/'src/lookup_tool.rs'),'--cfg','lookup_tests',*opts,'-o',str(BASE/'bin/lookup-tool.exe')])
result=subprocess.run([str(BASE/'bin/lookup-tool.exe'),'build',str(DATA/'codec/lookup.bin'),str(BASE/'data/lookup-index.bin')],capture_output=True,text=True,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
j=json.loads(result.stdout);assert j['entries']==342815 and j['slots']==524288 and j['index_bytes']==4194368
j['source_sha256']=sha(DATA/'codec/lookup.bin');j['index_sha256']=sha(BASE/'data/lookup-index.bin')
write(BASE/'results/index-build.json',j)
os.environ['P111_LOOKUP_SHA256']=j['index_sha256']
for arm,cfg in [('baseline',[]),('fast',['--cfg','lookup_index']),('profile',['--cfg','lookup_index','--cfg','lookup_profile'])]:
 lib=BASE/'bin'/('lib'+arm+'.rlib')
 build(arm+'-lib',[str(BASE/'src/engine/lib.rs'),'--crate-type','rlib','--crate-name','turktokenizer_p82',*cfg,*opts,'-o',str(lib)])
 build(arm+'-main',[str(BASE/'src/main.rs'),*cfg,*opts,'--extern','turktokenizer_p82='+str(lib),'-o',str(BASE/'bin'/(arm+'.exe'))])
 if arm=='fast':
  build('send-sync',[str(BASE/'src/send_sync.rs'),*opts,'--extern','turktokenizer_p82='+str(lib),'-o',str(BASE/'bin/send-sync.exe')])
  subprocess.run([str(BASE/'bin/send-sync.exe')],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
write(BASE/'results/build.json',dict(status='PASS',commands=commands,rustc_version=subprocess.check_output([str(RUST),'--version'],text=True).strip(),runtime_send_sync=True,index_sha256_compile_env=j['index_sha256'],binaries={arm:sha(BASE/'bin'/(arm+'.exe')) for arm in ['baseline','fast','profile']},baseline_scope='Same P108 source with only cfg-disabled instrumentation/import indirection; rebuilt with identical toolchain and flags. P108 original retained separately.'))
print('BUILD AND INDEX PASS',flush=True)
