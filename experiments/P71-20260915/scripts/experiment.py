"""P71 numerical-core prototype. Run only after P70 closes out."""
import os,sys,json,hashlib,subprocess,struct,statistics
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
SOURCE=Path("C:/TurkTokenizer")
P70=BASE.parent/"P70-20260915"
RUST=Path("C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe")
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1")
def sha(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding="utf-8-sig"))
def write(path,value):
    with Path(path).open("x",encoding="utf8") as f:json.dump(value,f,ensure_ascii=False,indent=2)
def main():
    assert (P70/"release-receipt.json").exists(),"P70 must finish before compile or numerical tests"
    prior=read(P70/"release-receipt.json")
    for name,digest in prior["experiment_files_sha256"].items():assert sha(P70/name)==digest,name
    sys.path[:0]=[str(SOURCE),str(SOURCE/".deps-s06"),str(SOURCE/"training_controls/architecture_p59")]
    import numpy as np
    from p59_support import CASES,object_digest
    gate=read(SOURCE/"results_architecture_p21/admission-model.json")
    model_dir=SOURCE/gate["ranker_model_directory"];meta=read(model_dir/"manifest.json");weights_path=model_dir/"weights.npy"
    assert sha(weights_path)==meta["weights_sha256"]
    weights=np.load(weights_path,allow_pickle=False)
    assert weights.dtype==np.dtype("<f4") and weights.shape==(1048576,) and np.isfinite(weights).all()
    raw=BASE/"data"/"weights-f32.bin"
    with raw.open("xb") as f:f.write(weights.tobytes())
    executable=BASE/"bin"/"score_core_v1.exe"
    arguments=[str(RUST),str(BASE/"src/score_core.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(executable)]
    rust_version=subprocess.check_output([str(RUST),"--version","--verbose"],text=True)
    for source_file, saved_name in ((BASE/"src/score_core.rs","frozen-score-core-v1.rs"),(Path(__file__),"frozen-experiment-v1.py")):
        with (BASE/"data"/saved_name).open("xb") as frozen:frozen.write(source_file.read_bytes())
    write(BASE/"protocol-v1.json",dict(stage="P71",scope="Native A3 float32 summation component only; Python still prepares features and verifies results. Not the complete tokenizer.",
        sources_sha256={str(BASE/"src/score_core.rs"):sha(BASE/"src/score_core.rs"),str(Path(__file__)):sha(__file__)},
        a1_contract_id=read(P70/"summary.json")["a1_contract_id"],p70_receipt_sha256=sha(P70/"release-receipt.json"),weights_npy_sha256=sha(weights_path),weights_raw_sha256=sha(raw),
        model_manifest_sha256=sha(model_dir/"manifest.json"),python=sys.version,numpy=np.__version__,rust=rust_version,
        compiler_arguments=arguments,feature_count_max=8192,
        numerical_reference="https://github.com/numpy/numpy/blob/v1.26.4/numpy/core/src/umath/loops_utils.h.src",
        requirement="Each total/local/context float32 result bit must match original NumPy 1.26.4 with original P21 weights.",
        no_model_or_feature_changes=True,no_full_tokenizer_under_10_claim=True,no_working_set_trim=True))
    with (BASE/"logs"/"compile-v1.log").open("x",encoding="utf8") as log:
        result=subprocess.run(arguments,env=os.environ,cwd=BASE,stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    assert result.returncode==0,"Rust compile failed; see preserved compile-v1.log"
    vectors=[];case_records=[]
    def expected(indices):
        return [struct.unpack("<I",struct.pack("<f",float(weights[ix].sum())))[0] for ix in
            (indices,[x for x in indices if x<524288],[x for x in indices if x>=524288])]
    def add(indices,kind):
        indices=[int(x) for x in indices]
        assert indices==sorted(set(indices)) and len(indices)<=8192
        vectors.append(dict(indices=indices,expected=expected(indices),kind=kind))
    # Deterministic edge lengths and random subsets of unchanged model weights.
    rng=np.random.default_rng(71)
    lengths=list(range(33))+[63,64,65,127,128,129,255,256,257,511,512,513,1023,1024,1025,2047,2048,2049,4095,4096,4097,8191,8192]
    for size in lengths:
        for region in ("local","context","mixed"):
            limit=1048576 if region=="mixed" else 524288
            ix=np.sort(rng.choice(limit,size=size,replace=False))
            if region=="context":ix=ix+524288
            add(ix,"boundary-"+region)
    for _ in range(500):
        size=int(rng.integers(0,2049))
        add(np.sort(rng.choice(1048576,size=size,replace=False)),"random-model-subset")
    # Capture real features from every candidate scored in the established 12 cases.
    import optimized_p68
    model=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0))
    ranker=model._engine.ranker;original=ranker.score
    feature_fn=model._p68_scopes[1]["features"]
    def capture(words,index,paths):
        scores=original(words,index,paths)
        for path,score in zip(paths,scores):
            ix=feature_fn(words,index,path,ranker.layout)
            bits=expected(ix)
            assert bits[0]==struct.unpack("<I",struct.pack("<f",score))[0]
            add(ix,"actual-p21-candidate")
        return scores
    ranker.score=capture
    for text in CASES:
        before=len(vectors);result=model.analyze_sentence(text)
        assert model.decode(result["input_ids"]).encode("utf8")==text.encode("utf8")
        case_records.append(dict(text=text,result_sha256=object_digest(result),candidate_vectors=len(vectors)-before))
    ranker.score=original;assert model.verify_integrity();model.close()
    with (BASE/"data"/"vectors-v1.jsonl").open("x",encoding="utf8") as f:
        for vector in vectors:f.write(json.dumps(vector)+"\n")
    write(BASE/"results/reference-cases.json",case_records)
    assert sha(raw)==read(BASE/"protocol-v1.json")["weights_raw_sha256"]
    process=subprocess.Popen([str(executable),str(raw)],cwd=BASE,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        env=os.environ,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    def take(count):
        value=process.stdout.read(count)
        assert len(value)==count,(process.poll(),process.stderr.read().decode(errors="replace"))
        return value
    assert take(8)==b"P71A3v1\0"
    unpack_memory=lambda b:dict(zip(("rss_bytes","private_bytes","peak_rss_bytes"),struct.unpack("<QQQ",b)))
    loaded=unpack_memory(take(24));mismatches=[];kinds={}
    for i,vector in enumerate(vectors):
        ids=vector["indices"]
        process.stdin.write(struct.pack("<I",len(ids))+struct.pack("<"+str(len(ids))+"I",*ids));process.stdin.flush()
        actual=list(struct.unpack("<III",take(12)))
        if actual!=vector["expected"]:mismatches.append(dict(index=i,kind=vector["kind"],expected=vector["expected"],actual=actual))
        kinds[vector["kind"]]=kinds.get(vector["kind"],0)+1
    process.stdin.write(struct.pack("<I",0xffffffff));process.stdin.flush()
    end=unpack_memory(take(24));process.stdin.close();returncode=process.wait()
    stderr=process.stderr.read().decode(errors="replace")
    status="PASS" if not mismatches and returncode==0 else "FAIL"
    result=dict(stage="P71",status=status,vectors=len(vectors),scalar_sums=3*len(vectors),kinds=kinds,mismatches=mismatches,
        original_model_weights_unchanged=True,loaded=loaded,final=end,returncode=returncode,stderr=stderr,
        component_peak_under_10_mib=end["peak_rss_bytes"]<10*2**20,
        full_tokenizer_under_10_mib_achieved=False,
        scope="Only the native numerical core and all 4 MiB P21 weights are in this measured process. Candidate generation, feature extraction, A2 and encoding are not implemented here; the Python verifier is separate. This is not a full tokenizer memory claim.",
        binary_sha256=sha(executable),no_working_set_trim=True)
    write(BASE/"results/numeric-core-v1.json",result)
    print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)
    assert status=="PASS","Numerical mismatch preserved; do not present as an accepted core"
    report=f"""# P71 — Python dışı A3 toplama çekirdeği

Sayısal kontrol: **PASS**. {len(vectors)} özellik dizisinin toplam/yerel/bağlam skorları için **{3*len(vectors)} float32 sonuç** NumPy 1.26.4 ile bit düzeyinde aynı.

Bu prototip yalnız A3 ağırlık toplamasını yapar. Aday üretimi, özellik çıkarımı, A2 kararı ve kodlama henüz bu yürütücüye taşınmadı. Tam tokenizer için 10 MiB hedefi henüz sağlanmadı.

## Ölçüm

Native süreç özgün P21 ağırlıklarının tamamını (4 MiB) içerir. Yükleme RSS'i {loaded['rss_bytes']/2**20:.3f} MiB; son RSS {end['rss_bytes']/2**20:.3f} MiB; süreç tepe RSS'i {end['peak_rss_bytes']/2**20:.3f} MiB. Tepe özelinde çekirdek <10 MiB: {result['component_peak_under_10_mib']}. Çalışma kümesi zorla boşaltılmadı.

Python doğrulayıcı, aday üretimi ve özellik hazırlama bu çekirdek ölçümüne dahil değildir; bunlar tam motorun parçalarıdır. Bu sayı P70/P69 tam tokenizer RSS'iyle eşdeğer kapsamda değildir.

## Eşitlik kanıtı

Özgün modeldeki float32 ağırlıkları aynen kullanıldı. Sınır uzunlukları, yerel/bağlamsal indeksler, 500 deterministik rastgele altküme ve mevcut 12 özel durumdaki bütün puanlanan adayların gerçek özellik dizileri karşılaştırıldı. Her vektörde toplam, yerel ve bağlam toplamları ayrı kontrol edildi.

Toplama düzeni [NumPy 1.26.4 kaynağı](https://github.com/numpy/numpy/blob/v1.26.4/numpy/core/src/umath/loops_utils.h.src) incelenerek ayrı Rust kodunda uygulandı. Model veya özellik değerleri değiştirilmedi. Bu bileşen P21/P68/P70 girişlerine kurulmadı.

Protokol, derleyici komutu/sürümü, ham ağırlık özeti, bütün giriş dizileri ve sonuç kaydı bu klasördedir. Çalıştırıcı dosya özetlerini doğrular; prototipin tek başına dağıtım paketi olduğu iddia edilmez.

## Devam

Tam motoru 10 MiB altına taşımak için kalan bileşenleri aynı aday/puan/ID sözleşmesiyle ekle. Bir sonraki iş A3 özellik çıkarımını native olarak doğrulamak olabilir; bu deneyin sayısal çekirdeğini sebepsiz yeniden yazma veya testlerini tekrar çalıştırma. Yeni çalışmalar V: üzerinde, yeni deney kaydıyla sürer.
"""
    with (BASE/"P71-NATIVE-CEKIRDEK-RAPORU.md").open("x",encoding="utf8") as f:f.write(report)
    note=f"""# P71 devam noktası

P70 tam tokenizer raporu ../P70-20260915/P70-BELLEK-RAPORU.md konumunda.
P71 yalnız A3 float32 toplama çekirdeğini Rust'ta doğruladı; tam tokenizer değildir.
{len(vectors)} özellik dizisi / {3*len(vectors)} toplam-yerel-bağlam sonucu NumPy 1.26.4 ile bit düzeyinde eşleşti.
Çekirdek son RSS {end['rss_bytes']/2**20:.3f} MiB; tepe {end['peak_rss_bytes']/2**20:.3f} MiB. Bütün 4 MiB ağırlıklar bu süreçte.
Aday üretimi, özellik çıkarımı, A2 ve kodlama henüz native yürütücüde değil; tam 10 MiB hedefi açık.
P21/P67 seçimi ve bütün eski makbuzlar sabit. P71 mevcut motora kurulmadı.
Sonraki adım: özgün A3 özellik çıkarımını native olarak doğrulamak; sonra diğer katmanlarla aynı sözleşmede birleştirmek.
P70/P71 bitmiş deneylerini sebepsiz yeniden başlatma; yeni iş V:/TurkTokenizer/Deneyler altında yeni kayıtta ilerlesin.
"""
    with (BASE/"DEVAM-NOKTASI-P71.md").open("x",encoding="utf8") as f:f.write(note)
    files=[p for p in BASE.rglob("*") if p.is_file() and p.name!="release-receipt.json"]
    write(BASE/"release-receipt.json",dict(stage="P71",files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in sorted(files)},
        p70_receipt_sha256=sha(P70/"release-receipt.json"),full_tokenizer_target_achieved=False))
if __name__=="__main__":main()



