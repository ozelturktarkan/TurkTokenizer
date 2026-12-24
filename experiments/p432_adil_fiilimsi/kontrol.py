from experiments.p426_icin_baglari.kontrol import key
from .kanit import observe
from .hazirla import require


def tests():
    done = []
    def check(name,ok):
        require(ok,name)
        done.append(name)
    def word(tag,*seq):
        return key("w",*seq,kind=tag,final=tag)
    gen = word("NOUN","CASE_GEN")
    acc = word("PRON","CASE_ACC")
    obj = word("NOUN","CASE_ACC")
    head = word("NOUN","POSS_3_SING")
    adv, n = word("ADV"),word("NOUN")
    target = key("v","VN_MA","POSS_3_SING")
    part = key("v","PART_DIK","ZERO_NOUN","POSS_3_SING","CASE_ACC")
    conv = key("v","CONV_IP",final="ADV")

    def probe(seq, pron=acc, verbs=(), owner=gen, old=head):
        return observe([(owner,old)],[pron],[[x] if x else [] for x in seq],verbs)["flags"]
    check("direct",probe([target])["ADJACENT"])
    check("part_outer",probe([part])["LOCAL"])
    check("case_after_vn",probe([key("v","VN_MA","POSS_3_SING","CASE_ACC")])["MATCH"])
    check("conv",probe([conv,target])["LOCAL"])
    check("adverb",probe([adv,target])["LOCAL"])
    check("not_immediate",not probe([adv,target])["ADJACENT"])
    check("different_person",not probe([key("v","VN_MA","POSS_1_SING")])["MATCH"])
    check("invalid_owner",not probe([target],owner=obj)["MATCH"])
    check("bad_old_pair",not probe([target],old=obj)["MATCH"])
    check("no_possession",not probe([key("v","VN_MA")])["ANY"])
    check("no_joint_key",not probe([key("v","PART_DIK"),head])["ANY"])
    check("no_nominal_object",not probe([target],pron=obj)["OBJECT"])
    check("possessed_pronoun",not probe([target],pron=word("PRON","POSS_1_SING","CASE_ACC"))["OBJECT"])
    check("no_skip",not probe([None,target])["ANY"])
    check("no_sixth",not probe([adv]*5+[target])["ANY"])
    check("finite_boundary",not probe([n,target],verbs=[1])["EXTENDED"])
    check("same_position",not probe([target],verbs=[1])["LOCAL"])
    check("noun_bridge",probe([n,target])["EXTENDED"] and not probe([n,target])["LOCAL"])
    check("adv_noun",probe([adv,n,target])["EXTENDED"])
    check("no_chain",not probe([n,n,target])["EXTENDED"])
    check("later_predicate",probe([target,n],verbs=[2])["PREDICATE"])
    check("no_predicate",not probe([target])["PREDICATE"])
    return done
