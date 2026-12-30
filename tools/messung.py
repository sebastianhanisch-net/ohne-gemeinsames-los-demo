"""Erzeugt die vorgerechneten Tabellen.

data/zwei_tueren.csv  je 200 Zufallsspiele 2 × 2 × K (K = 2, 3, 4 Züge des Gegners), 49 Starts: Anteil der Starts, die den höchsten Wert (auf 0,001)
                      erreichen, für „nachbessern“ in beiden Reihenfolgen und für „beide zugleich“ (Regel wie in der App).
data/gross.csv        größere Spiele (2 Wachen mit 3, 4, 5 Türen und Gegnerzügen; 3 Wachen, 2 Türen, 4 Gegnerzüge), je Spiel 20 gemeinsame Zufallsstarts:
                      Schrankenverfahren (unten, oben), „nachbessern“ in allen Reihenfolgen, Gradient (4000 Schritte, bei Gleichstand der erste Zug) und SLSQP.
                      Kriterium für alle drei: der beste Plan, den das Verfahren unterwegs gesehen hat (beim Nachbessern ist das der letzte).

Gewinnchancen gleichverteilt in [0, 1] aus SplitMix64. Braucht scipy. Aufruf:  python tools/messung.py [zwei] [gross]   (ohne Angabe beides, rund 15 Minuten)
"""

import itertools
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
sys.path.insert(0, str(HIER.parent))

import numpy as np  # noqa: E402

import ogl_algorithm as A  # noqa: E402
import schranke as S  # noqa: E402
from ogl_rng import SplitMix64  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

DATEN = HIER.parent / "data"
N_ZWEI = 200
STARTS_GROSS, TOL = 20, 1e-3
GROSS = ((2, 3, 3, 50), (2, 4, 4, 50), (2, 5, 5, 30), (3, 2, 4, 50))


def zwei_tueren_spiel(k: int, i: int) -> np.ndarray:
    r = SplitMix64(S.seed_for("s2zufall", k, i))
    return np.array([r.random() for _ in range(4 * k)]).reshape(2, 2, k)


def zwei_tueren_zeile(k: int, i: int) -> dict:
    gitter = np.round(np.arange(0, 7) / 6, 6)
    p7, q7 = (x.ravel() for x in np.meshgrid(gitter, gitter, indexing="ij"))
    u = zwei_tueren_spiel(k, i)
    v = A.exakt(u)[0]
    e1 = np.array([A.abwechselnd(u, float(a), float(b), erste=1)[-1][2] for a, b in zip(p7, q7)])
    e2 = np.array([A.abwechselnd(u, float(a), float(b), erste=2)[-1][2] for a, b in zip(p7, q7)])
    gv = A.gradient(A.koeffizienten(u), p7, q7, schritte=2000)[2]
    return {"gegnerzuege": k, "instanz": i, "exakt": v, "wache1": float((e1 >= v - TOL).mean()), "wache2": float((e2 >= v - TOL).mean()),
            "zugleich": float((gv >= v - TOL).mean())}


def gross_spiel(n: int, m: int, k: int, inst: int) -> np.ndarray:
    return S.random_game(SplitMix64(S.seed_for("s2gross", n, m, k, inst)), n, m, k, "uniform")


def slsqp_beste(u: np.ndarray, xs: list) -> float:
    """SLSQP wie in schranke.slsqp; gezählt wird der beste Plan über alle Zwischenpunkte (dasselbe Kriterium wie beim Gradienten)."""
    n, m, k = len(xs), len(xs[0]), u.shape[-1]

    def teile(z):
        return [z[i * m:(i + 1) * m] for i in range(n)]

    def wert(z):
        plan = [np.clip(p, 0, None) for p in teile(z)]
        return S.value(u, [p / p.sum() if p.sum() > 0 else np.ones(m) / m for p in plan])

    def jac(z):
        j = np.zeros((k, n * m + 1))
        for i in range(n):
            j[:, i * m:(i + 1) * m] = S.reply_matrix(u, teile(z), i).T
        j[:, -1] = -1
        return j

    summen = np.zeros((n, n * m + 1))
    for i in range(n):
        summen[i, i * m:(i + 1) * m] = 1
    z0 = np.concatenate(list(xs) + [[S.value(u, xs)]])
    gesehen = [wert(z0)]
    ergebnis = minimize(lambda z: -z[-1], z0, jac=lambda z: -np.eye(n * m + 1)[-1], method="SLSQP",
                        bounds=[(0, 1)] * (n * m) + [(float(u.min()) - 1, float(u.max()) + 1)], callback=lambda z: gesehen.append(wert(z)),
                        constraints=[{"type": "ineq", "fun": lambda z: S.payoff_vector(u, teile(z)) - z[-1], "jac": jac},
                                     {"type": "eq", "fun": lambda z: summen @ z - 1, "jac": lambda z: summen}],
                        options={"maxiter": 200, "ftol": 1e-10})
    return max(gesehen + [wert(ergebnis.x)])


def gross_starts(n: int, m: int, k: int, inst: int) -> list:
    r = SplitMix64(S.seed_for("s2start", n, m, k, inst + 1))
    return [S.random_start(r, n, m) for _ in range(STARTS_GROSS)]


def gross_zeile(n: int, m: int, k: int, inst: int) -> dict | None:
    """None, wenn die Schranke nach 2000 Knoten nicht eng genug ist (dann zählt das Spiel nicht)."""
    u = gross_spiel(n, m, k, inst)
    vlos = S.cor_value(u)[0]
    r = S.global_value(u, tol=9e-4, max_nodes=2000, max_seconds=60.0, vcor=vlos, starts=6, seed=999)
    if not r["done"] and r["up"] - r["low"] > 1.1 * TOL:
        return None
    starts = gross_starts(n, m, k, inst)
    je_ordnung = []
    for o in itertools.permutations(range(n)):
        v = u.transpose(tuple(o) + (n,))
        werte = np.array([S.alternate(v, [xs[i] for i in o])[0] for xs in starts])
        je_ordnung.append(float((werte >= r["low"] - TOL).mean()))
    vg = S.gradient_batch(u, starts, steps=4000)
    vs = np.array([slsqp_beste(u, xs) for xs in starts])
    return {"wachen": n, "tueren": m, "gegnerzuege": k, "instanz": inst, "mit_los": vlos, "unten": r["low"], "oben": r["up"],
            "nach_mittel": float(np.mean(je_ordnung)), "nach_min": min(je_ordnung), "nach_max": max(je_ordnung),
            "gradient": float((vg >= r["low"] - TOL).mean()), "slsqp": float((vs >= r["low"] - TOL).mean())}


def schreiben(datei: Path, zeilen) -> None:
    mit_kopf = False
    with open(datei, "w", encoding="utf-8", newline="\n") as f:
        for z in zeilen:
            if not mit_kopf:
                f.write(";".join(z) + "\n")
                mit_kopf = True
            f.write(";".join(str(v) if isinstance(v, int) else f"{v:.6f}" for v in z.values()) + "\n")
            f.flush()


def zwei_zeilen():
    for k in (2, 3, 4):
        t = time.perf_counter()
        for i in range(N_ZWEI):
            yield zwei_tueren_zeile(k, i)
        print(f"zwei Türen, {k} Gegnerzüge: {time.perf_counter() - t:.0f} s", flush=True)


def gross_zeilen():
    for n, m, k, anzahl in GROSS:
        t = time.perf_counter()
        fertig = inst = 0
        while fertig < anzahl and inst < 2 * anzahl:
            z = gross_zeile(n, m, k, inst)
            inst += 1
            if z is not None:
                fertig += 1
                yield z
        print(f"{n} Wachen, {m} Türen, {k} Gegnerzüge: {fertig} Spiele aus {inst}, {time.perf_counter() - t:.0f} s", flush=True)


def main(teile):
    start = time.perf_counter()
    if "zwei" in teile:
        schreiben(DATEN / "zwei_tueren.csv", zwei_zeilen())
    if "gross" in teile:
        schreiben(DATEN / "gross.csv", gross_zeilen())
    print(f"fertig nach {time.perf_counter() - start:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:] or ["zwei", "gross"])
