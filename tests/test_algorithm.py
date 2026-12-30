"""Kern gegen die Handrechnung: zwei Türen, beide Wachen müssen hin. Tür 1 gewinnt mit p·q, Tür 2 mit (1−p)(1−q), der Plan ist das Kleinere wert."""

from fractions import Fraction as F

import pytest

import ogl_algorithm as A
import ogl_evaluation as ev

U = A.spiel_beide()


def _wert(p, q):
    return min(p * q, (1 - p) * (1 - q))


def test_handrechnung_start_0_9_0_9():
    """0,81 und 0,01: Wert 0,01. Wache 1 setzt 0,9 p = 0,1 (1 − p), also p = 0,1: beide Türen 0,09. Danach kann keine Wache allein verbessern."""
    p1 = 1 - F(9, 10)
    assert _wert(F(9, 10), F(9, 10)) == F(1, 100)
    assert _wert(p1, F(9, 10)) == F(9, 100)
    assert max(_wert(p1, F(i, 1000)) for i in range(1001)) == F(9, 100)
    s = ev.analyse(0.9, 0.9)
    assert s.wert0 == pytest.approx(0.01)
    assert (s.ende1[0], s.ende1[1], s.ende1[2]) == pytest.approx((0.1, 0.9, 0.09))
    assert (s.ende2[0], s.ende2[1], s.ende2[2]) == pytest.approx((0.9, 0.1, 0.09))
    assert len(s.lauf1) == 2 and s.lauf1[1][3] == 1 and s.lauf2[1][3] == 2


def test_handrechnung_start_0_9_0_5_haengt_an_der_reihenfolge():
    s = ev.analyse(0.9, 0.5)
    assert (s.ende1[0], s.ende1[1], s.ende1[2]) == pytest.approx((0.5, 0.5, 0.25))
    assert (s.ende2[0], s.ende2[1], s.ende2[2]) == pytest.approx((0.9, 0.1, 0.09))


@pytest.mark.parametrize("q0", [F(1, 10), F(3, 10), F(1, 2), F(7, 10), F(9, 10)])
def test_endwert_ist_q0_mal_eins_minus_q0(q0):
    for p0 in (0.0, 0.25, 0.9):
        if (p0, float(q0)) == (0.0, 0.0):
            continue
        s = ev.analyse(p0, float(q0))
        soll = float(q0 * (1 - q0))
        if abs(p0 + float(q0) - 1) < 1e-12:                                   # schon ein Haltepunkt: nichts passiert
            assert s.ende1[2] == pytest.approx(p0 * (1 - p0))
        else:
            assert s.ende1[2] == pytest.approx(soll)


def test_reine_starts_randfaelle():
    """(1, 1), (0, 0), (1, 0), (0, 1): jede Wache allein hat bei jedem Anteil 0, weil die andere nie an die andere Tür geht. (0,3 1): die erste kann nichts tun,
    die zweite antwortet auf 0,3."""
    for p0, q0 in ((1.0, 1.0), (0.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
        s = ev.analyse(p0, q0)
        assert s.ende1 == s.lauf1[0] and s.ende2 == s.lauf2[0] and s.ende1[2] == 0
    s = ev.analyse(0.3, 1.0)
    assert (s.ende1[0], s.ende1[1], s.ende1[2]) == pytest.approx((0.3, 0.7, 0.21))


def test_hoechster_wert_ist_ein_viertel_in_der_mitte():
    v, p, q = A.exakt(U)
    assert (v, p, q) == pytest.approx((0.25, 0.5, 0.5))


def test_gemeinsamer_schritt_vom_haltepunkt_macht_beide_tueren_besser():
    d = F(1, 100)
    p, q = F(1, 10) + d, F(9, 10) - d
    assert p * q > F(9, 100) and (1 - p) * (1 - q) > F(9, 100)
