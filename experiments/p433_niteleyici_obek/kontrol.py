from experiments.p426_icin_baglari.kontrol import key
from .kanit import alternatives, ending
from .hazirla import require


def tests():
    done = []
    def check(name,ok):
        require(ok,name)
        done.append(name)
    def k(*events,kind="NOUN",final=None):
        return key("v",*events,kind=kind,final=final or kind)
    gen = k("POSS_3_SING","CASE_GEN")
    simple = k("CASE_GEN")
    poss = k("POSS_3_SING")
    adj,adv,post = [k(kind=t) for t in ("ADJ","ADV","ADP")]
    outer = k("NUMBER_PL","CASE_INS")
    infinitive = k("INF_MAK",kind="VERB",final="NOUN")
    cop = k("POSS_3_SING","COP_PAST","AGR_3_SING",final="VERB")
    noun = k()
    def probe(right,inside=(),owners=(gen,),a=gen,b=poss,verbs=(),end=True,frame=None):
        frames = [dict(distance=1,nouns=[frame])] if frame else []
        return alternatives([(a,b)],owners,[[x] for x in inside],[[x] if x else [] for x in right],
                            frames,verbs,end)["flags"]
    check("adj_pred",probe([adv,adj])["ADJ_END"])
    check("cutoff",not probe([adv,adj],end=False)["LOCAL"])
    check("gap",not probe([None,adj])["LOCAL"])
    check("inf_pred",probe([noun,infinitive],[adv,adj])["INF_END"])
    check("no_left",not probe([noun,infinitive])["INF_END"])
    check("finite",not probe([noun,infinitive],[adj],verbs=[1])["LOCAL"])
    check("gen_with_adp",not probe([adv,adj],owners=[gen,post])["LOCAL"])
    check("unlicensed",not probe([adv,adj],a=noun)["LOCAL"])
    check("wrong_person",not probe([adv,adj],b=k("POSS_1_SING"))["LOCAL"])
    check("no_adj_bridge",not probe([adv,adj],[adv])["LOCAL"])
    check("whole",probe([outer,adv],frame=outer,verbs=[2])["WHOLE"])
    check("no_poss_owner",not probe([outer,adv],owners=[simple],a=simple,frame=outer,verbs=[2])["WHOLE"])
    check("not_all_gen",not probe([outer,adv],owners=[gen,noun],frame=outer,verbs=[2])["WHOLE"])
    check("no_verb",not probe([outer,adv],frame=outer)["WHOLE"])
    check("later",probe([noun,cop],frame=noun)["LATER"])
    check("not_local",not probe([noun,cop],frame=noun)["LOCAL"])
    check("support_mismatch",not probe([noun,cop],frame=outer,verbs=[2])["WHOLE"])
    check("punctuation",ending(["a","b","."],1) and not ending(["a","b",",","c"],1))
    return done
