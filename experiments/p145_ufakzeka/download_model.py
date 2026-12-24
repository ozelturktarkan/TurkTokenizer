"""Download an immutable public checkpoint; verify every file before loading."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

BASE = Path(__file__).resolve().parent
REPO = "ufakai/ufakzeka-1"
REVISION = "5c27a9a435eed8f90fe01367a3c4d60afd56900a"
FILES = ("config.json", "generation_config.json", "model.safetensors",
         "tokenizer.json", "tokenizer_config.json", "README.md", "ATTRIBUTION.md")


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    target = BASE / "model"
    target.mkdir(exist_ok=True)
    with urlopen(f"https://huggingface.co/api/models/{REPO}/revision/{REVISION}?blobs=true", timeout=60) as r:
        metadata = json.load(r)
    assert metadata["sha"] == REVISION
    entries = {x["rfilename"]: x for x in metadata["siblings"]}
    receipts = {}
    for name in FILES:
        entry = entries[name]
        path = target / name
        if not path.exists():
            partial = target / (name + ".partial")
            with urlopen(f"https://huggingface.co/{REPO}/resolve/{REVISION}/{name}", timeout=120) as r, partial.open("wb") as f:
                while chunk := r.read(4 * 1024 * 1024):
                    f.write(chunk)
            partial.replace(path)
        assert path.stat().st_size == entry["size"], name
        actual = digest(path)
        if "lfs" in entry:
            assert actual == entry["lfs"]["sha256"], name
        else:
            content = path.read_bytes()
            git_hash = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
            assert git_hash == entry["blobId"], name
        receipts[name] = {"sha256": actual, "bytes": path.stat().st_size}
        print(name, path.stat().st_size, "verified", flush=True)
    receipt = {"repo": REPO, "revision": REVISION, "files": receipts,
               "safetensors_parameters": metadata.get("safetensors"), "remote_code": False}
    (target / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
