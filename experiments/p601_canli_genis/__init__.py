"""P601 · P597 geniş kurallarını ham metinde uygulayan deney motoru."""


def load_p601():
    """Yerel deney motorunu yükle. Değerlendirme başlatmaz."""
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    for name in (".deps-s05six",".deps-s06"):
        folder = str(root/name)
        if folder not in sys.path:
            sys.path.insert(0,folder)
    from .motor import Engine
    return Engine()
