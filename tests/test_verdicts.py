"""Verdikt als reine Funktion: drei Fälle, Art und jede Zahl im Text."""

import pytest

import ogl_evaluation as ev


@pytest.mark.parametrize("p,q,art,teile", [
    (0.9, 0.9, "warning", ["In beiden Reihenfolgen unter dem höchsten Wert", "9,0 %", "25,0 %"]),
    (1.0, 1.0, "warning", ["0,0 %", "25,0 %"]),
    (0.9, 0.5, "info", ["Nur in einer Reihenfolge erreicht", "Fängt Wache 1 an", "fängt Wache 2 an, nur 9,0 %"]),
    (0.5, 0.9, "info", ["Fängt Wache 2 an", "fängt Wache 1 an, nur 9,0 %"]),
    (0.5, 0.5, "success", ["In beiden Reihenfolgen erreicht", "25,0 %"]),
])
def test_die_faelle(p, q, art, teile):
    a, text = ev.verdict_start(p, q)
    assert a == art
    for t in teile:
        assert t in text, (t, text)


def test_erfolg_in_beiden_reihenfolgen_nur_mit_einer_wache_bei_haelfte():
    """Beide Reihenfolgen erreichen den höchsten Wert nur von der Mitte aus oder wenn eine Wache bei 50 % steht und die andere immer dieselbe Tür nimmt
    (dann kann die erste allein nichts verbessern und bleibt bei 50 %)."""
    erfolg = [(p, q) for p in range(0, 101, 5) for q in range(0, 101, 5) if ev.verdict_start(p / 100, q / 100)[0] == "success"]
    assert erfolg == [(0, 50), (50, 0), (50, 50), (50, 100), (100, 50)]
