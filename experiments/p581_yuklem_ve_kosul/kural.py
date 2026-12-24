"""Dar önerilerde geniş zaman ve sıfat-fiil ayrımını sağ bağlamla sına."""
from experiments.p580_zayif_kanit.kural import Word

ARMS = ("ertele","kosul")
CONDITION = ("TAM_COND","COP_COND")
END = {".","!","?","…"}


def predicate(words):
    """Aynı öbekte tek ve sonda kalan koşulsuz çekimli yüklemi ara."""
    if words and words[-1].raw in END:
        words = words[:-1]
    if not words or not words[-1].finite:
        return None
    final = words[-1]
    if final.has(*CONDITION) or final.part or final.starts("CONV_","VN_"):
        return None
    if any(not w.key or w.finite or w.pos in {"CONJ","PUNCT"} or w.has(*CONDITION)
           for w in words[:-1]):
        return None
    return final


def decide(t, alt, left, right, narrow, complete):
    """Adres, panel, kaynak veya P580 sonuç puanı kullanılmaz."""
    d = dict(arms=[],family="kontrol",reason="yalnız geniş kolda önerildi",conditional=False,
             frame=False, predicate="", predicate_key="", complete=complete)
    if not narrow:
        return d
    if not (t.finite and t.has("TAM_AOR") and alt.part and alt.has("PART_AOR") and alt.end=="ADJ"):
        return dict(d,arms=list(ARMS),family="diğer",reason="P580 dar önerisi korundu")
    d["family"] = "durum"
    # İki çözümlemenin kökü ve geniş zamana kadarki ek yolu ortak olmalı.
    if (t.p.root!=alt.p.root or t.tags[-2:-1]!=("TAM_AOR",) or not t.tags[-1].startswith("AGR_")
            or alt.tags[-1:]!=("PART_AOR",) or t.p.chain[:-2]!=alt.p.chain[:-1]):
        return dict(d,reason="kök veya önceki ek zinciri farklı")
    head, aux = (*right,Word(),Word())[:2]
    if not (left and left[0].nominal and head.nominal and head.has("CASE_DAT")
            and aux.finite and aux.p.root=="gel"):
        return dict(d,reason="yönelme ve durum değişimi bağı doğrulanmadı")
    d["frame"] = True
    d["conditional"] = aux.has(*CONDITION)
    if not d["conditional"]:
        return dict(d,reason="durum değişimi yükleminde koşul yok")
    if not complete:
        return dict(d,reason="sağ pencere tamamlanmadı")
    final = predicate(right[2:])
    if final is None:
        return dict(d,reason="koşuldan sonra ayrı ve tek son yüklem yok")
    return dict(d,arms=["kosul"],reason="koşuldan sonra ayrı son yüklem",
                predicate=final.raw,predicate_key=final.key)
