"""Two-root ablations of the frozen P201 hybrid on the two P203 news continuations."""
from itertools import combinations
import math
from pathlib import Path

from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p201_ufak_hybrid import engine
from experiments.p201_ufak_hybrid.inputs import SEEDS
from experiments.p202_root_affix import pilot as p202
from experiments.p203_root_ids import pilot as p203
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
PARENT = p203.BASE / "runs/20261206T071915962400Z"
FOCUS = {"halktv:38234/5": (48000,34115), "halktv:11177/9": (129268,183132)}
OUTPUTS = ["run.json","result.json","SONUC.md"]


def verify():
    path = BASE / "preparation.json"
    for name, expected in read(path)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P204 girdisi değişti " + name)
    verified(PARENT/"receipt.json", p203.verify(), p203.OUTPUTS)
    return digest(path)


def pairs_for(meta):
    first = FOCUS[meta["id"]]
    ids = [r["id"] for r in meta["roots"]]
    if len(set(ids)) != 3 or len(ids) != 3 or not set(first).issubset(ids):
        raise ValueError("Beklenen üç etkin kök ve odak çift bulunamadı")
    return [first] + [pair for pair in combinations(ids,2) if set(pair) != set(first)]


def mask_pair(batch, at, roots, pair):
    a,b = pair
    ids = batch[-2][at]
    return p203.suppress(batch, at, roots & ((ids == a) | (ids == b)))


def pair_effect(pair, measured, opened, old):
    a,b = (old["single"][str(i)] for i in pair)
    expected = a["delta_bits"] + b["delta_bits"]
    delta = measured["bits"] - opened["bits"]
    token_delta = [x-y for x,y in zip(measured["token_bits"],opened["token_bits"],strict=True)]
    token_interaction = [x-y-z for x,y,z in zip(token_delta,a["delta_token_bits"],b["delta_token_bits"],strict=True)]
    interaction = delta-expected
    if not (math.isclose(sum(token_delta), delta, abs_tol=1e-9) and
            math.isclose(sum(token_interaction), interaction, abs_tol=1e-9)):
        raise ValueError("Hedef token ve toplam bit farkları uyuşmuyor")
    return dict(ids=list(pair), loss=measured, single_bits=[a["delta_bits"],b["delta_bits"]],
                expected_bits=expected, delta_bits=delta, interaction_bits=interaction,
                third_given_pair_bits=old["joint_bits"]-delta,
                token_delta_bits=token_delta, token_interaction_bits=token_interaction)


def execute(tick):
    env = p202.p201.configure()
    previous = read(PARENT/"result.json")
    cases = p203.prepare("cuda")
    base = engine.load_base("cuda")
    results = {}
    for key,(meta,_,_,_) in cases.items():
        if meta != previous["cases"][key]["meta"]:
            raise ValueError("Haber, kökler veya hedef P203 kaydından farklı " + key)
        results[key] = dict(meta=meta, focus_ids=list(FOCUS[key]), seeds={})
    for seed in SEEDS:
        adapter = p202.frozen_adapter(seed,base.device)
        for key,(meta,batch,at,roots) in cases.items():
            tick(f"{seed} · {key} · iki P203 kontrolü ve üç kök çifti")
            old = previous["cases"][key]["seeds"][str(seed)]
            opened = p203.score(base,adapter,batch,at)
            closed = p203.score(base,adapter,p203.suppress(batch,at,roots),at)
            errors = {}
            for name,current in (("both",opened),("no_root",closed)):
                reference = dict(nats=old[name]["nats"],bytes=meta["nbytes"],samples=1)
                errors[name] = p203.replay(current,reference,meta)
            effects = []
            for pair in pairs_for(meta):
                observed = p203.score(base,adapter,mask_pair(batch,at,roots,pair),at)
                effects.append(pair_effect(pair,observed,opened,old))
            # Third finite difference of the three binary root switches.
            three_way = old["residual_bits"] - sum(p["interaction_bits"] for p in effects)
            results[key]["seeds"][str(seed)] = dict(pairs=effects, replay_error_bpb=errors,
                all_roots_delta_bits=old["joint_bits"], p203_residual_bits=old["residual_bits"],
                three_way_bits=three_way)
    return dict(environment=env,p201_run=previous["p201_run"],p203_run=PARENT.name,cases=results)
