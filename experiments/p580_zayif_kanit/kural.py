"""Sabit taban ve alternatif okuma için adres ve kaynak etiketinden bağımsız ek kanıt."""
import re
from experiments.p576_yirmi_alternatif.kural import Word

ARMS = ("dar","genis")
WIDE = ("genis",)
# Tırnak işaretleri ayrı birimler olabilir. Satır sınırını aşma.
OPEN = re.compile(r"(\x60\x60|''|[\"“‘«])[ \t\u00a0]*\Z")
CLOSE = {"\x60\x60":"''", "''":"''", '"':'"', "“":"”", "‘":"’", "«":"»"}


def quoted(before, after, heads):
    opening = OPEN.search(before)
    if not opening:
        return False
    rest = after
    for word in heads:
        spaced = rest.lstrip(" \t\u00a0")
        if not word.raw or spaced == rest or not spaced.startswith(word.raw):
            return False
        rest = spaced[len(word.raw):]
    return rest.lstrip(" \t\u00a0").startswith(CLOSE[opening[1]])


def evidence(t, q, left, right, before, after):
    l,m = (*left,Word(),Word())[:2]
    r,s,u = (*right,Word(),Word(),Word())[:3]
    same_root = t.p.root == q.p.root
    if q.end == "ADJ" and r.nominal:
        if q.part and q.has("PART_FUT") and q.starts("POSS_") and t.end == "NOUN":
            if s.starts("CONV_") and (r.starts("POSS_") or r.has("CASE_ACC")):
                return ARMS, "kişi ekli gelecek sıfat-fiili, çekimli ad başı ve zarf-fiil"
            if r.has("CASE_GEN") and s.pos == "ADV" and u.end == "ADJ":
                return ARMS, "kişi ekli gelecek sıfat-fiili ve ilgi ekli adın ardından derece öbeği"
            return (), "gelecek sıfat-fiili için ikinci bağ eksik"
        if q.has("PART_AOR") and t.finite and t.has("TAM_AOR") and same_root and r.has("CASE_DAT"):
            if s.finite and s.p.root == "gel" and l.nominal:
                return ARMS, "eylem öncesinde yönelme hâlli baş ve durum değişimi"
            if s.finite and s.p.root == "gel":
                return WIDE, "yönelme hâlli baş ve durum değişimi"
        if q.pos == "ADJ" and not q.tags:
            if t.pos == "ADV" and same_root:
                if l.form == "en" and l.pos == "ADV" and not r.starts("CASE_"):
                    if s.nominal and u.has("CASE_LOC") and any(w.finite for w in right[3:6]):
                        return ARMS, "üstünlük, yer veya zaman öbeği ve son yüklem"
                    if r.has("VN_IS","VN_MA") and any(w.finite for w in right[1:6]):
                        return WIDE, "üstünlük ardından eylem adı ve yüklem"
                if l.nominal and not r.tags and s.part and s.has("CASE_ABL") and s.starts("POSS_"):
                    if m.has("TAM_COND","COP_COND") or u.pos == "ADV":
                        return ARMS, "iki ad arasında niteleme ve ayrılma hâlli yan cümle"
                    return WIDE, "ad başı ardından ayrılma hâlli yan cümle"
            if t.pos == "NOUN" and same_root and not t.tags:
                if l.has("CASE_DAT") and r.part and r.p.root in {"gel","ol"}:
                    if r.starts("POSS_") and s.pos == "ADP":
                        return ARMS, "yönelme, yardımcı fiilin kişi ekli sıfat-fiili ve ilgeç"
                    return WIDE, "yönelme ve yardımcı fiil"
                if quoted(before,after,[r]) and not r.tags:
                    if t.raw.istitle() and r.raw.istitle():
                        return ARMS, "tırnak içinde iki büyük harfli sözcük ve yalın ad başı"
                    return WIDE, "tırnak içindeki yalın adın önünde niteleyici"
                if s.nominal and quoted(before,after,[r,s]):
                    if r.has("A_NESS") and (s.has("POSS_3_SING") or s.possible("NOUN","POSS_3_SING")):
                        return ARMS, "tırnak içindeki türemiş ad ve iyelikli baş olasılığı"
                    return WIDE, "tırnak içindeki iki adın önünde niteleyici"
            if (t.pos == "NOUN" and not same_root and t.has("POSS_3_SING") and not before.strip()
                    and r.has("NUMBER_PL") and not r.starts("POSS_","CASE_")):
                if s.pos == "DET" and u.has("REL_KI_ADJ"):
                    return ARMS, "cümle başında çoğul ad ve ayrı ilgi sıfatı öbeği"
                if s.pos == "DET":
                    return WIDE, "çoğul adın ardından yeni belirleyici"
    if (q.pos == "ADV" and not q.tags and t.pos == "NOUN" and not t.tags
            and same_root and l.pos == "CONJ" and m.end in {"ADJ","ADV"} and r.finite):
        if r.has("ABILITY") and (not s.raw or s.raw in {".","!","?"}):
            return ARMS, "bağlaçla sıralı niteleyiciler ve sonda yeterlik yüklemi"
        if r.has("ABILITY") or (not s.raw or s.raw in {".","!","?"}):
            return WIDE, "bağlaçla sıralı niteleyiciler ve çekimli yüklem"
    return (), "bağımsız ek kanıt yok"


def decision(t, q, left, right, before, after, paths, base_paths):
    support, reason = evidence(t,q,left,right,before,after)
    shared = any(ids in base_paths for ids in paths)
    if shared:
        mode = "ortak kimlik"
    elif len(paths) != 1 or not paths[0]:
        mode = "tekil fiziksel yol yok"
    elif any(side and side[0].form == t.form for side in (left,right)):
        mode = "bitişik tekrar"
    elif support:
        mode = "öneri"
    else:
        mode = "erteleme"
    return dict(arms=list(support) if mode=="öneri" else [], support=list(support),
                reason=reason, mode=mode, same_ids=shared, ids=paths[0] if len(paths)==1 else [])
