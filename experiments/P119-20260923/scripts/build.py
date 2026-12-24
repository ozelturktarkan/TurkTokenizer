from common import *
RUST=Path('C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe')
opts=['--edition=2021','-C','opt-level=3','-C','panic=abort','-C','codegen-units=1'];commands=[]
old=read(PREV/'release-receipt.json');assert old['status']=='COMPLETE' and old['engineering']=='PASS'
for rel,h in old['files_sha256'].items():assert sha(PREV/rel)==h,rel
for path,h in old['external_files_sha256'].items():assert sha(path)==h,path
restored={}
for e in reversed(read(BASE/'source-edits.json')):
 f=e['file'];t=restored.get(f,(BASE/'src'/f).read_text(encoding='utf8'))
 assert t.count(e['new'])==1,(f,e['new']);restored[f]=t.replace(e['new'],e['old'])
for f,t in restored.items():assert t==(PREV/'src'/f).read_text(encoding='utf8'),f
new={'engine/transition_keys.rs'}
for p in (BASE/'src').rglob('*.rs'):
 f=p.relative_to(BASE/'src').as_posix()
 if f not in restored and f not in new:assert sha(p)==sha(PREV/'src'/f),f
write(BASE/'results/source-scope.json',dict(status='PASS',modified_files=sorted(restored),new_files=sorted(new),all_other_sources_identical=True,original_possible_preserved=True))
idx=sha(BASE.parent/'P111-20260923/data/lookup-index.bin');assert idx=='f142b4051e635f6f9f8f8fbf9b18f7db9a8a2ef99dbe4e8612be46c7da65f241'
os.environ['P111_LOOKUP_SHA256']=idx
def build(name,args):
 command=[str(RUST),*args];commands.append(command)
 with (BASE/'logs'/(name+'.log')).open('x',encoding='utf8') as f:r=subprocess.run(command,cwd=BASE,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 if r.returncode:print((BASE/'logs'/(name+'.log')).read_text(encoding='utf8'),flush=True)
 assert r.returncode==0,name
build('selftest',[str(BASE/'src/engine/lib.rs'),'--test','--cfg','lookup_index','--cfg','suffix_plan','--cfg','candidate_profile','--cfg','allowed_rules','--cfg','allowed_rules_oracle','--cfg','allowed_rules_audit','--cfg','transition_keys','--cfg','transition_keys_oracle','--edition=2021','-C','opt-level=3','-o',str(BASE/'bin/selftest.exe')])
tests=[]
for test in ['suffix_filter::','candidate_profile::tests::','allowed_rules::tests::','transition_keys::tests::']:
 r=subprocess.run([str(BASE/'bin/selftest.exe'),test,'--test-threads=1','--nocapture'],capture_output=True,text=True,encoding='utf8',creationflags=subprocess.CREATE_NO_WINDOW);assert r.returncode==0,(r.stdout,r.stderr)
 tests.append(dict(filter=test,stdout=r.stdout,stderr=r.stderr))
write(BASE/'results/rust-selftest.json',dict(status='PASS',tests=tests))
arms={'baseline':['suffix_plan','allowed_rules'],'candidate':['suffix_plan','allowed_rules','transition_keys'],'profile':['suffix_plan','allowed_rules','allowed_rules_audit','candidate_profile','transition_keys','transition_keys_audit'],'baseline_profile':['suffix_plan','allowed_rules','allowed_rules_audit','candidate_profile'],'oracle':['suffix_plan','suffix_plan_oracle','allowed_rules','allowed_rules_oracle','allowed_rules_audit','transition_keys','transition_keys_oracle'],'suffix_oracle':['suffix_plan','allowed_rules','suffix_oracle','transition_keys']}
assert set(arms['candidate'])-set(arms['baseline'])=={'transition_keys'}
assert not {'candidate_profile','allowed_rules_audit','allowed_rules_oracle','suffix_plan_oracle','suffix_oracle','rule_sample','transition_keys_audit','transition_keys_oracle'}&set(arms['candidate'])
for arm,extra in arms.items():
 cfg=['--cfg','lookup_index']+sum((['--cfg',x] for x in extra),[]);lib=BASE/'bin'/('lib'+arm+'.rlib')
 build(arm+'-lib',[str(BASE/'src/engine/lib.rs'),'--crate-type','rlib','--crate-name','turktokenizer_p82',*cfg,*opts,'-o',str(lib)])
 build(arm+'-main',[str(BASE/'src/main.rs'),*cfg,*opts,'--extern','turktokenizer_p82='+str(lib),'-o',str(BASE/'bin'/(arm+'.exe'))])
build('send-sync',[str(BASE/'src/send_sync.rs'),*opts,'--extern','turktokenizer_p82='+str(BASE/'bin/libcandidate.rlib'),'-o',str(BASE/'bin/send-sync.exe')])
subprocess.run([str(BASE/'bin/send-sync.exe')],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
write(BASE/'results/build.json',dict(status='PASS',commands=commands,rustc_version=subprocess.check_output([str(RUST),'--version'],text=True).strip(),runtime_send_sync=True,index_sha256=idx,binaries={a:dict(sha256=sha(BASE/'bin'/(a+'.exe')),bytes=(BASE/'bin'/(a+'.exe')).stat().st_size) for a in arms}))
print('BUILD PASS',flush=True)
