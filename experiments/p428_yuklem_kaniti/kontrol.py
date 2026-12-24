"""Sadece kullanıcı koşusunda yürütülen yapısal sınamalar."""
from experiments.p426_icin_baglari.kontrol import key
from .yuklem import inspect, states, HOLD, OPEN
from .hazirla import require


def tests():
    done = []

    def check(name, ok):
        require(ok, name)
        done.append(name)

    imp = key("v","TAM_IMP","AGR_2_PLUR",final="VERB")
    adp = key("p",kind="ADP",final="ADP")
    inf = key("z","INF_MAK")
    obj = key("b","CASE_ACC",kind="NOUN")
    cmd = inspect([imp,adp],[imp],[inf])
    check("adp_after_inf", not cmd["evidence"]["EMIR"] and cmd["evidence"]["COGUL"])
    check("independent_command", inspect([imp],[imp],[inf])["evidence"]["BAGLAM"])
    check("object_before_command", inspect([imp,adp],[imp],[obj])["evidence"]["BAGLAM"])
    check("ambiguous_inf", inspect([imp,adp],[imp],[inf,obj])["evidence"]["BAGLAM"])
    check("missing_neighbor", inspect([imp,adp],[imp],[])["evidence"]["BAGLAM"])
    check("coarse_command", not inspect([imp],[imp],[obj])["evidence"]["KABA"])
    check("nonplain_adp", inspect([imp,key("p","X",kind="ADP",final="ADP")],[imp],[inf])["evidence"]["BAGLAM"])

    verb = key("x","MAKE","TAM_AOR","AGR_3_SING",kind="NOUN",final="VERB")
    plural = key("x","NUMBER_PL",kind="NOUN")
    adj = key("a",kind="ADJ",final="ADJ")
    det = key("d",kind="DET",final="DET")
    part = key("p","PART_DIK","POSS_3_SING",final="ADJ")
    gen = key("g","CASE_GEN",kind="NOUN")
    ordinary = key("z","TAM_AOR","AGR_3_SING",final="VERB")

    def pair(v=verb, n=plural, left=det):
        return inspect([v,n],[v],[left])

    weak = pair()
    check("derived_plural", not weak["evidence"]["COGUL"] and weak["evidence"]["EMIR"])
    check("no_modifier", pair(left=obj)["evidence"]["BAGLAM"])
    check("modifier_no_plural", inspect([verb],[verb],[det])["evidence"]["BAGLAM"])
    check("different_root", pair(n=key("w","NUMBER_PL",kind="NOUN"))["evidence"]["BAGLAM"])
    check("different_pos", pair(n=key("x","NUMBER_PL",kind="ADJ"))["evidence"]["BAGLAM"])
    check("different_stem", pair(n=key("x","VN_MA","NUMBER_PL",kind="NOUN"))["evidence"]["BAGLAM"])
    check("outer_case", pair(n=key("x","NUMBER_PL","CASE_ACC",kind="NOUN"))["evidence"]["BAGLAM"])
    check("bare_verb", pair(v=ordinary)["evidence"]["BAGLAM"])
    check("participial_modifier", not pair(left=key("a","PART_AN",final="ADJ"))["evidence"]["BAGLAM"])
    check("no_case_leak", pair(left=key("a","PART_DIK","POSS_3_SING","CASE_ACC"))["evidence"]["BAGLAM"])
    check("genitive_trace", inspect([verb,plural],[verb],[part],[gen])["modifiers"][0]["genitive"] == [gen])
    check("adjectival_derivation", not pair(key("x","A_MAKE","TAM_AOR","AGR_3_SING",kind="ADJ",final="VERB"),
          key("x","ZERO_NOUN","NUMBER_PL",kind="ADJ"),adj)["evidence"]["BAGLAM"])
    mixed = inspect([verb,plural,ordinary],[verb,ordinary],[adj])
    check("one_surviving_path", mixed["kept"]["BAGLAM"] == [ordinary])
    check("two_weak_sites", states(HOLD,[weak,cmd])["BAGLAM"] == OPEN)
    check("independent_predicate", states(HOLD,[weak,mixed])["BAGLAM"] == HOLD)
    check("prior_open", set(states(OPEN,[mixed]).values()) == {OPEN})
    check("empty_window", set(states(OPEN,[]).values()) == {OPEN})
    check("baseline", states(HOLD,[weak])["P427"] == HOLD)
    return done
