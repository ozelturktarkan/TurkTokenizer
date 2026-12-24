from common import *
RUST=Path('C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe')
args=[str(RUST),str(BASE/'src/engine/lib.rs'),'--test','--edition=2021','-C','opt-level=3','-o',str(BASE/'bin/unit-r1.exe')]
with (BASE/'logs/unit-build-r1.log').open('x',encoding='utf8') as log:subprocess.run(args,cwd=BASE,stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
with (BASE/'results/unit-r1-console.log').open('x',encoding='utf8') as log:subprocess.run([str(BASE/'bin/unit-r1.exe'),'suffix_filter::tests','--nocapture'],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
write(BASE/'results/build.json',dict(status='PASS',compiler=str(RUST),options=['--edition=2021','-C','opt-level=3','-C','panic=abort','-C','codegen-units=1'],oracle_cfg='suffix_oracle',binaries={p.name:sha(p) for p in (BASE/'bin').glob('*.exe')},unit_pass_log='results/unit-r1-console.log',test_only_correction='results/test-correction.json',production_binaries_built_from_same_non_cfg_test_source=True))
print('CORRECTED UNIT CHECKS PASS',flush=True)
