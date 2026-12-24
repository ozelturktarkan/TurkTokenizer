"""Sadece görülen yüzey, sınırlar ve mevcut adaylarla dört arayüz ilişkisi."""
import re
from experiments.p453_arac_adi.bag import unpack, lower

FLAGS = {
    "K07.1": ("etiket_ad_siniri", "hedef_belirtili_nesne"),
    "K07.2": ("arac_adi_sonu", "ortam_bildiriyor"),
    "K07.3": ("arac_adi_sonu", "ilgi_bagi_hedeften_basliyor"),
    "K07.4": ("muhataba_yonelik_is", "hedef_komut_yuklemi"),
}
TAGS = dict(zip(FLAGS, ("CASE_ACC","CASE_LOC","CASE_GEN","TAM_IMP")))
SUFFIX = (("CASE_GEN",r"n?[ıiuü]n"), ("CASE_LOC",r"n?[dt][ae]"), ("CASE_ACC",r"[yn]?[ıiuü]"))
TOOL = ("ma","me","ıcı","ici","ucu","ücü","ıcısı","icisi","ucusu","ücüsü","yıcısı","yicisi","yucusu","yücüsü")


def title(units, i):
    if i < 0 or i >= len(units):
        return None
    u = units[i]
    m = re.fullmatch(r"([^\W\d_]+)['’]([^\W\d_]+)", u["raw"])
    if not u["word"] or u["group"] is None or not m or not m[1][0].isupper():
        return None
    case = next((t for t,pat in SUFFIX if re.fullmatch(pat,lower(m[2]))),None)
    if not case:
        return None
    j = i
    while j:
        v = units[j-1]
        if (not v["word"] or v["group"]!=u["group"] or not v["raw"].isalpha()
                or not v["raw"][0].isupper() or units[j]["start"]!=v["end"]+1):
            break
        j -= 1
    return dict(case=case, members=[w["address"] for w in units[j:i+1]],
                span=[units[j]["start"],u["start"]+len(m[1])],
                tool=j<i and lower(m[1]).endswith(TOOL))


def evidence(u, kind):
    if not u["word"] or not u["complete"]:
        return []
    out = []
    for key in u["keys"]:
        root, pos, tags, end = unpack(key)
        raw = lower(u["raw"])
        if "POLARITY_NEG" in tags:
            continue
        if kind == "command":
            ok = end=="VERB" and tags[-2:]==("TAM_IMP","AGR_2_PLUR")
        elif kind == "click":
            ok = (raw.startswith(("tıkla","seç","işaretle")) and
                  (tags[-2:]==("TAM_IMP","AGR_2_PLUR") or any(t.startswith("CONV_") for t in tags)))
        elif kind == "setting":
            ok = ((root=="var" and "COP_GENERAL" in tags) or
                  (root=="ol" and "PART_DIK" in tags and "CASE_LOC" in tags) or
                  (raw.startswith(("kullanıl","çalıştırıl","görüntülen","açıl","yapılandırıl")) and
                   any(t.startswith(("VN_","PART_","TAM_")) for t in tags)))
        elif kind == "genitive":
            ok = ("POSS_3_SING" in tags or "POSS_3_PLUR" in tags) and any(
                t.startswith(("VN_","PART_")) for t in tags)
        else:
            raise ValueError(kind)
        if ok:
            out.append(key)
    return out


def relation(units, i):
    u = units[i]
    name = title(units,i)
    def link(code, j, evidence_keys, why):
        return dict(branch=code, anchor=units[j]["address"], anchor_keys=evidence_keys,
                    reason=why, span=name["span"], members=name["members"])
    if not name:
        name = title(units,i-1)
        if (name and name["case"]=="CASE_ACC" and units[i-1]["group"]==u["group"]
                and u["start"]==units[i-1]["end"]+1 and evidence(u,"command")
                and (i+1==len(units) or units[i+1]["raw"] in (".","!"))):
            acc = [k for k in units[i-1]["keys"] if "CASE_ACC" in unpack(k)[2]]
            return link("K07.4",i-1,acc,"adın dışında ikinci çoğul emir")
        return None
    case = name["case"]
    if case!="CASE_ACC" and not name["tool"]:
        return None
    kind,branch,window = {"CASE_ACC":("click","K07.1",1), "CASE_LOC":("setting","K07.2",10),
                          "CASE_GEN":("genitive","K07.3",8)}[case]
    for j in range(i+1,min(len(units),i+window+1)):
        v = units[j]
        if v["group"]!=u["group"] or v["start"]!=units[j-1]["end"]+1:
            break
        if j==i+1 and case=="CASE_LOC" and v["raw"]==",":
            continue
        if not v["word"] or title(units,j) or lower(v["raw"]) in ("ve","veya","ama","fakat"):
            break
        keys = evidence(v,kind)
        if keys:
            return link(branch,j,keys,{"click":"etikete yönelen seçim",
                        "setting":"araç içinde kullanım veya bulunma",
                        "genitive":"iyelikli yan cümle"}[kind])
        if any(any(t.startswith("TAM_") and t!="TAM_IMP" for t in unpack(k)[2])
               for k in v["keys"]) and all(unpack(k)[3]=="VERB" for k in v["keys"]):
            break
    return None


def inspect(units, i, rules):
    u = units[i]
    k = u["address"]
    out = dict(position=k, raw=u["raw"], kept=u["keys"], complete=u["complete"],
               relation=None, supported=[], signals=[], status="defer", applied=False)
    if not u["word"] or u["group"] is None or k in rules.controls:
        return out
    link = relation(units,i)
    if not link or set(link["members"]+[link["anchor"]]) & set(rules.controls):
        return out
    code = link["branch"]
    out.update(relation=link, signals=list(FLAGS[code]))
    if not u["complete"] or not u["keys"]:
        out["status"] = "no_candidates" if not u["keys"] else "incomplete"
        return out
    decision = rules.review(k,u["keys"],FLAGS[code],source="P466 · arayüz")
    if decision["applied"] or [v["code"] for v in decision["branches"]]!=[code]:
        raise ValueError(code)
    keep = decision["compatible"]
    if code=="K07.4":
        keep = [x for x in keep if x in evidence(u,"command")]
    out.update(supported=keep, status="supported" if keep else "missing_reading")
    return out
