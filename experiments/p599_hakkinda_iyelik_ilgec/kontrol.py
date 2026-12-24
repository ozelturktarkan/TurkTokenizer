"""Kurmaca anahtarlar ve örnek kimliklerle karşıtlar. Gerçek panele katılmaz."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p598_kaynak_ve_baglam.kural import decide
from experiments.p590_fiil_ve_token.olcum import matches, metrics
from .hazirla import ARMS,require
from .kural import Word, P2, P3, LOC, GEN, ROLE, NOUN, HOLD, OUT, separate, classify, reading


def word(raw,lemma,pos,*tags):
    return Word(raw,pack([lemma,pos,[[t,"-"] for t in tags],pos]))


def inventory(raw="hakkında",stem="hak",person=P3):
    second,third = [word(raw,stem,"NOUN",p,LOC) for p in (P2,P3)]
    paths = {second.key:[[1,2]],third.key:[[1,3]]}
    if stem=="hak":
        paths[word(raw,"hakkında","ADV").key] = [[4]]
    return (third if person==P3 else second),paths


def contrasts():
    sen = word("senin","sen","PRON",GEN)
    o = word("onun","o","PRON",GEN)
    l = word("plan","plan","NOUN")
    cue = word("konuştu","konuş","VERB","TAM_PAST","AGR_3_SING")
    info = word("bilgi","bilgi","NOUN")
    stay = word("kaldım","kal","VERB","TAM_PAST","AGR_1_SING")
    adj = word("yasal","yasal","ADJ")
    limit = word("kısıtlama","kısıtlama","NOUN")
    no = word("yok","yok","ADJ")
    cases = [
        ("zamir ve konu",[sen],"hakkında",[cue],ROLE,ROLE),
        ("üçüncü kişi ve konu",[o],"hakkında",[cue],ROLE,ROLE),
        ("ad ve konu",[l],"hakkında",[info,Word("aldım")],ROLE,ROLE),
        ("baş harf",[l],"Hakkında",[info,Word("aldım")],ROLE,ROLE),
        ("ham aktarım",[sen],"hakkında",[Word("yazdıklarını"),Word("okudum")],HOLD,ROLE),
        ("kesilen öbek",[sen],"hakkında",[Word(","),info],HOLD,HOLD),
        ("eksilti",[sen],"hakkında",[],HOLD,HOLD),
        ("niteleyici ve hak",[adj,sen],"hakkında",[limit,no],NOUN,NOUN),
        ("açık ikinci kişi",[sen],"evinde",[stay],OUT,OUT),
        ("açık üçüncü kişi",[o],"evinde",[stay],OUT,OUT),
    ]
    rows = []
    for label,left,raw,right,dar,genis in cases:
        # Son iki denetimde başlangıç kişisi kasıtlı olarak ters.
        initial = P2 if raw=="evinde" and left[0]==o else P3
        t,paths = inventory(raw,"ev" if raw=="evinde" else "hak",initial)
        _,prior = decide(t,paths,left,right,"")
        votes = separate(t,paths,left,right,prior)
        item = dict(synthetic=True,label=label,
                    context=" ".join([w.raw for w in reversed(left)]+["["+raw+"]"]+[w.raw for w in right]))
        for arm,expected in zip(ARMS,(dar,genis)):
            v = votes[arm]
            # Niteleyici varsa P598 yalnız geniş kolda tamlayana erişir.
            target = ([1,3] if initial==P2 else [1,2]) if (expected==OUT or
                       (expected==NOUN and arm=="genis")) else []
            item.update({arm+"_role":v["role"],arm+"_expected":expected,arm+"_why":v["why"],
                         arm+"_owner":v["owner"],arm+"_changed":bool(v["ids"]),
                         arm+"_match":v["role"]==expected and v["ids"]==target})
        rows.append(item)
    return rows


def tests():
    passed = []
    def check(label,ok):
        require(ok and label not in passed,label)
        passed.append(label)
    sen = word("senin","sen","PRON",GEN)
    t,paths = inventory()
    info = word("bilgi","bilgi","NOUN")
    for arm,wide in zip(ARMS,(False,True)):
        for i,(left,right,role) in enumerate((
                ([],[info],HOLD),([Word(".")],[info],HOLD),
                ([sen],[Word("!") ,info],HOLD),([sen],[info],ROLE),
                ([sen],[Word("konuştular")],ROLE if wide else HOLD),
                ([Word("öğrenciler")],[info],ROLE if wide else HOLD),
                ([sen],[Word("bilinmiyor")],HOLD),
                ([sen],[word("geldi","gel","VERB","TAM_PAST","AGR_3_SING"),info],HOLD))):
            role_info = classify(t,paths,left,right,wide)
            check(f"{arm} rol {i}",role_info[0]==role)
            check(f"{arm} sıra {i}",role_info==classify(t,dict(reversed(paths.items())),left,right,wide))
            _,prior = decide(t,paths,left,right,"kilit")
            check(f"{arm} kilit {i}",not separate(t,paths,left,right,prior)[arm]["ids"])
        _,prior = decide(t,paths,[sen],[info],"")
        v = separate(t,paths,[sen],[info],prior)[arm]
        check(arm+" kişi ipucu",v["owner"]==P2 and v["base_person"]==P3)
        check(arm+" önceki değişim",v["prior_ids"]==[1,2] and prior[arm]["ids"]==[1,2])
        check(arm+" ayrı işlev",v["role"]==ROLE and not v["ids"])
        check(arm+" eksik rakip",classify(t,{t.key:[[1,3]]},[sen],[info],wide)[0]==HOLD)
    check("sözlüksel aday",sorted(map(reading,paths))==["ad","ad","sözlüksel"])
    check("etiketsiz",matches(t.key,[1,3],None,None)==(None,None))
    check("etiketsiz payda",metrics([dict(k_morph=None,k_token=None)],"k","örnek")["morph_total"]==0)
    controls = contrasts()
    check("karşıtlar",len(controls)==len({r["label"] for r in controls})==10)
    for c in controls:
        for arm in ARMS:
            check(c["label"]+" "+arm,c[arm+"_match"])
    return passed
