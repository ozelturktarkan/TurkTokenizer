"""Yalnız BASLAT.cmd ile çalışan yapısal kontroller."""
from context_p21 import source_view
from experiments.p420_tamlayan_turu_kisi.uyum import parse
from experiments.p426_icin_baglari.kontrol import key
from .baglam import OPEN, HOLD, decisions, observe, window, finite
from .hazirla import require


def tests():
    done = []

    def check(name, ok):
        require(ok, name)
        done.append(name)

    adp = key("p",kind="ADP",final="ADP")
    gen = key("x","CASE_GEN",kind="NOUN")
    poss = key("h","POSS_3_SING",kind="NOUN")
    obj = key("h","CASE_ACC",kind="NOUN")
    ben = key("ben","CASE_ACC",kind="PRON",final="PRON")
    adj = key("d",kind="ADJ",final="ADJ")
    noun = key("a",kind="NOUN")
    vn = key("v","VN_MA","POSS_1_SING")
    neg = key("v","POLARITY_NEG","TAM_AOR","AGR_1_SING",final="VERB")
    bare = key("v","VN_MA")
    imp = key("v","POLARITY_NEG","TAM_IMP","AGR_2_SING",final="VERB")
    verb = key("v","TAM_PROG1","COP_PAST","AGR_3_SING",final="VERB")

    def info(left=(noun,), before=(adj,), right=(poss,obj), end=(verb,),
             center=(adp,gen), pairs=((gen,poss),)):
        items = (before,left,center,right,end)
        return observe({i:list(map(parse,keys)) for i,keys in enumerate(items)},2,3,pairs)

    def states(**kw):
        return tuple(decisions(info(**kw), OPEN).values())

    no = (OPEN,)*4
    all_three = (OPEN,HOLD,HOLD,HOLD)
    check("positive", states() == all_three)
    check("no_adp", states(center=[gen]) == no)
    check("no_gen", states(center=[adp]) == no)
    check("no_recorded_edge", states(pairs=[]) == no)
    check("wrong_head", states(right=[obj]) == no)
    check("no_modifier", states(before=[]) == no)
    check("case_is_not_bare", states(left=[obj]) == no)
    check("left_only", states(right=[poss]) == (OPEN,HOLD,OPEN,OPEN))
    check("unrelated_acc", states(right=[poss,key("q","CASE_ACC",kind="NOUN")]) ==
          (OPEN,HOLD,OPEN,OPEN))
    check("no_predicate", states(end=[]) == (OPEN,HOLD,HOLD,OPEN))
    check("negative_imperative", not finite(parse(imp)))
    check("participle", not finite(parse(key("v","PART_AOR",final="ADJ"))))
    check("possessed_ma", states(left=[vn,neg],before=[],right=[poss,ben]) == all_three)
    check("wrong_pronoun", states(left=[vn,neg],before=[],right=[poss,obj]) == (OPEN,HOLD,OPEN,OPEN))
    check("wrong_stem", not info(left=[vn,key("u","POLARITY_NEG","TAM_AOR",
          "AGR_1_SING",final="VERB")])["personal"])
    check("different_derivation", not info(left=[key("v","MAKE","VN_MA","POSS_1_SING"),neg])["personal"])
    check("bare_competition", info(left=[bare,imp])["imperatives"] == [[bare,imp]])
    check("imperative_alone", states(left=[imp]) == no)
    check("bare_without_support", states(left=[bare,imp],before=[]) == no)
    check("prior_hold", set(decisions(info(),HOLD).values()) == {HOLD})

    def accessible(words, reserved=(), complete=True):
        plan, _, mapping = source_view([dict(raw=w) for w in words])
        cache = {w:dict(search_complete=(w != "ara" or complete), candidate_keys=[noun]) for w in words}
        return set(window(plan,mapping,words,"p",1,2,cache,reserved)[0])

    phrase = ["ev","için","ara","geldi"]
    check("space", accessible(phrase) == {0,1,2,3})
    check("reserved", accessible(phrase,["p/2"]) == {0,1})
    check("incomplete", accessible(phrase,complete=False) == {0,1})
    check("punctuation", accessible(["ev","için",",","geldi"]) == {0,1})
    return done
