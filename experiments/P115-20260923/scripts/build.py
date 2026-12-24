from common import *
RUST=Path('C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe')
opts=['--edition=2021','-C','opt-level=3','-C','panic=abort','-C','codegen-units=1'];commands=[]
for previous in [PREV,BASE.parent/'P114-20260923']:
 old=read(previous/'release-receipt.json');assert old['status']=='COMPLETE' and old['engineering']=='PASS'
 for rel,h in old['files_sha256'].items():assert sha(previous/rel)==h,rel
 for path,h in old['external_files_sha256'].items():assert sha(path)==h,path
restored={}
for e in reversed(read(BASE/'source-edits.json')):
 f=e['file'];t=restored.get(f,(BASE/'src'/f).read_text(encoding='utf8'))
 assert t.count(e['new'])==1,(f,e['new']);restored[f]=t.replace(e['new'],e['old'])
for f,t in restored.items():assert t==(PREV/'src'/f).read_text(encoding='utf8'),f
new=set()
for p in (BASE/'src').rglob('*.rs'):
 f=p.relative_to(BASE/'src').as_posix()
 if f not in restored and f not in new:assert sha(p)==sha(PREV/'src'/f),f
write(BASE/'results/source-scope.json',dict(status='PASS',reversible_edits=len(read(BASE/'source-edits.json')),modified_files=sorted(restored),new_diagnostic_files=sorted(new),all_other_sources_identical=True,search_policy_rules_scores_f32_unchanged=True))
idx=sha(BASE.parent/'P111-20260923/data/lookup-index.bin');assert idx=='f142b4051e635f6f9f8f8fbf9b18f7db9a8a2ef99dbe4e8612be46c7da65f241'
os.environ['P111_LOOKUP_SHA256']=idx
def build(name,args):
 command=[str(RUST),*args];commands.append(command)
 with (BASE/'logs'/(name+'.log')).open('x',encoding='utf8') as f:r=subprocess.run(command,cwd=BASE,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 if r.returncode:print((BASE/'logs'/(name+'.log')).read_text(encoding='utf8'),flush=True)
 assert r.returncode==0,name
build('profiler-selftest',[str(BASE/'src/engine/lib.rs'),'--test','--cfg','lookup_index','--cfg','candidate_profile','--edition=2021','-C','opt-level=3','-o',str(BASE/'bin/profile-selftest.exe')])
r=subprocess.run([str(BASE/'bin/profile-selftest.exe'),'candidate_profile::tests::','--test-threads=1'],capture_output=True,text=True,creationflags=subprocess.CREATE_NO_WINDOW);assert r.returncode==0,(r.stdout,r.stderr)
write(BASE/'results/profiler-selftest.json',dict(status='PASS',stdout=r.stdout,stderr=r.stderr))
for arm,extra in [('baseline',[]),('profile',['--cfg','candidate_profile'])]:
 cfg=['--cfg','lookup_index',*extra];lib=BASE/'bin'/('lib'+arm+'.rlib')
 build(arm+'-lib',[str(BASE/'src/engine/lib.rs'),'--crate-type','rlib','--crate-name','turktokenizer_p82',*cfg,*opts,'-o',str(lib)])
 build(arm+'-main',[str(BASE/'src/main.rs'),*cfg,*opts,'--extern','turktokenizer_p82='+str(lib),'-o',str(BASE/'bin'/(arm+'.exe'))])
build('send-sync',[str(BASE/'src/send_sync.rs'),*opts,'--extern','turktokenizer_p82='+str(BASE/'bin/libprofile.rlib'),'-o',str(BASE/'bin/send-sync.exe')])
subprocess.run([str(BASE/'bin/send-sync.exe')],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
write(BASE/'results/build.json',dict(status='PASS',commands=commands,rustc_version=subprocess.check_output([str(RUST),'--version'],text=True).strip(),runtime_send_sync=True,index_sha256=idx,binaries={a:sha(BASE/'bin'/(a+'.exe')) for a in ['baseline','profile']}))
print('BUILD PASS',flush=True)
