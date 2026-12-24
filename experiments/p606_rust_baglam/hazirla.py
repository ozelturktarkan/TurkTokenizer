"""Sadece yeni koşu dizininde P605 kopyasına P601 katmanını bağla."""
import os
import subprocess
import shutil
from pathlib import Path
from experiments.p604_rust_uc_kol import hazirla as base
from experiments.p604_rust_uc_kol.hazirla import (
    ROOT, P111, P81, ARMS, PANELS, SEALS, digest, read, verify, require, sha, pack, patch,
)

HERE = Path(__file__).resolve().parent
from experiments.p605_rust_ortak_kabul import hazirla as prior

P605 = prior.HERE
P601 = HERE.parent / "p601_canli_genis/runs/20261224T161924778211Z"
SEAL_605 = "6bbb2634ab5e4ebb1fdf7de1b7d5e21f140fa8df7d6116bebb0313173c5228be"
SEAL_601 = "7c2a822b7bd6cc899610aa1de3fa9ec3d9d773e5abba8283a6fd03831698a438"
MOTOR = "714307c1017dbd12311f8f4125132c3296ca575f5dbdfdb4d8c06debabef96cc"
STAGES = ["P"+str(i) for i in (574,575,576,577,579,581,582,583,584,585,586,587,588,589,590,591,592,593,594,596,597)]


def inputs():
    review = read(verify(P605 / "kosu_inceleme_makbuzu.json", SEAL_605))
    prep = read(verify(P605 / "preparation.json", review["preparation_sha256"]))
    for path, stamp in prep["package"].items():
        verify(P605 / path, stamp)
    prev = P605 / "runs" / review["run"]
    receipt = read(verify(prev / "receipt.json", review["receipt_sha256"]))
    model = read(verify(prev / "motor.json", receipt["outputs"]["motor.json"]))
    src, plan, _, _, reference = prior.inputs()
    cfg = read(verify(P601.parents[1] / "motor.json", MOTOR))
    require(receipt["structural_match"] and receipt["tag"]==sha(prep)
            and model["models"] == reference["models"] and model["thresholds"]==reference["thresholds"]
            and model["a1"]==cfg["a1_contract_id"]==plan["a1_contract_id"]
            and cfg["base"]=="P597/genis" and [s["stage"] for s in plan["required"]["stages"]]==STAGES,
            "P601 ve P605 sözleşmeleri")
    for path, stamp in cfg["files"].items():
        if path.endswith(".py") and any(("/p"+str(i)+"_") in path for i in (546,570,*range(574,598),601)):
            verify(ROOT/path,stamp)
    return src, plan, prev, receipt, model, cfg


def overlay(build, rust):
    prior.overlay(build,rust)
    for name in ("context","values","context_rules"):
        require(all(Path(path).name!=name+".rs" for path in rust["source_hashes"]), name+" Rust kaynak çakışması")
        shutil.copyfile(HERE / "rust" / (name+".rs"),build/(name+".rs"))
    path=build/"three.rs"
    code=patch(path.read_text("utf8"),"mod policy;",'mod policy;\n#[path="context.rs"] mod context;')
    code=patch(code,"policy::controls()", "policy::controls()?;\n    context::controls()")
    hook='result.set("P571", policy::apply(&mut self.rt, &plan, &out, banks)?);'
    code=patch(code,hook,hook+'\n        let final_result=context::apply(&mut self.rt,&plan,result.get("P571"))?;\n        result.set("P601",final_result);')
    path.write_text(code,encoding="utf8")


def compile_rust(build, rust, *, metadata=False):
    overlay(build, rust)
    compiler = shutil.which("rustc")
    require(compiler, "rustc PATH üzerinde bulunamadı")
    args = [compiler, "lib.rs", "--edition=2021", "--crate-name", "p606", "-C", "panic=abort"]
    for option in ("lookup_index", "suffix_plan", "allowed_rules", "transition_keys"):
        args += ["--cfg", option]
    if metadata:
        args.extend(["--emit=metadata", "-o", "check.rmeta"])
    else:
        args += ["-C", "opt-level=2", "-C", "codegen-units=8", "-o", "p606.exe"]
    env = dict(os.environ, P111_LOOKUP_SHA256=rust["resources"][P111]["sha256"])
    with (build / "rustc.log").open("wb") as log:
        rc = subprocess.run(args, cwd=build, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    if rc:
        details = (build / "rustc.log").read_text("utf8", errors="replace")
        raise RuntimeError("rustc · build/rustc.log\n" + details[:3500] + "\n" + details[-550:])
    return build / "p606.exe"
