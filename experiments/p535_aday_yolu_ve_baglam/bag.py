"""P535. Önce adayları ayır, sonra bağımsız bağ kanıtı ile karşılaştır."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import chain,parse,THIRD
from experiments.p526_obek_ve_rakip_yol.bag import window

BASE="ek34"
REFERENCES=(BASE,"dar34","ekli33")
NEW=("yol35","bag35","dar35","ek35")
MODES=REFERENCES+NEW
P3="POSS_3_SING"
ACC="CASE_ACC"
DAT="CASE_DAT"
# Başlangıç türü, iç türetim ve önceki tek türetim.
DEEP={("NOUN","WITHOUT","A_NESS"):("ADJ","A_NESS"),
      ("VERB","PART_AOR","A_NESS"):("ADJ","A_NESS"),
      ("VERB","VOICE_CAUS","VN_MA"):("VERB","VN_MA")}


def expansion(base,current,v,raw,f):
    """Düzey 0 yalnız inceleme önerisidir. Tek bir özgün anahtarın tüm yolunu kullan."""
    if not chain(base) or not base.tags or not v.lemma:
        return None
    def option(group,level,reason):
        return dict(key=v.key,source="yol",group=group,level=level,reason=reason)
    if v.end=="NOUN" and len(v.tags)>=3 and v.tags[2:]==base.tags:
        spec=DEEP.get((v.pos,*v.tags[:2]))
        if spec and current.end=="NOUN" and (current.pos,*current.tags[:1])==spec and (
                current.tags[1:]==base.tags and current.lemma!=v.lemma):
            if f["linker"] or f["left_linker"]:
                return option("türetme",0,"Edat bağı nedeniyle yalnız inceleme")
            if f["clear_owner"] and base.tags[0] in THIRD:
                return option("türetme",2 if v.tags[0]=='VOICE_CAUS' else 1,
                              "Tamlayan ve aynı iyelikle iki aşamalı türetim")
            if f["det"] and base.suffix(DAT) and f["finite"]:
                return option("türetme",2 if v.tags[0]=='WITHOUT' else 1,
                              "Belirleyici, yönelme ve çekimli fiil")
            return option("türetme",0,"Dış çekim aynı, ek bağ kanıtı yok")
    if v.bare(raw) and f["degree"] and not (f["linker"] or f["left_linker"] or f["owner"]):
        if v.pos=="ADV" and base.tags in (("CASE_ABL",),("CASE_EQU",)):
            return option("eksiz",2 if f["finite"] and not f["head"] else 1,
                          "Derece sonrasında eksiz zarf")
        if v.pos=="NOUN" and base.tags==(DAT,) and f["det"] and f["full_forms"]>=2:
            return option("eksiz",1 if f["compound"] else 0,
                          "Nicelikten sonra iyelikli baş aranıyor")
    # Son durum eki ve daha içteki türetim birlikte değişebilir. Açık nesne
    # kanıtı yoksa bağlantıyı kaydet, tamlananı belirtmeye zorlama.
    if base.suffix(P3) and v.suffix(ACC) and f["owner"] and v.end=="NOUN":
        direct=v.lemma==base.lemma and v.pos==base.pos and v.tags[:-1]==base.tags[:-1]
        derived=(current.suffix(P3) and v.lemma==current.lemma and v.pos==current.pos and
                 v.end==current.end and v.tags[:-1]==current.tags[:-1])
        if direct or derived:
            return option("hâl",0,"İyelik karşısında bağımsız nesne kanıtı aranmalı")
    if (v.pos=="NOUN" and v.end=="ADJ" and v.tags==("WITH",) and
            base.suffix(P3) and f["owner"] and f["head"]):
        return option("sıfat",0,"Ad tamlaması ile +WITH sıfat yolu yarışıyor")
    return None


def contextual(base,stem,current,previous,prior,rule,f,ctx,near,index,raw):
    """Önceki yolları yeniden karşılaştır. Her öneri seçimden önce kaydedilir."""
    def offer(v,strength,reason):
        return dict(key=v.key,source="bağ",group="önceki yol",level=strength,reason=reason)
    if not prior:
        return []
    ans=[]
    root=prior["root"]
    # Salt ad rakibi, gösterme belirleyicisiyle kullanılan bir türetimi
    # silmek için yeterli olmamalı. Tamlayandan sonraki iyeliği ayır.
    if current.key==base.key and stem.key!=base.key and root["level"]:
        if (stem.tags[:1]==("A_NESS",) and stem.tags[1:]==base.tags and f["det"] and
                not f["owner"] and not f["left_gen"] and root["stem_forms"]<=2):
            ans.append(offer(stem,2 if "NUMBER_PL" in base.tags else 1,
                             "Belirleyicili öbekte türetilmiş yol ve aynı dış çekim"))
        if (stem.tags[:1]==("VN_MA",) and stem.tags[1:]==base.tags and
                f["det"] and root["verb_forms"]==0 and not f["predicate"] and
                (base.suffix("CASE_LOC") or (base.suffix(ACC) and near in {"nasıl","niçin","neden"}))):
            ans.append(offer(stem,1,"Bağımsız fiil çekimi yokluğu tek başına ad sınırı kurmaz"))
    if (current.key==stem.key and stem.tags[:1]==("VN_MA",) and stem.tags[1:]==base.tags and
            f["det"] and not f["owner"] and root["verb_forms"]==1 and
            f["base_forms"]>=5 and (f["head"] or f["attr_head"] or f["adjective"] or
                                     f["compound"] or f["finite"])):
        ans.append(offer(base,1,"Belirleyicili öbekte zayıf fiil ve çeşitli ad çekimleri"))
    # Kaynağın tercihi bilinmeden, yalnız önceki eşitlikte eylem adı için
    # bağımsız çekim ve aynı kökteki birinci kişi belirsizliğini incele.
    if rule["tied"] and f["det"] and f["compound"] and not f["left_gen"]:
        for v in parse([z["key"] for z in previous["votes"]]):
            if (v.pos=="VERB" and v.end=="NOUN" and v.tags==("VN_MA",) and
                    v.lemma==base.lemma and base.tags==("POSS_1_SING",DAT) and
                    index[0].get(lower(v.lemma),set())-{lower(raw)}):
                ans.append(offer(v,1,"Eşitlikte bağımsız fiil, eylem adı ve iyelikli baş"))
    if current.key!=stem.key and not root["level"]:
        if current.pos=="ADJ" and current.tags[:1]==("ZERO_NOUN",) and f["degree"]:
            if (current.suffix("CASE_LOC") and f["becoming"]) or (
                    current.suffix("NUMBER_PL") and ctx["before"]=="çok" and not f["predicate"]):
                ans.append(offer(stem,1,"Ad çekimiyle yarışan derece ve nicelik"))
        # Yerleşik tamlamada yalnız sağdaki olası eylem adına dayanma.
        if (current.suffix(ACC) and stem.suffix(P3) and f["owner"] and
                not ctx["marked"] and not ctx["negative"] and "VN_MA" in ctx["forms"] and
                (not f["clear_owner"] or near.endswith(("masında","mesinde")))):
            ans.append(offer(stem,1,"İyelikli baş ve zayıf nesne bağı"))
        if (current.pos=="NOUN" and current.bare(raw) and f["compound"] and
                base.suffix(DAT) and not f["full_forms"] and f["base_forms"]<=1):
            ans.append(offer(stem,1,"Eksiz ad için bağımsız çekim desteği yok"))
    return [item for item in ans if item["key"]!=current.key]


def select(old,options,mode):
    source={"yol35":"yol","bag35":"bağ"}.get(mode)
    pool=[z for z in options if (source is None or z["source"]==source)
          and z["level"]>=(2 if mode=="dar35" else 1)]
    high=max((z["level"] for z in pool),default=0)
    best=[z for z in pool if z["level"]==high]
    keys=sorted({z["key"] for z in best})
    if len(keys)!=1:
        return old,dict(level=high,tied=bool(keys),reason="Eşit kanıt" if keys else "Önceki yol korundu")
    return keys,dict(level=high,tied=False,reason=" + ".join(sorted({z["reason"] for z in best})))


def decide(seq,i,old,stem,chosen,allowed,previous,prior,rules,index):
    base,der,current=parse(old+stem+chosen)
    raw=seq[i]["raw"]
    f=previous["signals"]
    prior_pool=set(old)|{z["key"] for z in previous["votes"]}
    permitted=set(seq[i]["keys"])
    if allowed:
        permitted.intersection_update(allowed)
    options=[]
    for v in parse(sorted(permitted-prior_pool)):
        z=expansion(base,current,v,raw,f)
        if z:
            options.append(z)
    neighbor=next(window(seq,i,1,1),("",[]))[0]
    if prior:
        for z in contextual(base,der,current,previous,prior,rules["ek34"],f,prior["context"],
                            lower(neighbor),index,raw):
            if z["key"] in permitted and z["key"] in prior_pool:
                options.append(z)
    out={}
    decision={}
    for mode in NEW:
        out[mode],decision[mode]=select(chosen,options,mode)
    return dict(**out,rule35=decision,facts35=dict(options=options,previous_count=len(prior_pool),
                permitted_count=len(permitted),next_raw=neighbor))
