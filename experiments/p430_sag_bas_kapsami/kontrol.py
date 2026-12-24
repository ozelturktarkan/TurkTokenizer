"""P429 ortak işlevinin önceki sınamalarını çalıştır."""
from experiments.p429_sag_bas.kontrol import tests as prior_tests
from .hazirla import read, HERE, require


def tests():
    checks = prior_tests()
    ids = read(HERE/"adresler.json")
    require(len(ids["targets"])==3532 and len(ids["regression"])==29 and
            set(map(tuple,ids["targets"])).isdisjoint(map(tuple,ids["regression"])), "Kümeler")
    return checks + ["disjoint_addresses"]
