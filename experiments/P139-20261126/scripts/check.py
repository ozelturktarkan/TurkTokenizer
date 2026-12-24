"""Rebuild data on CPU and exercise the twelve-pair pipeline with fixture scores."""
import ast
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from common import (BASE, OLD, PYTHON, now, read, rows, jsonl, save, sha, sources, state,
                    deny_model_loading,verify_ready,verify_data,verify_external)
from prepare import CHOICES, GRID, WORDS, dataset
from shape import check_shape
from readout import check_readout

def check_data():
    new=rows(BASE/"data/inputs.jsonl")
    archive=read(BASE/"data/archive.json")
    regenerated,originals=dataset()
    assert new==regenerated and archive==originals
    assert len(archive)==len(new)==len({tuple(r["token_ids"]) for r in new})==12
    assert set(archive)=={r["id"] for r in new}=={":".join(triple) for triple in GRID}
    lengths={}
    for r in new:
        a=archive[r["id"]]
        old=a["prompt"].splitlines()
        current=r["prompt"].splitlines()
        assert len(old)==len(current)
        changes=[(left,right) for left,right in zip(old,current) if left!=right]
        assert changes==[("Soru: "+a["question"],"Soru: "+r["question"])]
        assert current.count("[C3] Ressam sildi "+WORDS[r["object"]]+".")==1
        evidence,=[line for line in current if line.startswith("C3 |")]
        assert evidence.endswith(" | açık sahip=açık sahip belirtilmemiş")
        assert " | nesne="+WORDS[r["object"]] in evidence
        assert "Soru çözümlemesi: istenen_rol=özne; eşleşen_olay=C3; eşleşme=tekil." in current
        field,=[line for line in current if line.startswith("Alan kanıtı: ")]
        assert field==("Alan kanıtı: özne=Ressam (C3:0-6); durum=VAR; G0_kök=çoklu." if r["arm"]=="SF" else "Alan kanıtı: özne=Ressam; durum=VAR.")
        assert current[-5:-1]==[f"{c}) {v}" for c,v in zip("ABCD",CHOICES[r["layout"]])]
        assert current[-1]=="Cevap:" and r["new_question_parser"]=="UNSUPPORTED_QUESTION"
        assert not {"logits","prediction","probabilities","target","answer"} & set(r)
        assert r["shape"]["shape"]==[1,512] and r["token_layout"]["active"]==len(r["token_ids"])
        lengths[r["id"]]=[a["token_layout"]["active"],r["token_layout"]["active"]]
    return dict(status="PASS",paired_baselines=12,new_inputs=12,archived_p138_cross_checks=8,
                question_only_pairs=12,owner_absence_preserved=12,parser_unsupported=12,active_tokens_old_new=lengths)

def check_schedule_report():
    import report
    from schedule import execute
    data=rows(BASE/"data/inputs.jsonl")
    archive=read(BASE/"data/archive.json")
    by_ids={tuple(r["token_ids"]):r for r in data}
    def fixture(ids):
        row=by_ids[tuple(ids)]
        artist=row["choices"].index("ressam")
        logits=[0.0]*4
        logits[artist]=2.0
        if row["id"]=="resim:P10:SF":
            logits[row["choices"].index("Belirtilmedi")]=2.0
        ties=[i for i,v in enumerate(logits) if v==max(logits)]
        return dict(prediction=ties[0],logits=logits,top_logit_ties=ties,
                    probabilities=[1/len(ties) if i in ties else 0.0 for i in range(4)],shape=row["shape"])
    out=[]
    execute(data,fixture,out.append,lambda:False)
    assert len(out)==12 and [r["id"] for r in out]==[r["id"] for r in data]
    summary=report.analyze(list(reversed(out)),archive)
    assert summary["p0g0_decision"]["passed"]
    pair=summary["pairs"]["resim:P06:P0G0"]
    assert pair["delta_margin"]==2.375 and pair["delta_scores"]["ressam"]==-22.125 and pair["transition"]=="düzeldi"
    assert summary["pairs"]["resim:P06:SF"]["tie_transition"]=="eşitlikten çıktı"
    assert summary["pairs"]["resim:P10:SF"]["tie_transition"]=="eşitliğe girdi"
    assert summary["r2_minus_p10"]["resim:P0G0"]==dict(archive=-15.375,new=0,delta=15.375)
    unchanged=[dict(r,**{k:archive[r["id"]][k] for k in ("logits","probabilities","top_logit_ties","prediction")}) for r in out]
    baseline=report.analyze(unchanged,archive)
    assert not baseline["p0g0_decision"]["passed"] and all(p["delta_margin"]==0 for p in baseline["pairs"].values())
    damaged=[dict(r,**{k:archive["resim:R2:P0G0"][k] for k in ("logits","probabilities","top_logit_ties","prediction")})
             if r["id"]=="resim:P10:P0G0" else r for r in out]
    loss=report.analyze(damaged,archive)
    assert loss["pairs"]["resim:P10:P0G0"]["transition"]=="bozuldu" and not loss["p0g0_decision"]["passed"]
    attempted=[]
    try: execute(data,fixture,attempted.append,lambda:len(attempted)==3)
    except InterruptedError: pass
    else: raise AssertionError("STOP ignored")
    assert len(attempted)==3
    try: execute([dict(data[0],phase="archive"),*data[1:]],lambda _:1/0,attempted.append,lambda:False)
    except AssertionError: pass
    else: raise AssertionError("Archived input scheduled")
    with TemporaryDirectory(dir=BASE/"tmp") as tmp:
        root=Path(tmp)
        for name in ("data","results"): (root/name).mkdir()
        jsonl(root/"results/predictions.jsonl",out)
        save(root/"results/technical.json",dict(status="PASS"))
        save(root/"data/archive.json",archive)
        with patch.object(report,"BASE",root),patch.object(report,"verify_ready"):
            report.write_report()
        assert read(root/"results/summary.json")==summary
        assert "P0G0 ölçütü karşılandı" in (root/"results/SONUC.txt").read_text(encoding="utf8")
    return dict(status="PASS",synthetic_pairs=12,archived_inputs_scheduled=0,
                tie_transitions_checked=True,decisions_checked=True,stop_checked=True,report_written_in_tmp=True)

def check_code_launcher():
    for path in (BASE/'scripts').glob('*.py'):
        tree=ast.parse(path.read_text(encoding='utf-8-sig'))
        compile(tree,str(path),'exec')
        for n in ast.walk(tree):
            if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute):
                assert n.func.attr not in ('backward','step','train'),(path,n.lineno)
    for name in ('shape.py','readout.py','model_adapter.py'):
        assert sha(BASE/'scripts'/name)==sha(OLD/'scripts'/name)
    opts=dict(capture_output=True,text=True,encoding='utf8',errors='replace',timeout=30,creationflags=subprocess.CREATE_NO_WINDOW)
    for script,args,expected in [('run.py',['--status'],0),('run.py',['--train'],2),('worker.py',[],1),('model_adapter.py',[],1)]:
        p=subprocess.run([str(PYTHON),'-B','-X','utf8',str(BASE/'scripts'/script),*args],**opts)
        assert p.returncode==expected,(script,p.stdout,p.stderr)
        if expected==1:assert 'No inference authorization' in p.stderr
    with TemporaryDirectory(dir=BASE/'tmp') as tmp:
        fixture=Path(tmp)
        shutil.copyfile(BASE/'BASLAT.cmd',fixture/'BASLAT.cmd')
        (fixture/'scripts').mkdir()
        for code in (0,7):
            (fixture/'scripts/run.py').write_text(f"import sys\nassert sys.argv[1:]==['--infer']\nprint('ONLY_FIXTURE')\nraise SystemExit({code})\n",encoding='utf8')
            p=subprocess.run(['cmd.exe','/d','/c','BASLAT.cmd'],cwd=fixture,input='\n',**opts)
            assert p.returncode==code and 'ONLY_FIXTURE' in p.stdout and 'Pencere acik tutuluyor' in p.stdout
    import run
    with TemporaryDirectory(dir=BASE/'tmp') as tmp:
        fixture=Path(tmp)
        for sub in ('controls','results'):(fixture/sub).mkdir()
        with patch.object(run,'BASE',fixture),patch.object(run,'runtime_preflight',side_effect=RuntimeError('unexpected preflight')):
            for rel in ('STOP','controls/run-started.json','results/partial.json'):
                flag=fixture/rel;flag.touch()
                try:run.explicit_infer()
                except AssertionError:pass
                else:raise AssertionError('Repeat/STOP ignored')
                flag.unlink()
    return dict(status='PASS',syntax_checked=True,frozen_runtime_modules=3,training_calls=0,
                unauthorized_model_entry_rejected=True,isolated_cmd_exit_codes=[0,7],repeat_and_partial_blocked=True)


def checks():
    deny_model_loading()
    external=verify_external()
    verify_data()
    reports=dict(external=external,data=check_data(),shape=check_shape(),readout=check_readout(),
                 schedule_and_report=check_schedule_report(),code_and_launcher=check_code_launcher())
    assert not {"peft","transformers","model_adapter"} & set(sys.modules)
    return dict(status="PASS",checks=reports,model_calls=0,native_calls=0,optimizer_steps=0)

def seal():
    assert not (BASE/"controls/ready.json").exists()
    report=checks()
    assert not any((BASE/"results").iterdir())
    assert not any((BASE/"controls"/name).exists() for name in ("inference-authorization.json","run-started.json"))
    save(BASE/"tests/check-summary.json",report)
    save(BASE/"controls/ready.json",dict(status="READY_NO_MODEL_INFERENCE",at=now(),
         sources=sources(),data_manifest_sha256=sha(BASE/"data/manifest.json"),
         checks_sha256={"tests/check-summary.json":sha(BASE/"tests/check-summary.json")}))
    verify_ready()
    state("READY_NO_MODEL_INFERENCE",model_loaded=False)
    return report
