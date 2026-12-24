"""Kural girdileri yalnız sözcükler, fiziksel adaylar ve cümle içi komşulardır."""
from dataclasses import dataclass
from experiments.p570_iyelik_ve_belirtme.kural import Cue,path,pair

ARMS=("yapisal","genis")
WIDE=("genis",)

@dataclass(frozen=True)
class Word(Cue):
    keys:tuple=()

    def possible(self,pos,*tags):
        return any(path(k).pos==pos and all(tag in path(k).tags for tag in tags) for k in self.keys)

    @property
    def nominal(self):
        return self.end in ("NOUN","PROPN")

    @property
    def abl(self):
        return self.has("CASE_ABL") or ("'" in self.form and self.form.endswith(("dan","den","tan","ten")))

def decide(t,alt,left,right,*,same_ids=False,parallel=False):
    """En yakın komşu baştadır. Aynı kimlikli rakipler ayrıca raporlanır."""
    def keep(reason):
        return (),reason
    if not (t.key and alt and t.key!=alt and t.key in t.keys and alt in t.keys):
        return keep("geçersiz aday çifti")
    p,q=t.p,path(alt)
    l,m,n=(*left,Word(),Word(),Word())[:3]
    r,s,u=(*right,Word(),Word(),Word())[:3]
    if same_ids:
        if p.end=="ADJ" and q.end=="NOUN" and t.part:
            for head in right[:4]:
                if head.nominal:
                    return keep("aynı kimlikler, sağda olası ad başı, kaynak okumasını incele")
                if head.end not in {"NUM","ADJ","DET","ADV"}:
                    break
        return keep("aynı fiziksel kimlikler, çözümlemeyi ayrı incele")
    if p.pos=="VERB" and q.pos=="CONJ" and t.has("TAM_AOR") and not q.tags:
        # Tekrarlanan bağlaç, iki ayrı ayrılma öbeği ve sonrasında yüklem.
        seen=next((i for i,v in enumerate(left) if v.pos=="CONJ" and v.form==t.form),None)
        if seen is not None and seen>0 and any(v.has("CASE_ABL") for v in left[:seen]):
            for i,v in enumerate(right):
                if v.abl and any(z.finite for z in right[i+1:]):
                    return (ARMS if v.has("CASE_ABL") else WIDE),"yinelenen bağlaç ve iki ayrılma öbeği"
        return keep("bağlaçta ikinci öbek veya yüklem eksik")
    if p.pos=="PRON" and q.pos=="DET":
        if r.raw in {",",":",";","."}:
            return keep("noktalama öbek sınırı, belirleyici için baş yok")
        return keep("zamir yerine belirleyici için bağımsız kanıt yok")
    if p.pos=="DET" and q.pos=="PRON" and not p.tags and not q.tags:
        if (r.finite and r.has("TAM_EVID") and r.possible("VERB","PART_MIS")
                and s.nominal and s.has("POSS_3_SING") and u.raw in {"!","?",".","…"}):
            return WIDE,"çekimli ve sıfat-fiil rakipleri, iyelikli yüklem adı"
        return keep("gösterme öbeği belirsiz")
    if p.pos=="ADP" and q.pos=="CONJ":
        if (l.pos==r.pos=="NOUN" and not l.tags and not r.tags and l.p.root!=r.p.root
                and s.p and s.p.root=="ara" and s.has("POSS_3_SING") and s.has("CASE_LOC")
                and (u.pos=="NUM" or u.raw[:1].isdigit())):
            return WIDE,"iki yalın ad, bulunma hâlli aralık ve nicelik"
        return keep("aralık için dengeli iki ad veya nicelik eksik")
    if pair(t.key,alt) and q.tags[-1]=="CASE_ACC":
        if r.pos!="VERB" or r.has("VOICE_PASS") or r.p.root in {"ol","bulun","kal","i","gel","git"}:
            return keep("etken nesne bağlantısı yok, tamlama olasılığını koru")
        if any(v.has("CASE_GEN") for v in left[:3]):
            return keep("yakın tamlayan")
        if r.finite and parallel:
            return ARMS,"virgülün iki yanında aynı çekimli yüklem"
        if (r.finite and m.form=="en" and m.pos=="ADV" and l.possible("ADJ")
                and n.has("CASE_DAT") and not l.starts("CASE_")):
            return ARMS,"yönelme öbeği, üstünlük derecesi ve etken yüklem"
        if (l.pos=="NOUN" and not l.tags and m.pos=="CONJ" and r.has("CONV_IP")
                and any(v.finite and v.has("TAM_IMP") for v in right[1:4])):
            return WIDE,"sıralı öbek, bağlayıcı zarf-fiil ve emir"
        if (l.has("CASE_ACC") and l.possible("NOUN","POSS_3_SING") and r.finite
                and s.pos=="PRON" and s.has("CASE_ACC") and u.finite):
            return WIDE,"solda iyelik rakibi ve iki ayrı nesne-yüklem zinciri"
        return keep("iyeliği kaldıracak bağımsız nesne kanıtı yok")
    if p.pos=="ADJ" and q.pos=="ADV" and not p.tags and not q.tags:
        if r.form==t.form or l.form==t.form:
            tail=right[1:] if r.form==t.form else right
            for i,v in enumerate(tail[:4]):
                if i and v.part and v.has("PART_AN") and any(w.nominal for w in tail[i+1:i+3]):
                    return WIDE,"ikileme, aradaki öbek ve sıfat-fiil başı"
            return keep("ikilemenin eylem bağı yetersiz")
        if (r.part and r.has("CASE_ACC") and r.starts("POSS_") and s.finite
                and (l.pos=="ADP" or l.nominal) and (r.has("POLARITY_NEG") or r.has("ABILITY"))):
            return ARMS,"belirtmeli yan cümlede yeterlik veya olumsuzluk ve ana yüklem"
        if (r.part and r.has("PART_DIK") and r.starts("POSS_1_","POSS_2_")
                and s.pos=="DET" and u.nominal and not l.has("CASE_GEN")):
            return ARMS,"kişili sıfat-fiil ile belirleyicinin ardından açık ad başı"
        if (r.finite and r.starts("AGR_2_") and l.starts("CONV_") and s.has("REL_KI_ADJ")):
            return ARMS,"zarf-fiil ve ikinci kişi yüklemi ardından ilgi sıfatı"
        if (r.part and r.has("PART_AN") and s.nominal and s.has("NUMBER_PL")
                and not r.has("VOICE_PASS") and not left):
            return WIDE,"öbek başı, etken sıfat-fiil ve çoğul ad"
        if (l.pos=="ADV" and r.finite and r.has("TAM_EVID") and r.possible("VERB","PART_MIS")
                and s.nominal and s.has("CASE_ABL") and u.pos=="CONJ"):
            return WIDE,"zarf ardından öğrenilen geçmiş ve sıfat-fiil rakibi, sıralı öbek"
        return keep("sıfat ve tarz zarfı için ek kanıt yetersiz")
    return keep("diğer aday ayrımı")
