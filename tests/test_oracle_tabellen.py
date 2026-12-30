"""Gegenprobe der vorgerechneten Tabellen: Ordnung der Spalten und je Klasse Stichproben neu gerechnet."""

import numpy as np
import pytest

import ogl_evaluation as ev

pytest.importorskip("scipy.optimize")

import messung  # noqa: E402

GROSS = ev.lade_gross()
ZWEI = ev.lade_zwei_tueren()


def test_gross_hat_die_genannten_klassen_und_spielzahlen():
    anzahl = {k: sum((z["wachen"], z["tueren"], z["gegnerzuege"]) == k for z in GROSS) for k in ev.GROSS_KLASSEN}
    assert anzahl == {(2, 3, 3): 50, (2, 4, 4): 50, (2, 5, 5): 30, (3, 2, 4): 50} and len(GROSS) == 180


def test_gross_spalten_liegen_im_bereich_und_die_schranken_sind_eng():
    for z in GROSS:
        assert all(0 <= z[k] <= 1 for k in ("nach_mittel", "nach_min", "nach_max", "gradient", "slsqp"))
        assert z["nach_min"] - 1e-6 <= z["nach_mittel"] <= z["nach_max"] + 1e-6
        assert z["unten"] <= z["oben"] + 1e-6 <= z["mit_los"] + 2e-6
        assert z["oben"] - z["unten"] <= 1.1e-3


def _erstes(klasse, instanz=None):
    return next(x for x in GROSS if (x["wachen"], x["tueren"], x["gegnerzuege"]) == klasse and (instanz is None or x["instanz"] == instanz))


def test_gross_schranken_je_klasse_neu_gerechnet():
    """Je Klasse ein Spiel: Wert mit Los per LP, Wert ohne Los mit dem Schrankenverfahren."""
    for klasse in ev.GROSS_KLASSEN:
        z = _erstes(klasse)
        u = messung.gross_spiel(*klasse, z["instanz"])
        mit_los = messung.S.cor_value(u)[0]
        assert mit_los == pytest.approx(z["mit_los"], abs=2e-6)
        r = messung.S.global_value(u, tol=9e-4, max_nodes=2000, max_seconds=30.0, vcor=mit_los, starts=6, seed=999)
        assert r["low"] == pytest.approx(z["unten"], abs=2e-3) and z["unten"] <= r["up"] + 1e-3


def test_gross_trefferanteile_eines_spiels_neu_gerechnet():
    """Ein ganzes Spiel (Band 0,1, weil Löser auf anderen Rechnern anders enden können)."""
    z = _erstes((2, 3, 3), 3)
    neu = messung.gross_zeile(2, 3, 3, 3)
    assert neu is not None
    for name in ("nach_mittel", "gradient", "slsqp"):
        assert neu[name] == pytest.approx(z[name], abs=0.1), name


def test_zwei_tueren_tabelle_und_stichprobe():
    assert len(ZWEI) == 600 and {z["gegnerzuege"] for z in ZWEI} == {2, 3, 4}
    for k in (2, 3, 4):
        for i in (0, 7, 199):
            z = next(x for x in ZWEI if x["gegnerzuege"] == k and x["instanz"] == i)
            neu = messung.zwei_tueren_zeile(k, i)
            assert neu["exakt"] == pytest.approx(z["exakt"], abs=2e-6)
            for name in ("wache1", "wache2", "zugleich"):
                assert neu[name] == pytest.approx(z[name], abs=0.05), (k, i, name)


def test_nachbessern_ueber_beide_reihenfolgen_stimmt_mit_dem_zaehlen_ueberein():
    """Bei zwei Türen: „wache1“ und „wache2“ sind beides Anteile von 49 Starts, also Vielfache von 1/49."""
    for z in ZWEI[::37]:
        for name in ("wache1", "wache2", "zugleich"):
            assert abs(z[name] * 49 - round(z[name] * 49)) < 1e-4
    assert np.isfinite([z["exakt"] for z in ZWEI]).all()
