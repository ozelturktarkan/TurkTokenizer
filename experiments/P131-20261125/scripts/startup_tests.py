"""Regression: fresh runtime preflight must not invalidate sealed readiness."""
from common import *
import tempfile,types,contextlib
import run as runner
def main():
 original_base=BASE
 fixture=Path(tempfile.mkdtemp(prefix="startup-regression-",dir=BASE/"tmp")).resolve()
 assert fixture.is_relative_to((BASE/"tmp").resolve())
 for d in ("tests","controls","exp/completion-controller-v1"):(fixture/d).mkdir(parents=True,exist_ok=True)
 save(fixture/"exp/completion-controller-v1/control.json",dict(enabled=False))
 ident=dict(regression_fixture=True)
 runner.BASE=fixture;runner.EXP=fixture/"exp";runner.identity=lambda:ident
 runner.verify_external=lambda:dict(p21_locked_files=166)
 runner.verify_data=lambda:dict(status="PASS")
 runner.shutil.disk_usage=lambda p:types.SimpleNamespace(free=8*1024**3)
 ticks=iter(str(i) for i in range(100));runner.now=lambda:next(ticks)
 actual_preflight=runner.preflight
 runner.preflight=lambda gpu=False:actual_preflight(gpu=False)
 runner.preflight();runner.seal_preflight_snapshot()
 for name in ("cpu","gpu","report","startup"):save(fixture/f"tests/{name}.json",dict(status="PASS"))
 checks={f"tests/{n}.json":sha(fixture/f"tests/{n}.json") for n in ("cpu","gpu","report","startup","preflight")}
 save(fixture/"controls/ready.json",dict(status="READY",identity=ident,checks_sha256=checks))
 sealed=sha(fixture/"tests/preflight.json");ready=sha(fixture/"controls/ready.json")
 runner.training_preflight();first=read(fixture/"controls/runtime-preflight.json")
 runner.training_preflight();second=read(fixture/"controls/runtime-preflight.json")
 assert first["at"]!=second["at"]
 assert sha(fixture/"tests/preflight.json")==sealed and sha(fixture/"controls/ready.json")==ready
 # A changed sealed file is still rejected BEFORE running a new preflight.
 saved=(fixture/"tests/preflight.json").read_bytes()
 (fixture/"tests/preflight.json").write_bytes(b'{"status":"PASS","tampered":true}')
 volatile_before=sha(fixture/"controls/runtime-preflight.json")
 try:runner.training_preflight();raise RuntimeError("Tampered receipt accepted")
 except AssertionError as e:assert str(e)=="tests/preflight.json"
 assert sha(fixture/"controls/runtime-preflight.json")==volatile_before
 (fixture/"tests/preflight.json").write_bytes(saved)
 runner.identity=lambda:dict(changed=True)
 try:runner.training_preflight();raise RuntimeError("Changed identity accepted")
 except AssertionError as e:assert "Sources/data changed" in str(e)
 runner.identity=lambda:ident
 # The new CLI dry start shares the exact precondition path with --train.
 @contextlib.contextmanager
 def lock():yield
 runner.job_lock=lock
 def no_worker(*a,**k):raise RuntimeError("A dry start must not spawn any worker")
 runner.execute=no_worker
 assert runner.main("start_check")==0
 assert not (fixture/"controls/training-request.json").exists()
 assert read(fixture/"controls/startup-check.json")["training_started"] is False
 assert sha(fixture/"tests/preflight.json")==sealed
 # A resource/preflight failure propagates rather than opening training.
 def fail(*a,**k):raise RuntimeError("fixture resource unavailable")
 runner.preflight=fail
 try:runner.training_preflight();raise AssertionError("Failed preflight ignored")
 except RuntimeError as e:assert str(e)=="fixture resource unavailable"
 assert not (fixture/"controls/training-request.json").exists()
 save(original_base/"tests/startup.json",dict(status="PASS",at=now(),two_fresh_preflights_preserve_sealed_hash=True,
  sealed_tamper_rejected=True,source_identity_mismatch_rejected=True,resource_failure_propagates=True,
  dry_start_spawns_no_worker=True,training_started=False,optimizer_steps=0,
  fixture_directory=str(fixture)))
 log("STARTUP regression PASS; zero workers/optimizer steps")
if __name__=="__main__":main()
