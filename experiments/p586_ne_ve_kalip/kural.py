"""İki kol da yalnız mevcut 'ne' adayları ve değişmemiş komşular ile çalışır."""
from experiments.p578_tum_adaylar.kural import Word

ARMS = ("kalip","baglam")
BOUND = {".",",","!","?",";",":","…","—","(",")","“","”",'"'}
COND = ("TAM_COND","COP_COND")


def plain(w,pos):
    return bool(w.key and w.p.root=="ne" and w.pos==w.end==pos and not w.tags)


def cue(left,right,adj_hint=False):
    """Yalnız aynı öbekteki yerel bağları değerlendir. Komşuya yeni yol önerme."""
    l = left[0] if left else Word()
    local = []
    for w in right:
        if w.raw in BOUND:
            break
        local.append(w)
    r,s,u = (*local,Word(),Word(),Word())[:3]
    if r.form=="kadar":
        if l.form=="her" and l.pos=="DET" and r.pos=="ADP":
            for a,b in zip(local[1:],local[2:]):
                if a.has(*COND) and b.form in {"da","de"} and b.pos=="CONJ":
                    return "her ne kadar","PRON","belirleyici, ilgeç, koşul ve bağlaç aynı öbekte"
            return "her ne kadar","","koşul ve bağlaç birlikte görülmedi"
        return "ne kadar","","tek başına derece veya soru ifadesi"
    if r.form in {"da","de"}:
        return "ne de","","ikinci bağlaç veya kalıp mevcut seçimi korur"
    # İkinci ne bağımsız biçimde bağlaç seçilmiş olmalı. İlk konumdan geri besleme yok.
    for j,w in enumerate(local):
        if j<2:
            continue
        first = local[:j]
        rest = local[j+1:]
        if w.form=="ne" and len(rest)>=2 and rest[0].form in {"de","da"}:
            if (plain(w,"CONJ") and rest[0].pos=="CONJ" and r.nominal and rest[1].nominal
                    and r.p.root==rest[1].p.root and any(x.finite for x in first[1:])):
                return "ne … ne de","CONJ","iki kolda aynı ad, arada yüklem ve doğrulanmış ikinci bağlaç"
            return "ne … ne de","","paralellik veya ikinci bağın kanıtı eksik"
        if w.form=="nede":
            # Bitişik yazım bir ipucu. 'nede' birimi ve yazımı sabit kalır.
            if (w.pos=="PRON" and w.has("CASE_LOC") and r.nominal and len(rest)>=3
                    and first[-1].has("CASE_DAT") and rest[0].has("CASE_DAT") and rest[1].nominal
                    and first[-2].finite and rest[2].finite
                    and first[-2].has("TAM_AOR") and rest[2].has("TAM_AOR")):
                return "ne … nede","CONJ","iki geniş zaman yüklemi ve iki yönelme, bitişik komşu sabit"
            return "ne … nede","","bitişik biçim tek başına yeterli değil"
    if (not left or l.raw in {",","—",":"}) and s.pos=="NOUN" and s.has("NUMBER_PL") and (
            s.has("COP_PAST") and s.starts("AGR_") and u.pos=="PRON" and u.has("NUMBER_PL")):
        if r.end=="ADJ":
            return "derece","ADV","sıfat, çoğul ad yüklemi ve çoğul zamir"
        if not r.key and adj_hint:
            return "derece","ADV","BPE komşusunun sıfat adayı, çoğul ad yüklemi ve çoğul zamir"
    if any(x.form=="ne" for x in local):
        return "tekrar","","tekrar tek başına bağlaç kanıtı değil"
    return "diğer","","yeni bağlam kanıtı yetersiz"


def decide(t,old,choices,left,right,adj_hint=False):
    family,pos,why = cue(left,right,adj_hint)
    result = dict(arms=[],mode="koru",family=family,wanted=pos,reason=why,alt="",ids=[],hint=adj_hint)
    if not pos:
        return result
    if pos=="PRON":
        # P585'te eklenen ad kararını yalnız kalıbın içinde geri al.
        if not (plain(t,"NOUN") and plain(old,"PRON")):
            return dict(result,reason="geri alınacak eski zamirden ada geçiş yok")
    elif not (plain(t,"PRON") and t.key==old.key):
        return dict(result,reason="mevcut bağlaç, zarf veya önceki seçim sabit")
    matches = [x for x in choices if plain(Word(t.raw,x["key"]),pos)]
    if len(matches)!=1:
        return dict(result,reason="tür için tekil aday yok")
    win = matches[0]
    if pos=="PRON" and win["key"]!=old.key:
        return dict(result,reason="önceki zamir yoluyla uyuşmuyor")
    base = next(x for x in choices if x["key"]==t.key)
    if len(win["paths"])!=1 or not win["paths"][0] or win["paths"][0] in base["paths"]:
        return dict(result,reason="tek ve farklı fiziksel dizi yok")
    return dict(result,arms=list(ARMS) if pos=="PRON" else ["baglam"],
                mode="öneri",alt=win["key"],ids=win["paths"][0])
