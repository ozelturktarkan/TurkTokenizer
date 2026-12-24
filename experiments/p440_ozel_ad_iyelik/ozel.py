"""P440 · Tek fark K04.2'deki özel ad başı. Yüzey, adres ve etiket almaz."""
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p418_tamlayan_tamlanan.bag import PERSON, lower
from experiments.p439_iyelik_kisi.kisi import LIVE, PERSONAL
from .hazirla import require


def permit(left, right):
    lemma, root, owner, final = _parse(left)
    _, start, tail, end = _parse(right)
    person = PERSON.get(lower(lemma))
    return (root == final == "PRON" and owner == ("CASE_GEN",) and person in PERSONAL
            and start == end == "PROPN" and tail in ((person,), ("NUMBER_PL",person)))


def compare(t, gate):
    """Yalnız önceden aynı çiftte bulunan yollar. Bağ kapalıysa iki kolda da çıktı yok."""
    require(not t["applied"], "Uygulanmış bir karar girdi olamaz")
    live = t["state"] in LIVE and gate in LIVE
    base = set(map(tuple,t["new"])) if live else set()
    active = live and t["active"]
    pool = set(map(tuple,t.get("before_person",[]))) if active else set()
    if active:
        require("dis_hal_yok" in t["signals"] and base <= pool <= set(map(tuple,t["pairs"])),
                "K04.2 ön koşulları")
    added = {p for p in pool-base if permit(*p)}
    def export(pairs):
        return [list(p) for p in sorted(pairs)]
    return dict(gate=gate, live=live, active=active, base=export(base), added=export(added),
                after=export(base|added), applied=False)
