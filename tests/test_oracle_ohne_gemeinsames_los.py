"""Anderer Rechenweg: Schrankenverfahren (LP, Verzweigen und Schranken) und Raster gegen die Aufzählung, LP gegen die beste Antwort einer Wache,
Eigenschaften der Verfahren (Haltepunkte, Vertauschen, gemeinsamer Weg)."""

import functools

import numpy as np
import pytest

import ogl_algorithm as A
import ogl_evaluation as ev

pytest.importorskip("scipy.optimize")

import schranke as S  # noqa: E402

SPIEL = A.spiel_beide()
_weg = functools.lru_cache(maxsize=None)(ev.gemeinsamer_weg)      # jeder Weg wird nur einmal gerechnet


def _zufall(k, i):
    r = S.SplitMix64(S.seed_for("orakel", k, i))
    return np.array([r.random() for _ in range(4 * k)]).reshape(2, 2, k)


def test_exakt_gegen_raster_und_schrankenverfahren():
    g = np.linspace(0, 1, 201)
    spiele = [SPIEL] + [_zufall(k, i) for k in (2, 3, 4) for i in range(4)]
    for u in spiele:
        v, p, q = A.exakt(u)
        c = A.koeffizienten(u)
        assert float(A.wert(c, p, q)) == pytest.approx(v, abs=1e-12)
        raster = float(A.wert(c, g[:, None], g[None, :]).max())
        assert raster <= v + 1e-9 and v - raster < 6e-3
    for u in spiele[::3]:
        v = A.exakt(u)[0]
        r = S.global_value(u, tol=1e-3, max_nodes=2000, max_seconds=10.0, starts=4)
        assert r["low"] - 1e-7 <= v <= r["up"] + 1e-7


def test_beste_antwort_gegen_das_lp():
    for i in range(60):
        u = _zufall(2 + i % 3, i)
        c = A.koeffizienten(u)
        q = (i % 11) / 10
        x, v = A.beste_antwort_1d(c[:, 0] + c[:, 2] * q, c[:, 1] + c[:, 3] * q, 0.5)
        g = np.array([[u[a, :, b] @ [q, 1 - q] for b in range(u.shape[2])] for a in (0, 1)])     # G[a1, b] bei festem q
        lp = S.maxmin_lp(g)[0]
        assert v == pytest.approx(lp, abs=1e-8)
        assert float(A.wert(c, x, q)) == pytest.approx(v, abs=1e-9)


def test_haltepunkte_kann_keine_wache_allein_verbessern_und_der_wert_sinkt_nie():
    raster = np.linspace(0, 1, 201)
    for i in range(25):
        u = _zufall(3, i)
        c = A.koeffizienten(u)
        v = A.exakt(u)[0]
        for erste in (1, 2):
            lauf = A.abwechselnd(u, 0.9, 0.2, erste=erste)
            werte = [w for _, _, w, _ in lauf]
            assert all(b >= a - 1e-12 for a, b in zip(werte, werte[1:]))
            p, q, w, _ = lauf[-1]
            assert A.wert(c, raster, q).max() <= w + 1e-9 and A.wert(c, p, raster).max() <= w + 1e-9
            assert w <= v + 1e-9


def test_wache_2_zuerst_ist_das_spiegelbild():
    """Im Beispiel sind die Wachen austauschbar: Wache 2 zuerst von (p, q) ist Wache 1 zuerst von (q, p) mit vertauschten Koordinaten."""
    for p in (0.0, 0.2, 0.45, 0.9, 1.0):
        for q in (0.0, 0.35, 0.5, 0.95, 1.0):
            a = A.abwechselnd(SPIEL, p, q, erste=2)
            b = A.abwechselnd(SPIEL, q, p, erste=1)
            assert len(a) == len(b)
            np.testing.assert_allclose([(y, x, w) for x, y, w, _ in b], [(x, y, w) for x, y, w, _ in a], atol=1e-9)


def test_gemeinsamer_weg_vom_haltepunkt_laeuft_gerade_und_der_wert_sinkt_nie():
    for start in ((0.1, 0.9), (1.0, 0.0)):
        pfad = _weg(*start)
        assert all(abs(p + q - 1) < 1e-9 for p, q, _ in pfad)
        werte = [w for _, _, w in pfad]
        assert all(b >= a - 1e-12 for a, b in zip(werte, werte[1:]))
        assert max(werte) >= 0.249 and max(werte) <= 0.25 + 1e-9


def test_eine_stoerung_in_der_letzten_stelle_aendert_den_weg_nicht():
    a = _weg(0.1, 0.9)
    b = _weg(0.1 + 1e-15, 0.9)
    assert max(max(abs(x[0] - y[0]), abs(x[1] - y[1])) for x, y in zip(a, b)) < 1e-12


def test_vom_haltepunkt_in_31_schritten_oben():
    pfad = _weg(0.1, 0.9)
    assert ev.erster_schritt_ueber(pfad, 0.249) == 31
