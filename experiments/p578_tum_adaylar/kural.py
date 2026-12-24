"""Kanonik aday başına yerel bağlam kanıtı. Kaynak, adres ve grup girdisi yok."""
from experiments.p576_yirmi_alternatif.kural import Word, path

ARMS = ("dar", "genis")
OWNER = {"ben": "POSS_1_SING", "sen": "POSS_2_SING",
         "biz": "POSS_1_PLUR", "siz": "POSS_2_PLUR"}


def difference(a, b):
    if a.root != b.root:
        return "kök"
    if a.pos != b.pos:
        return "kök türü"
    if a.end != b.end:
        return "son tür"
    if a.chain != b.chain:
        return "ek zinciri"
    return "aynı"


def evidence(t, key, left, right):
    """3 bağımsız ipuçları birlikte, 2 yerel destek, 1 zayıf ipucu, 0 kanıt yok."""
    q = Word(t.raw, key, t.keys)
    p = q.p
    l, m = (*left, Word(), Word())[:2]
    r, s, u = (*right, Word(), Word(), Word())[:3]
    plain = not q.tags
    end = not right or r.raw in (".", "!", "?", "…", ";")
    if q.end == "NOUN" and l.pos == "PRON" and l.has("CASE_GEN"):
        own = OWNER.get(l.p.root)
        if own and q.has(own):
            if r.has("CASE_DAT") and any(v.finite for v in right[1:4]):
                return 3, "kişi uyumlu tamlayan, yönelme öbeği ve ayrı yüklem"
            return 2, "kişi uyumlu açık tamlayan"
    if q.pos == "CONJ" and plain and any(path(k).tags[:1] == ("COP_COND",) for k in t.keys):
        question = any(v.form in ("mı","mi","mu","mü") for v in right[:3])
        if question and ((l.form in ("mı","mi","mu","mü")) or (l.raw in (";",",") and s.pos)):
            return 3, "seçenek sınırı ve sağdaki soru parçacığı"
        if not left and r.part and s.part:
            return 2, "öbek başında ardışık iki fiilimsi"
    if q.pos == "PRON" and plain and t.pos == "DET":
        if r.finite and not r.possible("VERB", "PART_MIS") and not r.possible("VERB", "PART_FUT"):
            if l.has("CASE_ACC") and s.raw in (".", "!", "?"):
                return 3, "belirtmeli nesne, bağımsız zamir ve son yüklem"
            return 2, "belirleyiciden sonra ad başı yerine çekimli fiil"
        if r.pos == "ADV" and s.finite and u.raw in (".", "!", "?"):
            return 2, "zarf ve cümle sonu yüklemi"
    if q.pos == "PRON" and q.tags == ("CASE_ABL",) and t.pos == "NOUN" and p.root == t.p.root:
        if r.finite and r.starts("AGR_2_") and l.has("CASE_DAT","CASE_ACC"):
            return 3, "hâlli tümleç ve ikinci kişi yüklemi arasında yer zamiri"
        if r.finite and r.starts("AGR_2_"):
            return 2, "ikinci kişi yükleminden önce ayrılma hâlli zamir"
    if q.pos == "ADJ" and plain and t.pos == "ADP" and not l.has("CASE_DAT"):
        if l.form == "en" and l.pos == "ADV" and r.nominal and s.finite:
            return 3, "üstünlük zarfı, ad başı ve yüklem"
        if r.pos == "DET" and s.nominal and (u.finite or u.part) and l.end == "ADV":
            return 3, "zarf ve belirleyici arasında ad nitelemesi"
        if r.nominal and s.nominal and (u.part or u.starts("INF_","VN_")):
            return 2, "yönelme olmadan iki ad ve eylem"
    if q.pos == "DET" and plain and t.pos == "ADJ":
        if r.pos == "DET" and s.has("CASE_DAT") and u.end == "ADJ":
            return 2, "belirleyiciler, yönelme ve niteleyici"
        if r.nominal and r.has("NUMBER_PL") and r.starts("POSS_") and s.finite:
            return 2, "iyelikli çoğul ad ve yüklem"
    if q.pos == "ADP" and plain and (l.has("CONV_MADAN") or l.has("CASE_ABL")):
        if r.nominal and (s.part or s.finite):
            return 2, "ayrılma veya olumsuz zarf-fiil ardından zaman öbeği"
    if q.pos == "ADV" and plain and t.pos == "ADJ" and r.end == "ADJ" and s.part and u.nominal:
        return 2, "niteleyici, sıfat-fiil ve ad başı"
    if q.part and q.has("PART_FUT") and q.end == "ADJ" and not q.starts("POSS_"):
        if r.finite and r.p.root == "ol" and r.has("TAM_COND","COP_COND"):
            return 3, "gelecek sıfat-fiili ve koşullu yardımcı fiil"
        if r.pos == "ADP" and s.end in ("ADJ","VERB") and q.has("POLARITY_NEG"):
            return 2, "olumsuz sıfat-fiil, ilgeç ve derece"
        if r.nominal and r.has("CASE_LOC") and r.starts("COP_"):
            return 2, "sıfat-fiil ve bulunma hâlli yüklem"
    if q.pos == "NOUN" and q.end == "NOUN":
        if q.has("POSS_3_SING") and not q.starts("CASE_"):
            if l.has("VN_MA") and r.starts("COP_") and (r.starts("POSS_2_") or (r.pos == "PRON" and r.has("CASE_GEN"))):
                return 3, "eylem adı ve ikinci kişi iyelikli yüklem"
            if l.nominal and not l.tags and r.pos == "CONJ" and s.pos == "CONJ" and u.pos == "NUM":
                return 2, "ad tamlaması ve seçenekli nicelik"
            if l.nominal and not l.tags and r.has("VN_MA") and r.starts("POSS_") and s.finite:
                return 2, "eksiz tamlayan, eylem adı ve yüklem"
        if q.has("CASE_ACC") and not q.starts("POSS_") and l.pos == "CONJ" and m.nominal and not m.tags:
            if r.has("CASE_DAT") and s.has("CONV_IP") and not s.has("VOICE_PASS"):
                return 3, "sıralı nesne, yönelme ve etken zarf-fiil"
            if r.nominal and s.has("CONV_ARAK") and any(v.has("TAM_IMP") for v in right[2:6]):
                return 3, "sıralı nesne, birleşik eylem ve emir"
        if q.has("POSS_2_SING") and q.has("CASE_DAT"):
            if r.has("TAM_IMP") and r.starts("AGR_2_SING") and not any(v.has("CASE_GEN") for v in left[:3]):
                return 2, "yönelme ve ikinci tekil emir"
    # Bu ipuçları tek başına yol değiştiremez. Tüm adayların karşılaştırmasında gösterilir.
    if q.part and q.end == "ADJ" and r.nominal:
        return 1, "sağda olası ad başı"
    if q.end == "NOUN" and q.starts("POSS_") and l.has("CASE_GEN"):
        return 1, "solda olası tamlayan"
    if q.end == "NOUN" and q.has("CASE_ACC") and r.finite and not r.has("VOICE_PASS"):
        return 1, "etken yüklemin olası nesnesi"
    if q.finite and end:
        return 1, "öbek sonunda çekimli fiil"
    if q.end in ("ADJ", "DET") and r.nominal:
        return 1, "ad öncesi niteleyici"
    if q.end == "ADV" and (r.finite or r.part):
        return 1, "eylem öncesi zarf"
    return 0, "ayırıcı kanıt yok"


def compare(t, candidates, left, right, counts, protected=False):
    """Tüm okumaları puanla. Eşitlikte sıklık veya aday sırası kararı değiştiremez."""
    ranked = []
    for v in candidates:
        k = v["key"]
        grade, reason = evidence(t, k, left, right)
        ranked.append(dict(v, grade=grade, reason=reason, train=counts.get(k, 0),
                           difference=difference(t.p, path(k))))
    ranked.sort(key=lambda x: (-x["grade"], x["key"]))
    base = next(x for x in ranked if x["key"] == t.key)
    best = ranked[0]
    top = [v for v in ranked if v["grade"] == best["grade"]]
    result = dict(arms=[], alt="", ids=[], choices=ranked, grade=best["grade"], tied=len(top),
                  base_grade=base["grade"])
    if protected:
        why = "önceki ek seçim sabit"
    elif any(side and side[0].form == t.form for side in (left, right)):
        why = "bitişik ikileme ayrı kontrol"
    elif len(top) != 1:
        why = "eşit kanıt"
    elif best is base:
        why = "taban önde"
    elif best["grade"] < 2:
        why = "kanıt zayıf"
    elif len(best["paths"]) != 1:
        why = "tekil kodlanabilir yol yok"
    elif best["paths"][0] in base["paths"]:
        why = "aynı fiziksel kimlik"
    else:
        why = best["reason"]
        arms = list(ARMS) if best["grade"] == 3 and ranked[1]["grade"] <= 1 else ["genis"]
        result.update(arms=arms, alt=best["key"], ids=best["paths"][0])
    return dict(result, why=why)
