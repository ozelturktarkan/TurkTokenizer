"""Çıkarılmış aday dizininde yeni bir çevrimdışı ortam kur."""
import hashlib
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import sysconfig

BASE = Path(__file__).resolve().parent
ENV = BASE / ".venv"
PY = ENV / "Scripts/python.exe"

def check():
    if (sys.version_info[:2] != (3, 11) or sys.implementation.name != "cpython"
            or sysconfig.get_platform() != "win-amd64" or not importlib.util.find_spec("ensurepip")):
        raise RuntimeError("CPython 3.11 Windows x64, venv ve ensurepip gerekli.")
    if ENV.exists() or ENV.is_symlink():
        raise FileExistsError("Mevcut .venv korunuyor. Arşivi yeni bir dizine çıkarın.")
    files = {}
    for line in (BASE / "SHA256SUMS.txt").read_text("utf8").splitlines():
        expected, name = line.split("  ", 1)
        path = (BASE / name).resolve()
        if name in files or not path.is_relative_to(BASE):
            raise ValueError(name)
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError("SHA-256 " + name)
        files[name] = path
    wheels = sorted((BASE / "wheels").glob("*.whl"))
    if len(wheels) != 3 or any(f.relative_to(BASE).as_posix() not in files for f in wheels):
        raise ValueError("Üç doğrulanmış wheel gerekli")
    return wheels

def main():
    wheels = check()
    env = {k:v for k,v in os.environ.items() if not k.upper().startswith(("PYTHON","PIP_","VIRTUAL_ENV"))}
    env.update(PIP_CONFIG_FILE=os.devnull, PIP_NO_INDEX="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
               OMP_NUM_THREADS="1")
    def run(python, *args):
        subprocess.run([str(python), "-I", "-B", "-X", "utf8", *map(str,args)], cwd=BASE, env=env, check=True)
    run(sys.executable, "-m", "venv", ENV)
    pip = ("-m","pip","--isolated","--disable-pip-version-check","--no-cache-dir")
    run(PY, *pip, "install", "--no-index", "--no-compile", "--no-deps", "--only-binary=:all:", *wheels)
    run(PY, *pip, "check")
    run(PY, "-c", "from turktokenizer_p601 import verify\nprint('P601',verify()['version'])")
    print("Kurulum doğrulandı.",flush=True)

if __name__ == "__main__":
    main()
