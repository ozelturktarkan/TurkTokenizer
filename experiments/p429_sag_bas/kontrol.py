"""P429 yapısal denetimler."""
from experiments.p426_icin_baglari.kontrol import key
from .bas import inspect
from .hazirla import require


def tests():
    passed = []

    def check(name, ok):
        require(ok, name)
        passed.append(name)

    def plain(t):
        return key("x",kind=t,final=t)

    pos = key("n","POSS_3_SING",kind="NOUN")
    noun = plain("NOUN")
    det, adj, num = map(plain,("DET","ADJ","NUM"))
    acc = key("p","CASE_ACC",kind="PRON",final="PRON")
    complex_acc = key("p","POSS_1_SING","CASE_ACC",kind="PRON",final="PRON")
    verb = key("v","TAM_PAST","AGR_3_SING",final="VERB")
    gen = key("n","CASE_GEN",kind="NOUN")
    plural = key("n","NUMBER_PL",kind="NOUN")

    def probe(k, seq, hits=(), linked=(pos,)):
        return inspect([pos,k],linked,[[x] if x else [] for x in seq],hits)

    check("adj_noun",probe(adj,[noun])["flags"]["NEXT"])
    check("det_plural",probe(det,[plural])["role"]=="modifier")
    check("adj_det",probe(adj,[det,noun])["flags"]["PHRASE"])
    check("one_step",not probe(adj,[det,noun])["flags"]["NEXT"])
    check("num_adj_genitive",probe(num,[key("n","WITH",kind="NOUN",final="ADJ"),gen])["flags"]["PHRASE"])
    check("no_noun",not probe(det,[verb])["flags"]["JOINT"])
    check("no_jump",not probe(adj,[None,noun])["flags"]["JOINT"])
    check("case_barrier",not probe(adj,[gen,verb],[1])["flags"]["JOINT"])
    check("opaque_middle",not probe(num,[plain("ADV"),noun])["flags"]["JOINT"])
    check("distance",not probe(adj,[adj,adj,noun])["flags"]["JOINT"])
    check("direct_acc",probe(acc,[verb],[1])["role"]=="pronoun")
    check("distant_acc",probe(acc,[adj,noun,verb],[3])["flags"]["PRON"])
    check("pron_no_predicate",not probe(acc,[noun])["flags"]["PRON"])
    check("no_extra_poss",not probe(complex_acc,[verb],[1])["flags"]["PRON"])
    check("beyond_window",not probe(acc,[noun]*5+[verb],[6])["flags"]["PRON"])
    check("no_crossing",not probe(acc,[None,verb],[2])["flags"]["JOINT"])
    check("unlinked",not probe(adj,[noun],linked=[])["flags"]["JOINT"])
    check("possessive_alone",probe(pos,[noun])["role"]=="unresolved")
    check("no_parsed_head",not inspect([adj],[pos],[[noun]],[])["flags"]["ANY"])
    check("mixed",inspect([pos,adj,acc],[pos],[[noun],[verb]],[2])["role"]=="mixed")
    return passed
