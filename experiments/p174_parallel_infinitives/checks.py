"""Small synthetic contrasts for the two attachment conditions and the controls."""
from copy import deepcopy

from experiments.p174_parallel_infinitives.pilot import key, render, summarize
from experiments.p174_parallel_infinitives.rule import inspect


def check():
    def noun(root, ending):
        return key([root, "NOUN", [[ending, "-"]], "NOUN"])

    def inf(root):
        return key([root, "VERB", [["INF_MAK", "NOUN"]], "NOUN"])

    obj = noun("iz", "CASE_ACC")
    owner = noun("iz", "POSS_3_SING")
    adj = key(["soyut", "ADJ", [], "ADJ"])
    nominal = key(["soyut", "NOUN", [], "NOUN"])
    words = ["izi", "bulmak", ",", "soyut", "sorunu", "çözmek"]
    acc, poss = (noun("sorun", suffix) for suffix in ("CASE_ACC", "POSS_3_SING"))
    keys = [[obj, owner], [inf("bul")], [], [adj, nominal], [poss,acc], [inf("çöz")]]
    accepted = [obj, None, None, adj, None, None]
    checked = []

    def probe(name, structural, proposed, *, inventories=None, neighbours=None, tokens=None):
        result = inspect(tokens or words, 4, keys if inventories is None else inventories,
                         accepted if neighbours is None else neighbours)
        if result["structural_acc"] != (acc if structural else None) or result["proposal"] != (acc if proposed else None):
            raise ValueError("Sentetik kontrol başarısız " + name)
        checked.append(name)
        return result

    positive = probe("iki_bag_ve_komsu_okumalari", True, True)
    for name, slot, new in (
        ("ilk_nesnede_iyelik_kabulu",0,owner), ("ilk_nesnede_BPE",0,None),
        ("niteleyicide_isim_kabulu",3,nominal), ("niteleyicide_BPE",3,None),
    ):
        neighbours = accepted.copy()
        neighbours[slot] = new
        probe(name, True, False, neighbours=neighbours)
    for name, slot, paths in (
        ("eksik_envanter",0,None), ("eksik_hedef_cifti",4,[poss]),
        ("hedefte_rakip_kok",4,[poss,acc,noun("soru","CASE_ACC")]),
        ("ilk_nesnede_rakip_kok",0,[obj,noun("başka","CASE_ACC")]),
        ("ilk_nesnede_yalniz_iyelik",0,[owner]),
        ("iyelik_uzerine_belirtme",0,[key(["iz","NOUN",[["POSS_3_SING","-"],["CASE_ACC","-"]],"NOUN"])]),
        ("ciplak_ad_tamlamasi",3,[nominal]), ("diger_mastar",5,[inf("öğren")]),
        ("ilk_mastarda_rakip_kok",1,[inf("bul"),inf("başka")]),
        ("ikinci_mastarda_edilgen",5,[inf("çöz"),key(["çöz","VERB",[["VOICE_PASS","VERB"],["INF_MAK","NOUN"]],"NOUN"])]),
    ):
        inv = keys.copy()
        inv[slot] = paths
        probe(name, False, False, inventories=inv)
    probe("virgul_yok", False, False, tokens=[*words[:2],";",*words[3:]])
    unambiguous = [[obj], *keys[1:3], [adj], *keys[4:]]
    probe("tek_rol_yollari", True, True, inventories=unambiguous, neighbours=[None]*6)
    # The report must flag interference even if an unnecessary trigger agrees with P21.
    empty = {"proposal": None, "structural_acc": None, "reason": "Hedefte rakip kök var", "unresolved": []}
    def row(group, before, after, ref, decision):
        return dict(group=group, id=group, surface="sorunu", infinitive="çözmek", p21_key=before,
                    shadow_key=after, reference_key=ref, decision=decision)
    rows = [row("focus", poss, acc, acc, positive), row("abstain", poss, poss, acc, empty)]
    rows.extend(row("control_acc",acc,acc,acc,empty) for _ in range(5))
    rows.extend(row("control_poss",poss,poss,poss,empty) for _ in range(3))
    counts = summarize(rows)
    if not counts["guards_passed"] or not counts["focus_shadow_corrected"] or "8 tanesi" not in render(rows, counts):
        raise ValueError("Sentetik rapor uyuşmuyor")
    for i in (1,2,9):
        changed = deepcopy(rows)
        changed[i]["decision"] = positive
        if summarize(changed)["guards_passed"]:
            raise ValueError("Koruma müdahaleyi kaçırdı")
    checked.append("rapor_ve_koruma_ihlalleri")
    return checked
