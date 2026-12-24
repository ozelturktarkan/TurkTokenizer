"""P576 kural kararlarını sözcük, etiket veya adres listesi kullanmadan ayır."""
from experiments.p546_ortak_baglam.baglam import lower, path

ARMS = ("ek", "ikileme")


def repeated(raw, key, alt, left, right):
    """Yalnız komşu, eksiz sıfat ve zarf okumaları. P576 pencereleri yakından uzağa."""
    p, q = path(key), path(alt)
    return (p.pos == "ADJ" and q.pos == "ADV" and not p.tags and not q.tags
            and any(lower(raw) == lower(side[0]) for side in (left, right) if side))


def separate(raw, key, alt, left, right, votes, same_ids):
    """Yapısal seçim zaten tabanda. Geniş kolun ek kararları iki ayrı kopyaya gider."""
    if "yapisal" in votes:
        return (), "yapısal taban"
    if same_ids or "genis" not in votes:
        return (), "değişmedi"
    if repeated(raw, key, alt, left, right):
        return ("ikileme",), "yalnız ikileme kontrolü"
    return ("ek",), "ikileme dışı ek kanıt"
