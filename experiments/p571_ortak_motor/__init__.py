"""Yerel P571 araştırma motoru. Kararlı seçimi değiştirmez."""

def load_p571():
    """Donmuş üç model çiftini yükle. Koşu veya değerlendirme başlatmaz."""
    from pathlib import Path
    import sys
    root=Path(__file__).resolve().parents[2]
    for name in (".deps-s05six",".deps-s06"):
        folder=str(root/name)
        if folder not in sys.path:
            sys.path.insert(0,folder)
    from .motor import Engine
    return Engine()
