from .material import material, verify_inputs
from .pilot import ADJ, MARK, applies


def preflight():
    verify_inputs()
    votes, cases = material()
    def archived_decision(key, link):
        return {"path":{"key":key}, MARK:link}
    for row in cases:
        active = applies("geri", archived_decision(row["before"]["key"],row["link"]))
        if active != (row["group"] == "target"):
            raise ValueError("Arşivde kapsam denetimi geçmedi " + row["sid"])
    assert all(applies("geri",archived_decision(ADJ,v["link"])) for v in votes)
    print("P246 hazırlığı doğrulandı. 12 dış belge, 3 hedef, geri kalanın, 15 zarf ve 6 ek kontrol. "
          "Makbuzlar, belge ve içerik ayrımı, fiziksel referanslar ve arşiv kapsamı geçti.")
