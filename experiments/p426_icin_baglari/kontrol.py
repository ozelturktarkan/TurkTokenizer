"""Sınamalar yalnız kullanıcı koşusunda çalışır."""
import json

from .hazirla import require
from .ilgec import family, inspect, compare


def key(root, *seq, kind="VERB", final="NOUN"):
    return json.dumps([root,kind,[[e,"-"] for e in seq],final])


def tests():
    done = []

    def check(name, condition):
        require(condition, name)
        done.append(name)

    adp = key("p", kind="ADP", final="ADP")
    gen = key("x","CASE_GEN",kind="NOUN")
    poss = key("x","POSS_2_SING",kind="NOUN")
    imp = key("x","TAM_IMP","AGR_2_PLUR", final="VERB")
    target = [adp, gen, poss, imp]
    inf = key("a","INF_MAK")
    noun = key("a",kind="NOUN")
    vn = key("a","POLARITY_NEG","VN_MA","POSS_3_SING")
    part = key("b","PART_DIK","ZERO_NOUN","NUMBER_PL","POSS_3_PLUR")
    other = key("b","PART_DIK","COP_PRESENT","AGR_1_SING",final="VERB")
    fut = key("a","PART_FUT","POSS_1_PLUR", final="ADJ")
    check("infinitive", family(inf) == "INF_MAK")
    check("possessive_vn", family(vn) == "VN_MA")
    check("participle", family(part) == "PART_DIK")
    check("future", family(fut) == "PART_FUT")
    check("case_boundary", family(key("b","PART_DIK","POSS_3_SING","CASE_ACC")) is None)
    check("no_possession", family(key("b","VN_MA")) is None)
    check("same_key", not inspect([key("b","PART_DIK"),poss],target)["witnesses"])
    check("embedded", family(other) is None)
    check("mixed_form", inspect([vn,part],target)["unanimous"] is False)
    check("no_target_adp", inspect([inf],[gen])["reason"] == "no_adp")
    check("boundary", not inspect([inf], target, "boundary")["witnesses"])
    check("no_left", inspect([],target)["reason"] == "missing")
    check("protected_readings", all(inspect([noun],target)["roles"].values()))

    def states(left, right=target, previous="hypothesis", pairs=((gen,poss),)):
        return compare(inspect(left,right),previous,pairs)

    d, h = "defer", "hypothesis"
    check("inf_only", list(states([inf]).values()) == [h,d,d,d,d])
    check("noun_or_inf", list(states([inf,noun]).values()) == [h,d,d,h,h])
    check("dik_shared", list(states([part,other]).values()) == [h,h,d,d,h])
    check("one_vote", states([part,part]) == states([part]))
    check("old_defer", set(states([noun],previous=d).values()) == {d})
    check("no_adp", set(states([inf],[gen]).values()) == {h})
    check("no_link", set(states([inf],pairs=()).values()) == {h})
    check("other_owner", set(states([inf],pairs=((noun,poss),)).values()) == {h})
    check("command", set(states([noun],[imp,adp,gen]).values()) == {h})
    check("no_reopen", set(states([inf],previous="blocked").values()) == {"blocked"})
    return done
