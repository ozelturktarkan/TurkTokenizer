"""Sabit kanıtlarla aynı seçimleri tam ve artımlı hesapla. Burada kaynak etiketi yok."""
from statistics import median
from time import perf_counter
from .hazirla import require

# Kanıt kaynağı, P502 dal oyu, P517 kişi kısıtı.
CONFIGS = {
    "A": ("local", "", False),
    "B": ("joint", "", False),
    "C": ("joint", "", True),
    "D": ("joint", "ortak", True),
    "E": ("joint", "yol", True),
    "F": ("local", "ortak", True),
}
CLASH = ("!",)
REPEATS = 3


def route(row, config):
    if row is None:
        return ()
    source, mode, protect = CONFIGS[config]
    key = row[source]
    pool = tuple(row[mode]) if mode else ()
    if pool == CLASH:
        return CLASH
    if key:
        if pool and key not in pool:
            return CLASH
        pool = (key,)
    if protect and pool and row["allowed"]:
        pool = tuple(k for k in pool if k in row["allowed"])
        if not pool:
            return CLASH
    return pool


def index_inputs(rows):
    idx = {k:set() for k in ("special","branch","person")}
    for i, row in enumerate(rows):
        if row is None:
            continue
        if row["local"] != row["joint"]:
            idx["special"].add(i)
        if row["ortak"] or row["yol"]:
            idx["branch"].add(i)
        if row["allowed"] and (row["local"] or row["joint"] or row["ortak"] or row["yol"]):
            idx["person"].add(i)
    return idx


def affected(idx, before, after):
    dirty = set()
    for a,b,k in zip(CONFIGS[before], CONFIGS[after], ("special","branch","person"), strict=True):
        if a != b:
            dirty.update(idx[k])
    return sorted(dirty)


def cycle(rows):
    t = perf_counter()
    idx = index_inputs(rows)
    build = perf_counter()-t
    t = perf_counter()
    initial = [route(row,"A") for row in rows]
    first = perf_counter()-t
    for row,value in zip(rows,initial,strict=True):
        if row is not None:
            row["results"] = {"A":value}
    previous = initial
    times = []
    before = "A"
    for after in (*tuple(CONFIGS)[1:], "A"):
        full_times, delta_times = [], []
        for rep in range(REPEATS):
            # Sıra etkisini azalt. Her iki yöntem de yeni bir durum listesi döndürür.
            for delta in ((False, True) if rep%2==0 else (True,False)):
                t = perf_counter()
                if delta:
                    dirty = affected(idx,before,after)
                    update = previous.copy()
                    for i in dirty:
                        update[i] = route(rows[i],after)
                    delta_times.append(perf_counter()-t)
                else:
                    full = [route(row,after) for row in rows]
                    full_times.append(perf_counter()-t)
            require(full==update, f"{before} → {after} artımlı fark")
        changed = sum(a!=b for a,b in zip(previous,full,strict=True))
        require(changed<=len(dirty),"Yeniden hesaplama kapsamı")
        times.append(dict(start=before,end=after,all=len(rows),revisit=len(dirty),changed=changed,
                          full_s=median(full_times),delta_s=median(delta_times),different=0,
                          full_samples=full_times,delta_samples=delta_times))
        if after!="A":
            for row,value in zip(rows,full,strict=True):
                if row is not None:
                    row["results"][after] = value
        previous,before = full,after
    require(previous==initial, "Başlangıca dönüş")
    return dict(index_s=build,first_s=first,steps=times,repeats=REPEATS,rollback=True)
