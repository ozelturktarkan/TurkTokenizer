"""Sadece yeni koşu dizininde P604 kopyasına P571 katmanını bağla."""
import os
import subprocess
import shutil
from pathlib import Path
from experiments.p604_rust_uc_kol import hazirla as base
from experiments.p604_rust_uc_kol.hazirla import (
    ROOT, P111, P81, ARMS, PANELS, SEALS, digest, read, verify, require, sha, pack, patch,
)

HERE = Path(__file__).resolve().parent
P604 = base.HERE
P567 = HERE.parent / "p567_dort_grup_kabul/runs/20261223T224504190559Z"
P571 = HERE.parent / "p571_ortak_motor/runs/20261224T015500786974Z"
SEAL_604 = "bb8ae72e3041d641a95ba2878465bdf870950a8753ef9ffdf0d2d4c979fcbe29"
SEAL_567 = "bf078d4634cd9274caa696a1211f5420d65ed9222b2f70df6fb71dc3d7eb568a"
SEAL_571 = "2c79e9fb7d8e64149ea76d43df064335bb70aed23024e0f55b1a92783cb60eee"


def inputs():
    review = read(verify(P604 / "kosu_inceleme_makbuzu.json", SEAL_604))
    prep = read(verify(P604 / "preparation.json", review["preparation_sha256"]))
    for path, stamp in prep["package"].items():
        verify(P604 / path, stamp)
    prev = P604 / "runs" / review["run"]
    receipt = read(verify(prev / "receipt.json", review["receipt_sha256"]))
    model = read(verify(prev / "motor.json", receipt["outputs"]["motor.json"]))
    src, plan = base.sources()
    _, original = base.validate(src, plan)
    require(receipt["structural_match"] and receipt["tag"] == sha(prep)
            and model["models"] == original["models"] and model["thresholds"] == original["thresholds"]
            and model["a1"] == plan["a1_contract_id"], "P604 A1, A3 ve A2 kimlikleri")
    return src, plan, prev, receipt, model


def overlay(build, rust):
    base.overlay(build, rust)
    for name in ("policy", "early", "late", "shadow", "checks"):
        shutil.copyfile(HERE / "rust" / (name + ".rs"), build / (name + ".rs"))
    path = build / "three.rs"
    code = path.read_text("utf8")
    code = patch(code, "mod p185;", 'mod p185;\n#[path="policy.rs"] mod policy;')
    code = patch(code, "controls::controls()", "controls::controls()?;\n    policy::controls()")
    code = patch(code, "let mut out: [Vec<V>; 3]", """let mut banks = std::collections::BTreeMap::new();
        let mut out: [Vec<V>; 3]""")
    code = patch(code, "if let Some(pool) = &pool {", """if let Some(pool) = &pool {
                banks.insert(j, policy::physical(&mut self.rt.codec,pool,&raw)?);""")
    code = patch(code, "let mut result = V::Object(Default::default());", """let mut result = V::Object(Default::default());
        result.set("P571", policy::apply(&mut self.rt, &plan, &out, banks)?);""")
    path.write_text(code, encoding="utf8")


def compile_rust(build, rust, *, metadata=False):
    overlay(build, rust)
    compiler = shutil.which("rustc")
    require(compiler, "rustc PATH üzerinde bulunamadı")
    args = [compiler, "lib.rs", "--edition=2021", "--crate-name", "p605", "-C", "panic=abort"]
    for option in ("lookup_index", "suffix_plan", "allowed_rules", "transition_keys"):
        args += ["--cfg", option]
    if metadata:
        args.extend(["--emit=metadata", "-o", "check.rmeta"])
    else:
        args += ["-C", "opt-level=3", "-C", "codegen-units=1", "-o", "p605.exe"]
    env = dict(os.environ, P111_LOOKUP_SHA256=rust["resources"][P111]["sha256"])
    with (build / "rustc.log").open("wb") as log:
        rc = subprocess.run(args, cwd=build, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    if rc:
        details = (build / "rustc.log").read_text("utf8", errors="replace")
        raise RuntimeError("rustc · build/rustc.log\n" + details[:3500] + "\n" + details[-550:])
    return build / "p605.exe"
