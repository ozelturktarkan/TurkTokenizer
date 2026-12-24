from experiments.p426_icin_baglari.kontrol import key
from .kanit import evidence
from .hazirla import require


def tests():
    passed = []
    def check(name,ok):
        require(ok,name)
        passed.append(name)
    def noun(*events):
        return key("n",*events,kind="NOUN")
    sg = noun("CASE_GEN")
    pl = noun("NUMBER_PL","CASE_GEN")
    complex_pl = noun("NUMBER_PL","POSS_3_SING","CASE_GEN")
    bare = noun("POSS_3_SING")
    loc = noun("POSS_3_SING","CASE_LOC")
    pro = key("q","NUMBER_PL","POSS_3_PLUR",kind="PRON",final="PRON")
    check("case",evidence([(sg,loc)],True)["review"]=="outer_case")
    check("bare",evidence([(pl,bare)],True)["review"]=="rival")
    mixed = evidence([(pl,bare),(pl,loc)],True)
    check("mixed",mixed["signal"]["case_any"] and not mixed["signal"]["joint"])
    check("plural",evidence([(pl,pro)],True)["review"]=="quantifier")
    check("poss_owner",evidence([(complex_pl,pro)],True)["signal"]["quantifier"])
    check("singular",not evidence([(sg,pro)],True)["signal"]["quantifier"])
    check("adjunct",not evidence([(pl,noun("NUMBER_PL","POSS_3_PLUR"))],True)["signal"]["quantifier"])
    check("same_pair",not evidence([(pl,bare),(sg,pro)],True)["signal"]["quantifier"])
    check("inner_number",not evidence([(noun("NUMBER_PL","MAKE","VN_MA","CASE_GEN"),pro)],True)["quantity"])
    check("wrong_case",not evidence([(noun("NUMBER_PL","CASE_ACC"),pro)],True)["eligible"])
    check("wrong_person",not evidence([(sg,noun("POSS_2_SING","CASE_LOC"))],True)["eligible"])
    check("no_possession",not evidence([(sg,noun("CASE_LOC"))],True)["eligible"])
    check("no_warning",evidence([(pl,pro)],False)["review"]=="not_flagged")
    check("duplicate",evidence([(sg,loc),(pl,loc)],True)["signal"]["case_all"])
    check("no_link",evidence([],True)["review"]=="outside")
    return passed
