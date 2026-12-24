from pathlib import Path
import collections,datetime,hashlib,json,os,statistics,subprocess,sys,traceback
from diagnostics import run_contract,NATIVE_PAIRS,check_witnesses
BASE=Path(__file__).resolve().parents[1]
ROOT=Path("C:/TurkTokenizer")
PREV=BASE.parent/"P119-20260923"
DATA=BASE.parent/"P81-20260916/data"
BPE=BASE.parent/"P84-20260916/data/bpe.bin"
INDEX=BASE.parent/"P111-20260923/data/lookup-index.bin"
STATE=BASE.parent/"autonomous-state.json"
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def write(p,x):
    Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding="utf8")
def sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def state(phase,active):
    x=read(STATE);x.update(status="MANUAL",current_experiment=str(BASE),current_phase=phase,
        active_process=dict(driver_pid=os.getpid(),started_utc=started) if active else None,
        continuation_mode="manual_single_experiment",next_action="Review the one P128 engineering experiment; no automatic new experiment",updated_utc=now())
    tmp=STATE.with_suffix(".p128.tmp");write(tmp,x);os.replace(tmp,STATE)
def verify_frozen():
    old=read(PREV/"release-receipt.json")
    assert old["status"]=="COMPLETE" and old["engineering"]=="PASS"
    for rel,h in old["files_sha256"].items():assert sha(PREV/rel)==h,rel
    for p,h in old["external_files_sha256"].items():assert sha(p)==h,p
    lock=read(ROOT/"releases/p21-stable/lock.json")
    for rel,h in lock["files_sha256"].items():assert sha(ROOT/rel)==h,rel
    assert sha(INDEX)=="f142b4051e635f6f9f8f8fbf9b18f7db9a8a2ef99dbe4e8612be46c7da65f241"
    return dict(status="PASS",p119_internal=len(old["files_sha256"]),p119_external=len(old["external_files_sha256"]),
        p21_locked=len(lock["files_sha256"]),p119_receipt_sha256=sha(PREV/"release-receipt.json"),
        p21_lock_sha256=sha(ROOT/"releases/p21-stable/lock.json"))
class RPC:
    def __init__(self,name,args):
        self.log=(BASE/"logs"/(name+"-stderr.log")).open("xb")
        self.p=subprocess.Popen(list(map(str,args)),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,
            creationflags=subprocess.CREATE_NO_WINDOW)
    def call(self,op,**kw):
        self.p.stdin.write((json.dumps(dict(op=op,**kw),ensure_ascii=False)+"\n").encode("utf8"));self.p.stdin.flush()
        line=self.p.stdout.readline()
        if not line:raise RuntimeError("Native process exited: "+str(self.p.poll()))
        r=json.loads(line)
        if not r["ok"]:raise RuntimeError(r)
        return r["result"]
    def close(self):
        if self.p.poll() is None:
            self.p.stdin.close()
            try:self.p.wait(timeout=20)
            except subprocess.TimeoutExpired:self.p.terminate();self.p.wait(timeout=10)
        self.log.close()
        assert self.p.returncode==0,self.p.returncode
started=now();workers=[]
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),
    TURKTOKENIZER_LOOKUP_INDEX=str(INDEX),PYTHONDONTWRITEBYTECODE="1")
try:
    assert read(STATE).get("active_process") is None
    state("P128 freeze and frozen-contract preflight",True)
    before=verify_frozen();write(BASE/"results/frozen-before.json",before)
    dependencies=[PREV/"bin/libcandidate.rlib",PREV/"bin/candidate.exe",PREV/"release-receipt.json",
        BASE.parent/"P84-20260916/src/bpe.rs",BPE,INDEX,
        ROOT/"releases/p21-stable/lock.json",ROOT/"upstream/base/registry/valency-frames-v0.1.json"]
    sources=[*sorted((BASE/"src").glob("*.rs")),*sorted((BASE/"scripts").glob("*.py")),BASE/"protocol.json",BASE/"DESIGN.md",BASE/"data/frames.json"]
    freeze=dict(at=now(),files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in sources},
        external_files_sha256={str(p):sha(p) for p in dependencies})
    write(BASE/"controls/execution-freeze.json",freeze)
    rust=Path("C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe")
    command=[str(rust),str(BASE/"src/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort",
        "-C","codegen-units=1","--extern","turktokenizer_p82="+str(PREV/"bin/libcandidate.rlib"),"-o",str(BASE/"bin/binding.exe")]
    state("P128 Rust build against frozen P119 rlib",True)
    with (BASE/"logs/build.log").open("xb") as f:r=subprocess.run(command,cwd=BASE,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    assert r.returncode==0,("BUILD",r.returncode)
    write(BASE/"results/build.json",dict(status="PASS",command=command,
        compiler=subprocess.check_output([str(rust),"--version"],text=True,creationflags=subprocess.CREATE_NO_WINDOW).strip(),
        binary_sha256=sha(BASE/"bin/binding.exe"),binary_bytes=(BASE/"bin/binding.exe").stat().st_size,
        production_runtime="Rust linked to frozen native library; Python is orchestration/test driver only"))
    print("BUILD PASS",flush=True)
    native=RPC("binding",[BASE/"bin/binding.exe",DATA,BASE/"data/frames.json",BPE]);workers.append(native)
    state("P128 exact binding contract and independent roles-first oracle",True)
    contract=run_contract(native.call,lambda rows:write(BASE/"results/contract-raw.json",rows))
    write(BASE/"results/contract-summary.json",contract);print("CONTRACT PASS",contract["cases"],flush=True)
    old=RPC("p119",[PREV/"bin/candidate.exe",DATA,BASE.parent/"P83-20260916/data/kinds.bin",BPE,"4194304"]);workers.append(old)
    texts=list(dict.fromkeys(t for pair in NATIVE_PAIRS for t in pair[:2]))
    write(BASE/"data/agent-authored-diagnostics.json",dict(source="Morphology specialist authored 18 contrast pairs",human_gold=False,
        independent_quality_evaluation=False,pairs=NATIVE_PAIRS,unique_texts=texts))
    state("P128 native candidate/score/ID parity, authored diagnostics, BPE roundtrip",True)
    rows=[]
    for i,text in enumerate(texts):
        frozen=old.call("audit",text=text);out=native.call("analyze",text=text);bpe=native.call("bpe",text=text)
        row=dict(index=i,text=text,frozen=frozen,candidate=out,bpe=bpe);rows.append(row);write(BASE/"results/native-raw.json",rows)
        assert out["baseline"]==frozen["analysis"],("baseline",text)
        assert out["baseline_trace"]==frozen["trace"],("candidate/score trace",text)
        assert bpe["decoded"]==text and bpe["ids"]==old.call("bpe",text=text),("BPE parity",text)
        assert out["binding"]["status"]!="SIDECAR_ERROR",("binding adapter",text,out["binding"])
        check_witnesses(out["binding"])
        assert native.call("baseline",text=text)==frozen["analysis"]
        # Original baseline itself checks its raw ID decode before returning analyze.
        assert out["baseline"]["raw"]==text
    # A bad sidecar-only resource request must keep the exact native decision.
    failure=native.call("analyze",text=texts[0],node_budget=2000001)
    assert failure["binding"]["status"]=="SIDECAR_ERROR"
    assert failure["baseline"]==rows[0]["frozen"]["analysis"] and failure["baseline_trace"]==rows[0]["frozen"]["trace"]
    write(BASE/"results/sidecar-failure-isolation.json",dict(status="PASS",output=failure))
    # Whole-utterance non-G0 controls must not produce a role answer.
    must_abstain={"negation","passive","subordination","embedding_negation","quotation","coordination","conditional","question","implicit_subject","other_case_frame","bare_object"}
    bytext={row["text"]:row["candidate"]["binding"] for row in rows}
    for a,b,label in NATIVE_PAIRS:
        if label in must_abstain:assert bytext[b]["conditional_role_answer"] is None,(label,b,bytext[b]["status"])
    statuses=dict(collections.Counter(r["candidate"]["binding"]["status"] for r in rows))
    native_summary=dict(status="PASS",texts=len(texts),p119_analysis_trace_score_id_parity=True,
        bpe_ids_and_raw_roundtrip=True,frozen_native_self_roundtrip=True,sidecar_failure_isolated=True,
        conditional_statuses=statuses,human_gold=False,SLM_gain_measured=False)
    write(BASE/"results/native-summary.json",native_summary);print("NATIVE PASS",statuses,flush=True)
    state("P128 descriptive warm component timing; no performance superiority inference",True)
    timing=[]
    # Same process, text order and repeats. Component scopes differ: BPE encode vs morphology audit+binding.
    for repeat in range(3):
        native_sum=binding_sum=bpe_sum=0.0
        for text in (texts if repeat%2==0 else list(reversed(texts))):
            if repeat%2==0:
                a=native.call("analyze",text=text);b=native.call("bpe",text=text)
            else:
                b=native.call("bpe",text=text);a=native.call("analyze",text=text)
            native_sum+=a["native_seconds"];binding_sum+=a["binding_seconds"];bpe_sum+=b["encode_seconds"]
        timing.append(dict(repeat=repeat,texts=len(texts),morphology_audit_seconds=native_sum,binding_seconds=binding_sum,bpe_encode_seconds=bpe_sum))
    write(BASE/"results/descriptive-timing.json",dict(rows=timing,warm_cache=True,same_process=True,
        purpose="Engineering component cost only, distinct output scope; tiny authored repeated set is not a benchmark superiority result",
        python_driver_ipc_excluded=True,load_and_serialization_excluded=True))
    for w in workers:w.close()
    workers=[]
    after=verify_frozen();assert before==after;write(BASE/"results/frozen-after.json",after)
    for rel,h in freeze["files_sha256"].items():assert sha(BASE/rel)==h,rel
    for p,h in freeze["external_files_sha256"].items():assert sha(p)==h,p
    summary=dict(stage="P128",status="COMPLETE",engineering="PASS",started_utc=started,finished_utc=now(),
        mechanism="Exact candidate-bound conditional YONT role solver; production Rust; frozen P119 morphology",
        contract=contract,native=native_summary,timing_medians_seconds={k:statistics.median(r[k] for r in timing) for k in ("morphology_audit_seconds","binding_seconds","bpe_encode_seconds")},
        scientific_gate="NOT_TESTED",general_bpe_superiority_demonstrated=False,slm_gain_demonstrated=False,
        native_default_changed=False,closed_test_accessed=False,training_steps=0,
        next_question="Do token-bound role constraints expose useful, correct contrasts beyond morphology labels, before any SLM integration?")
    write(BASE/"summary.json",summary)
    examples=[]
    for row in rows:
        g=row["candidate"]["binding"];ans=g["conditional_role_answer"]
        if ans:
            ts=g["tokens"]
            examples.append("- "+row["text"]+" → özne="+ts[ans["subject"]]["raw"]+", nesne="+ts[ans["object"]]["raw"]+", yüklem="+ans["predicate_root"]+" (G0 koşullu rol yanıtı).")
    report="# P128 — Adaya bağlı YÖNT çekirdeği\n\nCOMPLETE / engineering PASS. Küçük model eğitimi veya genel Türkçe anlama üstünlüğü ölçülmedi.\n\n"
    report+=f'{contract["cases"]} mühendislik senaryosu geçti. {len(texts)} ajan yazımı cümlede donmuş P119 analiz, bütün adaylar, puanlar ve ID eşitliği; mevcut BPE ID ve ham geri dönüş kontrolleri geçti.\n\n'
    report+="G0 durum dağılımı: "+json.dumps(statuses,ensure_ascii=False)+". Sıfır plan doğal cümlenin yanlış olduğu anlamına gelmez. G0 dışı adaylar ayrıca saklanır; oybirliği yalnız ilan edilen gramer ve aday havuzuna bağlıdır.\n\n"
    report+="## Örnek çıktılar\n\n"+"\n".join(examples)+"\n\n"
    report+="## Sınırlar\n\n- Yalnız açık Nom özne, Acc nesne, olumlu etkin basit geçmiş ve isteğe bağlı bir Gen tamlayan; bütün sözcükler kapsanır.\n- Cevap birliği tam morfolojik aday birliği değildir; örnek tanık ayrı alandadır. Gizli iyelik sahipleri çözülmez.\n- İsim/nesne morfolojisi ve çerçeve envanteri eksik olabilir. Arama eksikse kesin sonuç yok. Sözdizimsel özne semantik eyleyen kanıtı değildir.\n- Çerçeveler ajan yazımı araştırma verisidir. Örnekler insan gold veya bağımsız değerlendirme değildir.\n- BPE yalnız tokenlaştırıcıdır; burada BPE’ye bir anlam başarı puanı atanmamıştır. Aynı bağlayıcı BPE+eşdeğer morfolojiye de verilebilir.\n- Süreler aynı süreçte ve aynı metinlerde sıcak bileşen tanılamasıdır: BPE encode ile morfoloji audit+bağlayıcı farklı işler yapar; genel hız iddiası kurulmaz.\n\n"
    report+="## Sonraki karar\n\nKapalı TEST kullanılmadan, bu bağlantıları gerçekten tüketen mekanizma ve eşit bilgi/bütçe kontrolleri tasarlanmalı. P127'nin başarısız yardımcı morfoloji öğretimi aynen büyütülmemeli. Otomatik yeni deney başlatılmaz.\n"
    (BASE/"REPORT.md").write_text(report,encoding="utf8")
    files={p.relative_to(BASE).as_posix():sha(p) for p in sorted(BASE.rglob("*")) if p.is_file() and "tmp" not in p.relative_to(BASE).parts and p.name!="release-receipt.json"}
    write(BASE/"release-receipt.json",dict(stage="P128",status="COMPLETE",engineering="PASS",files_sha256=files,
        external_files_sha256=freeze["external_files_sha256"],general_bpe_superiority_demonstrated=False))
    state("P128 COMPLETE; engineering PASS; SLM gain not tested; pending independent review",False)
    print("COMPLETE",flush=True)
except BaseException as e:
    for w in workers:
        try:w.close()
        except BaseException:pass
    write(BASE/"failure.json",dict(status="FAILED",at=now(),error=repr(e),traceback=traceback.format_exc()))
    state("P128 FAILED; inspect preserved failure before recovery",False)
    raise
