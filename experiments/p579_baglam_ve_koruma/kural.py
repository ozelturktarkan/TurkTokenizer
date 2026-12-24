"""Öneri denetimi. Sözcük adresi, veri kümesi ve kaynak etiketi burada yok."""
import re
from experiments.p546_ortak_baglam.baglam import lower, path
from experiments.p576_yirmi_alternatif.kural import Word

ARMS = ("baglam", "soru")
PARTICLES = {"mı", "mi", "mu", "mü"}
# Seçenekler arasında virgül ve noktalı virgül olabilir. Cümle sonunu aşma.
BOUNDARY = re.compile(r"[.!?…:\r\n]")
WORDS = re.compile(r"[^\W\d_]+", re.UNICODE)


def question(before, after):
    left = WORDS.findall(lower(BOUNDARY.split(before)[-1]))[-12:]
    right = WORDS.findall(lower(BOUNDARY.split(after)[0]))[:12]
    i = next((n for n in range(len(left)-1,-1,-1) if left[n] in PARTICLES), None)
    j = next((n for n,v in enumerate(right[:3]) if v in PARTICLES), None)
    if i is None or j is None or i == 0 or j == 0:
        return False, ()
    # İki soru odağından sonra tekrar eden öbek, salt soru parçacığından güçlüdür.
    a, b = left[i+1:], right[j+1:]
    pairs = set(zip(a, a[1:]))
    shared = next(((x,y) for x,y in zip(b,b[1:]) if (x,y) in pairs
                   and x not in PARTICLES and y not in PARTICLES), ())
    return True, shared


def decide(key, alt, left, right, before, after):
    p, q = path(key), path(alt)
    l, m = (*left, Word(), Word())[:2]
    r, s = (*right, Word(), Word())[:2]

    def vote(arms, family, reason, paired=False, shared=()):
        return dict(arms=list(arms), family=family, reason=reason, paired=paired, shared=list(shared))

    if q.pos == "CONJ" and "COP_COND" in p.tags:
        paired, shared = question(before, after)
        if shared:
            return vote(ARMS, "seçenek", "iki soru odağı ve tekrarlanan öbek", True, shared)
        if paired:
            return vote(("soru",), "seçenek", "iki soru odağı var, ortak öbek yok", True)
        return vote((), "seçenek", "iki taraflı soru kanıtı eksik")

    if p.pos == "DET" and q.pos == "PRON":
        # Çekimli okuma tek başına gösterme zamirini kanıtlamaz.
        if r.finite and (r.has("TAM_COND","COP_COND") or r.possible("NOUN")):
            return vote((), "gösterme", "sağdaki koşul veya ad okuması belirsiz")
        if r.finite and not (l.has("CASE_ACC") and s.raw in (".", "!", "?")):
            return vote((), "gösterme", "çekimli fiil yanında bağımsız nesne ve son sınır eksik")

    if q.pos == "ADP" and p.pos in ("ADJ", "ADV"):
        if l.pos == "NUM" or l.raw[:1].isdigit():
            return vote((), "miktar", "sayıdan sonra miktar nitelemesi")
        if l.has("CONV_MADAN") or (l.pos == "VERB" and l.has("VN_MA") and l.has("CASE_ABL")):
            return vote(ARMS, "zaman", "eylem adı ve ayrılma ya da olumsuz zarf-fiil")
        return vote((), "zaman", "yalnız ayrılma hâli zaman bağına yetmiyor")

    if p.pos == q.pos == "NOUN" and "POSS_3_SING" in p.tags and "POSS_2_SING" in q.tags:
        if l.has("CASE_GEN") and m.has("CASE_GEN"):
            return vote((), "iyelik", "ardışık iki tamlayanın kapsamı belirsiz")
        if "CASE_DAT" in q.tags and r.has("TAM_IMP") and r.has("AGR_2_SING"):
            if l.has("TAM_IMP") or any(w.finite for w in right[1:3]):
                return vote((), "emir", "komşu emir veya aktarım yüklemi")
            # Çözümlemesi bulunmayan komşuda yalnız belirgin koşul yüzeyleri destek verir.
            cond = l.has("TAM_COND","COP_COND") or (
                not l.key and l.form.endswith(("yorsa","dıysa","diyse","duysa","düyse")))
            terminal = len(right) == 1 or s.raw in (".", "!", "?", "…")
            if cond and terminal:
                return vote(ARMS, "emir", "koşul ardından öbek sonunda tekil emir")
            return vote((), "emir", "emrin kişisi sahip için tek başına yetersiz")
    return vote(ARMS, "diğer", "önceki bağlam desteğini koru")
