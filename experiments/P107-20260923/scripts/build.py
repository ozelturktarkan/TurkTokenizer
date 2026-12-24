from common import *
RUST=Path('C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe')
opts=['--edition=2021','-C','opt-level=3','-C','panic=abort','-C','codegen-units=1']
commands=[]
def build(name,args):
 command=[str(RUST),*args];commands.append(command)
 with (BASE/'logs'/(name+'.log')).open('x',encoding='utf8') as log:r=subprocess.run(command,cwd=BASE,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 if r.returncode:print((BASE/'logs'/(name+'.log')).read_text(encoding='utf8'),flush=True)
 assert r.returncode==0,name
lib=BASE/'bin/libfast.rlib'
build('fast-lib',[str(BASE/'src/engine/lib.rs'),'--crate-type','rlib','--crate-name','turktokenizer_p82',*opts,'-o',str(lib)])
build('fast-main',[str(BASE/'src/main.rs'),*opts,'--extern','turktokenizer_p82='+str(lib),'-o',str(BASE/'bin/fast.exe')])
build('send-sync',[str(BASE/'src/send_sync.rs'),*opts,'--extern','turktokenizer_p82='+str(lib),'-o',str(BASE/'bin/send-sync.exe')])
subprocess.run([str(BASE/'bin/send-sync.exe')],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
oracle=BASE/'bin/libphoneticoracle.rlib'
build('phonetic-oracle-lib',[str(BASE/'src/engine/lib.rs'),'--crate-type','rlib','--crate-name','turktokenizer_p82','--cfg','phonetic_oracle',*opts,'-o',str(oracle)])
build('phonetic-oracle-main',[str(BASE/'src/phonetic_oracle_main.rs'),*opts,'--extern','turktokenizer_p82='+str(oracle),'-o',str(BASE/'bin/phonetic-oracle.exe')])
write(BASE/'results/build.json',dict(status='PASS',commands=commands,binary_sha256=sha(BASE/'bin/fast.exe'),runtime_send_sync=True))
print('BUILD PASS',flush=True)
