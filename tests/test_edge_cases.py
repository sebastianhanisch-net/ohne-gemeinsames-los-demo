"""Randfälle: Ecken, Haltepunkte, Gleichstände, Grenzen der Regler, Linien an den Rändern."""

import numpy as np
import pytest

import ogl_algorithm as A
import ogl_constants as C
import ogl_evaluation as ev
import ogl_presets as P

SPIEL = A.spiel_beide()
RASTER = [i / 20 for i in range(21)]


def test_jeder_rasterstart_hat_endpunkte_auf_der_linie_oder_an_den_ecken():
    """Ein Endpunkt ist entweder p + q = 1 oder eine der Ecken (0, 0), (1, 1)."""
    for p in RASTER:
        for q in RASTER:
            for lauf in (ev.analyse(p, q).lauf1, ev.analyse(p, q).lauf2):
                e_p, e_q = lauf[-1][0], lauf[-1][1]
                assert ev.steckt_fest(e_p, e_q) or abs(e_p + e_q - 1) < 1e-9, (p, q, e_p, e_q)
                assert lauf[-1][2] <= 0.25 + 1e-12


def test_steckt_fest_nur_an_den_beiden_ecken():
    assert ev.steckt_fest(0, 0) and ev.steckt_fest(1, 1)
    assert not ev.steckt_fest(1, 0) and not ev.steckt_fest(0, 1) and not ev.steckt_fest(0.5, 0.5)


def test_an_den_ecken_entfaellt_die_dritte_linie():
    assert set(ev.linien(1, 1)) == {"nur Wache 1", "nur Wache 2"}
    assert set(ev.linien(0.1, 0.9)) == {"nur Wache 1", "nur Wache 2", "beide gegenläufig"}


def test_linien_bleiben_im_quadrat():
    for punkt in ((0, 0), (1, 0), (0.1, 0.9), (1, 1), (0.5, 0.5)):
        for d, werte in ev.linien(*punkt).values():
            assert len(d) == len(werte) and len(d) > 1
            assert d.min() >= -1 - 1e-9 and d.max() <= 1 + 1e-9


def test_linien_vom_haltepunkt_alleine_haben_ihr_hoechstes_beim_weggehen_null():
    linien = ev.linien(0.1, 0.9)
    for name in ("nur Wache 1", "nur Wache 2"):
        d, werte = linien[name]
        assert werte.max() == pytest.approx(0.09) and abs(d[np.argmax(werte)]) < 1e-6
    d, werte = linien["beide gegenläufig"]
    assert werte.max() == pytest.approx(0.25) and d[np.argmax(werte)] == pytest.approx(0.4)


def test_einrasten_begrenzt_und_rundet_auf_das_raster():
    spec = P.SETTING_SPECS["p_wahl"]
    assert [P.einrasten(x, spec) for x in (-3, 0, 2, 3, 87, 100, 250)] == [0, 0, 0, 5, 85, 100, 100]
    assert C.ANTEIL_SCHRITT == 5


def test_toleranz_ist_inklusive():
    """„Erreicht“ heißt: höchstens 0,001 darunter, auch genau 0,001."""
    s = ev.analyse(0.5, 0.5)
    assert s.erreicht((0.5, 0.5, 0.25 - C.TOLERANZ)) and not s.erreicht((0.5, 0.5, 0.25 - 1.1 * C.TOLERANZ))


def test_gleichstand_der_antwort_nimmt_den_dem_alten_naechsten_anteil():
    """Bei q = 1 ist jeder Anteil von Wache 1 gleich schlecht (Wert 0): sie bleibt, wo sie ist."""
    lauf = A.abwechselnd(SPIEL, 0.3, 1.0, erste=1)
    assert lauf[1][3] == 2
