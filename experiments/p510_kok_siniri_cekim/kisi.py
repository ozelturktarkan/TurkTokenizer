"""İyelik kişisi için ham bağlam kanıtı. P21'deki olası okumaların tümünü koru."""
from .bag import axes,fold,unpack

SECOND="POSS_2_SING"
THIRD="POSS_3_SING"
PRONOUNS={"benim":"POSS_1_SING","senin":SECOND,"onun":THIRD,"bizim":"POSS_1_PLUR",
          "sizin":"POSS_2_PLUR","onların":"POSS_3_PLUR"}


def pairable(views):
    groups={}
    for v in views:
        head,poss,case,other,end,tail=axes(v)
        if poss not in ((SECOND,),(THIRD,)):
            continue
        signature=tuple(("POSS" if m in (SECOND,THIRD) else m,o) for m,o in tail)
        groups.setdefault((head,signature,end),set()).add(poss[0])
    return any(len(values)==2 for values in groups.values())


def cue(words,i,views,lex):
    """İki tekil kişi dışında hiçbir seçeneği eleme veya tamamlama."""
    def note(code,person="",evidence=""):
        return dict(cue=code,suggest=person,evidence=evidence)
    if not pairable(views):
        return note("kişi çifti yok")
    if i<1:
        return note("sol bağlam yok")

    def read_at(j):
        if j<0 or j>=len(words):
            return []
        return [unpack(k) for k in lex.get(words[j],())]
    def name(j,gen=False):
        required=("CASE_GEN",) if gen else ()
        return (0<=j<len(words) and words[j][:1].isupper() and
                any(p==end=="PROPN" and tuple(m for m,_ in events)==required
                    for _,p,events,end in read_at(j)))
    def has(j,mid):
        return any(any(m==mid for m,_ in ev) for _,_,ev,_ in read_at(j))

    left=fold(words[i-1])
    if left in PRONOUNS:
        who=PRONOUNS[left]
        if who not in (SECOND,THIRD):
            return note("kişi kapsam dışı","",words[i-1])
        return note("yakın zamir",who,words[i-1])
    if left=="kendi":
        if i>=2 and fold(words[i-2]) in PRONOUNS:
            who=PRONOUNS[fold(words[i-2])]
            return note("zamir ve dönüşlülük",who if who in (SECOND,THIRD) else ""," ".join(words[i-2:i]))
        # Uzak ad tek başına kanıt sayılmaz. Aynı parçada bir -DIK ve ardından -An + ad ara.
        clause=False
        for j in range(i+1,min(len(words)-1,i+12)):
            if not words[j][:1].isalnum() or fold(words[j]) in PRONOUNS:
                break
            if clause and has(j,"PART_AN") and name(j+1):
                return note("olası dönüşlülük bağı",THIRD," ".join([words[i-1],"…",words[j],words[j+1]]))
            clause=clause or has(j,"PART_DIK")
        return note("dönüşlülük açık","",words[i-1])
    if name(i-1,True) and ("'" in left or "’" in left):
        return note("özel ad ve ilgi",THIRD,words[i-1])
    titled=(i>=2 and words[i-2][:1].isupper() and any(p==end=="PROPN" and
            tuple(m for m,_ in ev)==(THIRD,) for _,p,ev,end in read_at(i-2)))
    if name(i-1) and i>=2 and (name(i-2) or titled):
        return note("özel ad dizisi",THIRD," ".join(words[i-2:i]))
    if (any(p==end=="NOUN" and not ev for _,p,ev,end in read_at(i-1))
            and any(axes(v)[2]==("CASE_LOC",) for v in views)
            and any(root=="ol" and pos=="VERB" and tuple(m for m,_ in ev)==("VN_MA",THIRD)
                    for root,pos,ev,end in read_at(i+1))):
        return note("olası ad tamlaması",THIRD," ".join(words[i-1:i+2]))
    return note("yeterli ipucu yok")
