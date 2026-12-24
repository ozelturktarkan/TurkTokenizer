from common import *
import datetime
RUST=Path('C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe');state_path=BASE.parent/'autonomous-state.json';started=datetime.datetime.now(datetime.timezone.utc).isoformat()
def state(phase,active=True):
 data=read(state_path);data.update(current_experiment=str(BASE),current_phase=phase,active_process=dict(driver_pid=os.getpid(),started_utc=started) if active else None,next_action='P90 measure warm-path allocations and CRC work before choosing change',updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());tmp=state_path.with_suffix('.new');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,state_path)
def command(name,args):
 with (BASE/'logs'/(name+'.log')).open('x',encoding='utf8') as log:r=subprocess.run([str(RUST),*args],cwd=BASE,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 if r.returncode:print((BASE/'logs'/(name+'.log')).read_text(encoding='utf8'),flush=True)
 assert r.returncode==0,name
try:
 assert read(P89/'release-receipt.json')['engineering']=='PASS'
 state('P90 profile build')
 opts=['--edition=2021','-C','opt-level=3','-C','panic=abort','-C','codegen-units=1'];lib=BASE/'bin/libprofile.rlib'
 state('P90 same-compiler P88 rebuild control')
 oldlib=BASE/'bin/libp88-rebuilt.rlib'
 command('p88-rebuild-lib',[str(P88/'src/engine_fast/lib.rs'),'--crate-type','rlib','--crate-name','turktokenizer_p82',*opts,'-o',str(oldlib)])
 command('p88-rebuild-main',[str(P88/'src/main.rs'),*opts,'--extern','turktokenizer_p82='+str(oldlib),'-o',str(BASE/'bin/p88-rebuilt.exe')])
 with (BASE/'results/control-console.log').open('x',encoding='utf8') as log:subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts/control.py')],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
 state('P90 profile build')
 command('profile-lib',[str(BASE/'src/profile/lib.rs'),'--crate-type','rlib','--crate-name','turktokenizer_p82',*opts,'-o',str(lib)])
 command('profile-main',[str(BASE/'src/profile_main.rs'),*opts,'--extern','turktokenizer_p82='+str(lib),'-o',str(BASE/'bin/profile.exe')])
 state('P90 diagnostic profile')
 with (BASE/'results/profile-console.log').open('x',encoding='utf8') as log:subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts/profile.py')],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
 write(BASE/'results/profile-build.json',dict(status='PASS',p89_receipt_sha256=sha(P89/'release-receipt.json'),binary_sha256=sha(BASE/'bin/profile.exe'),sources={p.name:sha(p) for p in (BASE/'src/profile').glob('*.rs')}))
 state('P90 profiling complete; inspect and choose exact warm-path optimization',False)
 print('P90 PROFILE PASS',flush=True)
except BaseException as e:
 state('P90 profile diagnosis needed: '+repr(e),False);raise
