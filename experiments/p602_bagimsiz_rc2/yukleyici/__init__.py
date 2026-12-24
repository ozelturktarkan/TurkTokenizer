"""TürkTokenizer P601 için ayrı, çevrimdışı yükleyici."""
import hashlib
import json
from pathlib import Path
import sys
import threading

__version__ = "0.2.0rc2"
_PKG = Path(__file__).resolve().parent
_CORE = _PKG / "_core"
_LOCK = threading.RLock()

def verify():
    """Dağıtımdaki çekirdeği geçerli çalışma klasöründen bağımsız doğrula."""
    spec = json.loads((_PKG / "paket.json").read_text(encoding="utf8"))
    if (spec["version"] != __version__ or spec["phase"] != "P601" or
            spec["name"] != "turktokenizer_p601" or len(spec["files"]) != 358):
        raise RuntimeError("P601 paket sürümü")
    for rel, expected in spec["files"].items():
        path = (_CORE / rel).resolve()
        if not path.is_relative_to(_CORE):
            raise RuntimeError(rel)
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise RuntimeError("Değişen paket dosyası " + rel)
    return spec

def load():
    """Bir kez yükle, aynı nesneyi farklı cümlelerde kullan."""
    with _LOCK:
        spec = verify()
        # Tarihsel kaynaklar mutlak modül adları kullanıyor. Başka bir
        # kaynaktan yüklenmiş bir motoru aynı süreçte tekrar kullanma.
        for name in spec["imports"]:
            mod = sys.modules.get(name)
            if mod is None:
                continue
            origin = getattr(mod, "__file__", None)
            paths = [origin] if origin else list(getattr(mod, "__path__", []))
            if not paths or any(not Path(p).resolve().is_relative_to(_CORE) for p in paths):
                raise RuntimeError("Çakışan modül " + name + ". Ayrı bir Python ortamı kullanın.")
        if str(_CORE) not in sys.path:
            sys.path.insert(0, str(_CORE))
        from experiments.p601_canli_genis.motor import Engine
        engine = Engine()
        if engine.layers != spec["engine"] or engine.models != spec["models"]:
            raise RuntimeError("P601 model kimliği")
        return engine
