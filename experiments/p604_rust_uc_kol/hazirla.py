"""Yerel kaynakları sabitle, P119'un özel kopyasını oluştur, modeli kayıpsız serileştir."""
import ast
import gzip
import hashlib
import json
import os
import shutil
import struct
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P603 = HERE.parent / "p603_rust_mimari"
P563 = HERE.parent / "p563_uc_sistem_dev_web"
ARMS = ("P185", "A", "B")
PANELS = {"DEV": (1985, 23478), "P225": (512, 4972)}
SEALS = {
    "kaynaklar.json": "f048c275b4ce45b5ead5b352cba93b1460864083bf6b7303abeef15af68508dd",
    "aktarim.json": "1fcad95001265f86dfc0865c0e4cb9b4f7e9f5d8f08b1fdcfa06e59735d887a7",
}
P81 = "experiments/P81-20260916/data"
P111 = "experiments/P111-20260923/data/lookup-index.bin"
DEV = "results_architecture_p21/dev-aligned-source.jsonl.gz"
WEB = "experiments/p225_blind_paths/panel.json"


def require(ok, label):
    if not ok:
        raise ValueError(str(label))


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def pack(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()


def sha(data):
    return hashlib.sha256(pack(data)).hexdigest()


def verify(path, seal):
    require(path.is_file() and digest(path) == seal, f"Dosya bulunamadı veya değişmiş · {path}")
    return path


def sources():
    src, plan = [read(verify(P603 / k, v)) for k, v in SEALS.items()]
    return src, plan


def patch(text, old, new):
    require(text.count(old) == 1, "P119 kaynak biçimi · " + old)
    return text.replace(old, new)


def overlay(build, rust):
    """Yalnız P604 altında üretilen kaynaklar değişir. Aday arama ve ID tablosu aynen kalır."""
    build.mkdir(parents=True, exist_ok=True)
    for name, seal in rust["source_hashes"].items():
        if not name.startswith("native/src/engine/") or not name.endswith(".rs"):
            continue
        path = verify(P603 / "rust_kaynak" / name, seal)
        code = path.read_text(encoding="utf-8-sig")
        if path.name == "ranking.rs":
            code = patch(code, "pub struct Candidate {", "#[derive(Clone)]\npub struct Candidate {")
            code = patch(code, "for &j in unique.values(){", """
    let extras=if weights.len()==1048628 {
        crate::runtime::three::columns(words,index,&unique)?
    }else{std::collections::BTreeMap::new()};
    for &j in unique.values(){""")
            code = patch(code, "let ids=features::indices_prepared(&prepared,&parsed)?;", """
            let mut ids=features::indices_prepared(&prepared,&parsed)?;
            if let Some(more)=extras.get(&j){ids.extend_from_slice(more);}""")
        elif path.name == "runtime.rs":
            code += '\n#[path="three.rs"] pub mod three;\n'
        elif path.name == "integrity.rs":
            code += "\npub fn fingerprint(bytes:&[u8])->String{let mut s=Sha256::new();s.update(bytes);s.finish()}\n"
        elif path.name == "lib.rs":
            code += '\ninclude!("entry.rs");\n'
        (build / path.name).write_text(code, encoding="utf8")
    for name in ("entry.rs", "three.rs", "columns.rs", "p185.rs", "controls.rs"):
        shutil.copyfile(HERE / "rust" / name, build / name)


def compile_rust(build, rust, *, metadata=False):
    overlay(build, rust)
    compiler = shutil.which("rustc")
    require(compiler, "rustc PATH üzerinde bulunamadı")
    args = [compiler, "lib.rs", "--edition=2021", "--crate-name", "p604", "-C", "panic=abort"]
    for option in ("lookup_index", "suffix_plan", "allowed_rules", "transition_keys"):
        args += ["--cfg", option]
    if metadata:
        args.extend(["--emit=metadata", "-o", "check.rmeta"])
    else:
        args += ["-C", "opt-level=3", "-C", "codegen-units=1", "-o", "p604.exe"]
    env = dict(os.environ, P111_LOOKUP_SHA256=rust["resources"][P111]["sha256"])
    with (build / "rustc.log").open("wb") as log:
        rc = subprocess.run(args, cwd=build, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    if rc:
        details = (build / "rustc.log").read_text("utf8", errors="replace")
        raise RuntimeError("rustc · build/rustc.log\n" + details[:3500] + "\n" + details[-550:])
    return build / "p604.exe"


def validate(src, plan):
    rust, py = src["rust"], src["python"]
    package = Path(rust["local_package"])
    for name, info in rust["resources"].items():
        if name.startswith(P81 + "/") or name == P111:
            verify(package / name, info["sha256"])
    verify(ROOT / "releases/p21-stable/lock.json", py["p21_lock_sha256"])
    ref = py["records"]["P563"]
    folder = ROOT / ref["source"]
    receipt = read(verify(folder / "receipt.json", ref["receipt_sha256"]))
    require(receipt["phase"] == "P563" and receipt["models"] == py["models"]
            and receipt["a1_contract_id"] == plan["a1_contract_id"]
            and not receipt["sealed_test_used"], "P563 modelleri")
    prep = read(verify(P563 / "preparation.json", receipt["preparation"]))
    for name in (DEV, WEB):
        verify(ROOT / name, prep["sources"][name])
    for arm, model in plan["required"]["trained"].items():
        require(receipt["thresholds"][arm] == model["threshold"], arm + " P563 eşik")
    return folder, receipt


def npy_body(path, spec):
    data = path.read_bytes()
    require(data[:8] == b"\x93NUMPY\x01\x00", "NPY v1")
    off = 10 + int.from_bytes(data[8:10], "little")
    header = ast.literal_eval(data[10:off].decode("ascii").strip())
    require(header == dict(descr="<f4", fortran_order=False, shape=(spec["size"],))
            and len(data) - off == spec["size"] * 4
            and hashlib.sha256(data[off:]).hexdigest() == spec["body_sha256"], "P561 ağırlık gövdesi")
    return data[off:]


def emit_table(path, rows, nested):
    """P73TAB1 · UTF-8 anahtarı, mutlak adresler ve LE sayaçlar."""
    def u32(n):
        return struct.pack("<I", n)

    def u64(n):
        return struct.pack("<Q", n)

    def field(b):
        return u32(len(b)) + b

    offsets = bytearray()
    with path.open("wb") as out:
        out.write(b"P73TAB1\0" + u64(len(rows)) + bytes(len(rows)*8))
        for key, item in sorted(rows.items()):
            offsets.extend(u64(out.tell()))
            if nested:
                payload = u32(len(item)) + b"".join(field(k.encode()) + u64(v) for k, v in item.items())
            else:
                payload = u64(item)
            out.write(field(key.encode()) + field(payload))
        out.seek(16)
        out.write(offsets)


def export_models(dest, src, plan):
    dest.mkdir(exist_ok=True)
    cfg = plan["required"]
    py = src["python"]
    models = {a: dict(v) for a, v in py["models"].items()}

    def asset(name):
        return verify(ROOT / name, py["p602_assets"][name]["sha256"])

    def legacy(suffix):
        name, = [p for p in cfg["p185_support_files"] if p.endswith("/" + suffix)]
        return read(asset(name))

    for name in cfg["p185_support_files"]:
        asset(name)
    gate = legacy("islev/gate.json")
    trained = legacy("islev/train.json")
    require(list(gate["families"]) == ["isaret"] and gate["scorer_id"] == models["P185"]["a3"]
            and legacy("20261201T133902430807Z/gate.json")["enabled"] == ["P180_BPE/linked_pair"],
            "P181–P185 etkin aileler")
    pairs = legacy("train-pairs.json")
    # Bağlam örneklerini ve belge kimliklerini dışarıda bırak.
    parameters = dict(parent=legacy("results/model.json"), roots=trained["roots"],
                      signals=trained["models"]["isaret"]["weights"], functional=gate["families"]["isaret"],
                      types=legacy("context-support.json")["types"], votes=legacy("train-support.json")["votes"],
                      witness=legacy("p181_path_support/gate.json"),
                      pairs={k: {r: dict(linked=v["linked"], other=v["other"]) for r, v in row.items()}
                             for k, row in pairs.items()})
    (dest / "p185.json").write_bytes(pack(parameters))
    freq_path = asset(cfg["p562_frequency_path"])
    with gzip.open(freq_path, "rt", encoding="utf8") as source:
        freq = json.load(source)
    for key, count in cfg["p562_frequency_counts"].items():
        require(len(freq[key]) == count, key)
        emit_table(dest / (key + ".bin"), freq[key], key == "words")
    for arm in ARMS[1:]:
        spec = cfg["trained"][arm]
        body = npy_body(asset(spec["weights"]), spec)
        path = freq_path.parent / arm / "model.json"
        model = read(asset(path.relative_to(ROOT).as_posix()))
        identity = models[arm]
        require(model["arm"] == arm and model["scorer_id"] == identity["a3"]
                and model["model_id"] == identity["a2"] and model["a1_contract_id"] == identity["a1"]
                and model["frequencies"] == digest(freq_path) and model["threshold"]["value"] == spec["threshold"]
                and all(model["calibration"][k] == v for k, v in spec["calibration"].items()), arm + " A3/A2")
        identity["body"] = spec["body_sha256"]
        (dest / (arm + ".bin")).write_bytes(body)
        shutil.copyfile(path, dest / (arm + ".json"))
    (dest / "models.json").write_bytes(pack(models))
    return {p.name: digest(p) for p in dest.iterdir() if p.is_file()}
