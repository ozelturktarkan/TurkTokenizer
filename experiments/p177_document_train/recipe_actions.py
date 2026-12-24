"""Select natural first/second-person cooking instructions with overt object frames."""
import gzip
import json
import re

from experiments.p177_document_train.sources import ACC,FOODS,MAT,RECIPES,compact,examples,lower,sentence_key

INGREDIENTS=dict(FOODS)
INGREDIENTS.update(dict(x.split("/") for x in (
    "muzu/muz lahanayı/lahana marulu/marul ıspanağı/ıspanak brokoliyi/brokoli mantarı/mantar "
    "portakalı/portakal çileği/çilek vişneyi/vişne ayvayı/ayva tereyağını/tereyağı çikolatayı/çikolata "
    "tahini/tahin pekmezi/pekmez kremayı/krema mayayı/maya yumurtayı/yumurta nişastayı/nişasta "
    "tepsiyi/tepsi tencereyi/tencere tavayı/tava salçayı/salça suyu/su makarnayı/makarna"
).split()))
INGREDIENTS.pop("kaşığı")
INGREDIENTS.pop("bardağı")
# Match actual person endings only. Never infer case from an infinitive, a
# passive cooking instruction, or a substring of a longer predicate.
ACTIONS=("ekle ilave_et koy kat doğra rendele yıka süz ele karıştır kavur çırp ez kes dilimle böl serp "
         "sür yay aç yoğur haşla pişir kızart erit dök ıslat al yerleştir kullan soy ayıkla "
         "karamelize_et ilave_ed karıştırıp_ekle aktar çevir beklet parçala ser topla ufala kavur")
# Enumerating inflections keeps causatives or unrelated derived stems out.
VERBS=set()
for stem in ACTIONS.split():
    if "_" in stem:
        continue
    last=next(c for c in reversed(stem) if c in "aeıioöuü")
    high={"a":"ı","ı":"ı","e":"i","i":"i","o":"u","u":"u","ö":"ü","ü":"ü"}[last]
    low="a" if last in "aıou" else "e"
    vowel=stem[-1] in "aeıioöuü"
    prog=stem[:-1] if vowel and stem[-1] in "ae" else stem
    if prog:
        pv=next((c for c in reversed(prog) if c in "aeıioöuü"),last)
        prog_high={"a":"ı","ı":"ı","e":"i","i":"i","o":"u","u":"u","ö":"ü","ü":"ü"}[pv]
        prog=prog+(prog_high if prog[-1] not in "aeıioöuü" else "")+"yor"
        VERBS.update([prog+"um",prog+"uz"])
    link="y" if vowel else ""
    VERBS.update([stem+link+high+"n",stem+link+low+"l"+high+"m"])
VERBS.update("ilave edin|ilave edelim|ilave ediyorum|ilave ediyoruz|ilave ettim|ilave ettik".split("|"))
ADJUNCT=("iyice güzelce ince incecik hafifçe yavaşça dikkatlice teker_teker azar_azar içine üzerine "
         "tavaya tencereye kaba karışıma tepsiye fırına suya ocaktan ocakta tencerede tavada "
         "birlikte küçük_küçük küp_küp bol_suda soğuk_suda sıcak_suda sütle şekerle".replace("_","~").split())
def alternatives(words):
    return "|".join(re.escape(w).replace("~",r"\s+").replace(r"\ ",r"\s+") for w in sorted(words,key=len,reverse=True))
MATCH=re.compile(r"\b("+alternatives(INGREDIENTS)+r")\s+(?:(?:"+alternatives(ADJUNCT)+r")\s+){0,2}(?:"+alternatives(VERBS)+r")\b",re.I)
MODIFIERS=set("bu şu doğranmış rendelenmiş eritilmiş soyulmuş haşlanmış kalan hazırlanan hazırladığımız kuru taze sıcak soğuk bütün".split())
def actions():
    out=MAT/"evidence/recipe-natural-actions.jsonl.gz"
    n=0
    with RECIPES.open(encoding="utf8") as src,gzip.open(out.with_suffix(".part"),"wt",encoding="utf8",compresslevel=1) as dest:
        for line_id,line in enumerate(src,1):
            recipe=json.loads(line)
            doc="recipe:"+sentence_key(recipe["title"])
            for j,text in enumerate(recipe["instructions"]):
                targets=[]
                for m in MATCH.finditer(text):
                    raw=lower(m[1])
                    if raw not in INGREDIENTS:
                        continue
                    left=re.search(r"([^\W\d_]+)\s*$",text[:m.start()])
                    if left:
                        w=lower(left[1])
                        if not (w in MODIFIERS or w.endswith(("ıp","ip","up","üp","arak","erek","ten","tan","den","dan","ya","ye","na","ne"))):
                            continue
                    targets.append((m.start(),m[1],INGREDIENTS[raw],ACC,"recipe_finite_action_object","Sing"))
                for row in examples(text,targets,doc,f"{line_id}/instructions/{j}"):
                    dest.write(compact(row)+"\n")
                    n+=1
    out.with_suffix(".part").replace(out)
    print("Bağlamı ve kişi çekimi belirli nesneler",n)


if __name__=="__main__":
    actions()
