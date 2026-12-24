from common import *
RUST=Path('C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe')
def command(name,args):
 with (BASE/'logs'/(name+'.log')).open('x',encoding='utf8') as log:r=subprocess.run([str(RUST),*args],cwd=BASE,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 if r.returncode:print((BASE/'logs'/(name+'.log')).read_text(encoding='utf8'),flush=True)
 assert r.returncode==0,name
opts=['--edition=2021','-C','opt-level=3','-C','panic=abort','-C','codegen-units=1']
for arm in ['fast','oracle']:
 config=['--cfg','suffix_oracle'] if arm=='oracle' else []
 lib=BASE/'bin'/('lib'+arm+'.rlib')
 command(arm+'-lib',[str(BASE/'src/engine/lib.rs'),'--crate-type','rlib','--crate-name','turktokenizer_p82',*opts,*config,'-o',str(lib)])
 command(arm+'-main',[str(BASE/'src/main.rs'),*opts,'--extern','turktokenizer_p82='+str(lib),'-o',str(BASE/'bin'/(arm+'.exe'))])
command('unit-build',[str(BASE/'src/engine/lib.rs'),'--test','--edition=2021','-C','opt-level=3','-o',str(BASE/'bin/unit.exe')])
with (BASE/'results/unit-console.log').open('x',encoding='utf8') as log:subprocess.run([str(BASE/'bin/unit.exe'),'suffix_filter::tests','--nocapture'],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
write(BASE/'results/build.json',dict(status='PASS',compiler=str(RUST),options=opts,oracle_cfg='suffix_oracle',binaries={p.name:sha(p) for p in (BASE/'bin').glob('*.exe')}))
print('BUILD AND PREFIX TESTS PASS',flush=True)
