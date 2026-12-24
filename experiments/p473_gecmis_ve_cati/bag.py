"""Kişi ve çatı kararlarını yerel bağlamda ayrı çıkar. Etiketler ölçümde açılır."""
from experiments.p472_yuklem_niteleme.bag import at, lower, paths, unpack, verbs
from experiments.p470_kosul_birlesik_yuklem.bag import person

FLAGS = {
    "K09.4":["eylem_yuklemi","gecmis_olay"],
    "K17.1":["ettiren_katilimci","eylemi_yaptirma_veya_hareket_ettirme"],
    "K17.2":["edilgen_cerceve","etkilenen_one_cikiyor"],
    "K17.3":["ozne_kendi_eyleminden_etkileniyor","donuslu_ek_siniri"],
}
VOICE = {"VOICE_PASS","VOICE_CAUS","VOICE_REFL","VOICE_RECIP"}
CHANGE = {"kıpırda","hareket","yap","art","azal","düş","kalk","dur","in","çık","bin","otur","başla","yüksel"}
SELF = {"giy","hazırla","süsle","temizle","yıka","tara","gizle","boya"}
POSTURE = {"yat","dur","bekle","otur","kal","uzan"}
BOUNDARY = {".","!","?",":",";","…","...","\"","”","“"}


def last_voice(key):
    return next((t for t in reversed(unpack(key)[2]) if t in VOICE),None)


def left(seq,i,width,commas=0):
    for j in range(i-1,max(-1,i-width-1),-1):
        u = seq[j]
        if not at(seq,i,j) or u["raw"] in BOUNDARY or lower(u["raw"]) in {"ama","çünkü","fakat"}:
            break
        if u["raw"]=="," and commas:
            commas -= 1
            continue
        if not u["word"] and not u["raw"].isdigit():
            break
        yield j


def plain(u):
    return [k for k in paths(u) if unpack(k)[3] in ("NOUN","PROPN","PRON") and
            not any(t.startswith("CASE_") for t in unpack(k)[2])]


def has_case(u,tag):
    return any(unpack(k)[2][-1:]==(tag,) and unpack(k)[3] in ("NOUN","PROPN","PRON") for k in paths(u))


def name(u):
    return u["word"] and u["raw"][:1].isupper() and u["raw"].isalpha() and (
        not u["keys"] or any(unpack(k)[1]=="PROPN" for k in paths(u)))


def past_cue(seq,i):
    if at(seq,i,i+1) and lower(seq[i+1]["raw"]) in ("mı","mi","mu","mü") and paths(seq[i+1]):
        return i+1
    if at(seq,i,i-1) and (plain(seq[i-1]) or has_case(seq[i-1],"CASE_ACC") or
            any(unpack(k)[3]=="ADV" for k in paths(seq[i-1]))):
        return i-1
    return None


def subject(seq,i,start):
    # Yer adı ve iki virgülle ayrılmış zaman öbeği eyleyici aramasının dışında kalır.
    earlier = list(left(seq,start,12,2))
    commas = [j for j in range(start-1,max(-1,start-13),-1) if seq[j]["raw"]=="," and at(seq,i,j)]
    aside = set()
    if len(commas)>=2:
        right,first = commas[:2]
        if first+1<right and lower(seq[right-1]["raw"]) in {"sonra","önce","sırasında"}:
            aside.update(range(first+1,right))
    for j in earlier:
        if not at(seq,i,j):
            break
        u = seq[j]
        if j in aside or has_case(u,"CASE_LOC") and not plain(u):
            continue
        if j+1<start and has_case(seq[j+1],"CASE_LOC") and any(
                "POSS_3_SING" in unpack(k)[2] for k in paths(seq[j+1])):
            continue
        if name(u) or lower(u["raw"]) in ("kimse","ben","biz","sen","siz","onlar"):
            return j
        if any("NUMBER_PL" in unpack(k)[2] for k in plain(u)):
            return j
        if j==0 and plain(u):
            return j
    return None


def object_link(seq,i):
    for j in left(seq,i,5):
        u = seq[j]
        if has_case(u,"CASE_ACC"):
            return j
        if any("TAM_PAST" in unpack(k)[2] for k in verbs(u)):
            break
    # Öne taşınan nesne için açık ayrılma ve olumsuz yeterlik birlikte aranır.
    if at(seq,i,i-1) and has_case(seq[i-1],"CASE_ABL") and any(
            {"ABILITY","POLARITY_NEG","VOICE_CAUS"}<=set(unpack(k)[2]) for k in verbs(seq[i])):
        for j in left(seq,i,15,3):
            if j<i-1 and at(seq,i,j+1) and seq[j+1]["raw"]=="," and any(
                    "POSS_3_SING" in unpack(k)[2] for k in plain(seq[j])):
                return j
    return None


def patient(seq,i,embedded):
    # Yer öbeğinin iç adlarını özne diye seçme.
    location = False
    for j in left(seq,i,7):
        u = seq[j]
        if embedded:
            if has_case(u,"CASE_GEN"):
                return j
            continue
        if lower(u["raw"]) in {"ise","de","da","bir","ile","tarafından"}:
            continue
        if has_case(u,"CASE_LOC") and not plain(u):
            location = True
            continue
        if has_case(u,"CASE_DAT") and not plain(u):
            continue
        if location and j>0 and (lower(u["raw"]).endswith("ki") or
                any(unpack(k)[3]=="ADJ" for k in paths(u)) or
                (at(seq,i,j-1) and lower(seq[j-1]["raw"]).endswith("ki"))):
            continue
        if plain(u):
            return j
    return None


def self_link(seq,i,who):
    pronouns = {"1_SING":"ben","1_PLUR":"biz","2_SING":"sen","2_PLUR":"siz"}
    if who in pronouns:
        for j in left(seq,i,6):
            if lower(seq[j]["raw"])==pronouns[who] and any(
                    unpack(k)[1]=="PRON" for k in paths(seq[j])):
                return j
        return None
    if at(seq,i,i-2) and seq[i-1]["raw"]==seq[i-2]["raw"] and seq[i-1]["word"]:
        return i-1
    return next((j for j in left(seq,i,4) if name(seq[j])),None)


def self_motion(seq,i,keys):
    # -n biçiminin kendisi çatı kanıtı sayılmaz. Eksik adayda yalnız ilişki izlenir.
    possible = [k for k in keys if unpack(k)[0] in {"kıpırda","salla","oyna","yuvarla"} and
                unpack(k)[2][-1:]==("CONV_MAKSIZIN",) and last_voice(k) in ("VOICE_REFL","VOICE_PASS")]
    if not possible or not at(seq,i,i-1) or lower(seq[i-1]["raw"])!="hiç":
        return
    for j in range(i+1,min(i+11,len(seq))):
        if not at(seq,i,j) or seq[j]["raw"] in BOUNDARY:
            break
        finite = verbs(seq[j])
        if any(unpack(k)[0] in POSTURE for k in finite):
            return j,[k for k in possible if last_voice(k)=="VOICE_REFL"]
        if any("TAM_PAST" in unpack(k)[2] for k in finite):
            break


def inspect(seq,i,rules):
    u = seq[i]
    keys = paths(u)
    out = dict(position=u["address"],raw=u["raw"],kept=u["keys"],applied=False,branch=None,
               kind=None,anchor=None,actor=None,person=None,signals=[],supported=[],past=False,past_keys=[],
               missing_links=[],reason="yerel kanıt yetersiz")
    if not keys or u["address"] in rules.controls:
        return out

    def gate(b,choices):
        g = rules.review(u["address"],keys,FLAGS[b],source="P473 · olay")
        if g["applied"] or [x["code"] for x in g["branches"]]!=[b]:
            raise ValueError(b)
        return sorted(set(g["compatible"])&set(choices))

    def link(b,kind,choices,j,why,h=None):
        def addr(n):
            return None if n is None else seq[n]["address"]
        missing = [addr(n) for n in (j,h) if n is not None and not paths(seq[n])]
        return dict(out,branch=b,kind=kind,anchor=addr(j),actor=addr(h),person=person(choices) if kind not in ("içerik","zarf-fiil") else None,
                    missing_links=missing,signals=FLAGS[b],supported=gate(b,choices),reason=why)

    finite = [k for k in verbs(u) if unpack(k)[1]=="VERB" and
              not any(t.startswith(("PART_","CONV_","VN_")) for t in unpack(k)[2])]
    past = [k for k in finite if "TAM_PAST" in unpack(k)[2]]
    cue = past_cue(seq,i)
    if past and (cue is not None or (i+1<len(seq) and seq[i+1]["raw"] in BOUNDARY|{",","ve"})
                 or any(t.startswith("AGR_1") for k in past for t in unpack(k)[2])):
        out.update(past=True,past_keys=gate("K09.4",past))
    marker = self_motion(seq,i,keys)
    if marker:
        j,valid = marker
        return link("K17.3","zarf-fiil",valid,j,"kendi hareketi ve duruş yüklemi")
    reflex = [k for k in finite if last_voice(k)=="VOICE_REFL" and unpack(k)[0] in SELF]
    if reflex:
        who = person(reflex)
        j = self_link(seq,i,who)
        if who and (j is not None or not who.startswith("3_")):
            return link("K17.3","dönüşlü",reflex,j,"özne ve kendi üzerinde gerçekleşen eylem")
    passive = [k for k in keys if last_voice(k)=="VOICE_PASS" and "PART_FUT" in unpack(k)[2]
               and unpack(k)[3]=="NOUN" and any(t.startswith("POSS_") for t in unpack(k)[2])]
    if passive:
        j = patient(seq,i,True)
        if j is not None:
            return link("K17.2","içerik",passive,j,"iyelikli yan cümle ve etkilenen ilgi öbeği")
    passive = [k for k in finite if last_voice(k)=="VOICE_PASS"]
    if passive:
        j = patient(seq,i,False)
        if j is not None:
            return link("K17.2","edilgen",passive,j,"örtük eyleyen ve öne çıkan ad")
    caus = [k for k in finite if last_voice(k)=="VOICE_CAUS" and unpack(k)[0] in CHANGE]
    if caus:
        j = object_link(seq,i)
        who = person(caus)
        if j is not None and who:
            h = subject(seq,i,j) if who.startswith("3_") else None
            if h is not None or not who.startswith("3_"):
                return link("K17.1","ettirgen",caus,j,"ettiren ve etkilenen öge",h)
    base = [k for k in past if not last_voice(k)]
    if base and out["past"] and cue is not None:
        return link("K09.4","geçmiş",base,cue,"geçmiş zaman, kişi ve yerel yargı")
    return out
