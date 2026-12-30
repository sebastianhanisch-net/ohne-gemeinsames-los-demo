"""Jede Zahl aus README, App-Texten und Hilfetexten wird hier nachgerechnet."""

import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

import ogl_algorithm as A
import ogl_constants as C
import ogl_evaluation as ev

WURZEL = Path(__file__).resolve().parent.parent
README = (WURZEL / "README.md").read_text(encoding="utf-8")
APP = (WURZEL / "app.py").read_text(encoding="utf-8")
GROSS = ev.lade_gross()
ZWEI = ev.lade_zwei_tueren()
SPIEL = A.spiel_beide()


def _zeile(*zellen):
    return "| " + " | ".join(zellen) + " |"


def _ende(lauf):
    p, q, w, _ = lauf[-1]
    return f"{ev.komma(100 * p, 0)} % / {ev.komma(100 * q, 0)} % ({ev.prozent(w)})"


@pytest.mark.parametrize("p,q", [(90, 90), (90, 50), (90, 10), (70, 30), (20, 60), (100, 100), (30, 100)])
def test_tabelle_nachbessern(p, q):
    s = ev.analyse(p / 100, q / 100)
    assert _zeile(f"{p} % / {q} %", ev.prozent(s.wert0), _ende(s.lauf1), _ende(s.lauf2)) in README


def test_raster_101_mal_101():
    gitter = [i / 100 for i in range(101)]
    n1 = n2 = beide = keine = schritte = 0
    for p in gitter:
        for q in gitter:
            a = A.abwechselnd(SPIEL, p, q, erste=1)
            b = A.abwechselnd(SPIEL, p, q, erste=2)
            t1, t2 = a[-1][2] >= 0.25 - 1e-3, b[-1][2] >= 0.25 - 1e-3
            n1 += t1
            n2 += t2
            beide += t1 and t2
            keine += not (t1 or t2)
            schritte = max(schritte, len(a) - 1, len(b) - 1)
    assert (n1, n2, beide, keine, schritte) == (721, 721, 77, 8836, 1)
    assert f"{ev.prozent(n1 / 10201)}" == "7,1 %"
    assert "mit Wache 1 zuerst 721 (7,1 %), mit Wache 2 zuerst 721, in beiden Reihenfolgen 77, in keiner 8836" in README


def test_haltepunkte_sind_die_linie_und_die_beiden_ecken():
    g = [i / 100 for i in range(101)]
    for p in g:
        assert ev.wert(p, 1 - p) == pytest.approx(min(p * (1 - p), (1 - p) * p))
    # Haltepunkt = keine Wache allein kann verbessern (Raster 0,01): genau die Linie p + q = 1 und die Ecken (0,0), (1,1)
    c = A.koeffizienten(SPIEL)
    x = np.array(g)
    for p in g[::5]:
        for q in g[::5]:
            v = float(A.wert(c, p, q))
            halt = float(A.wert(c, x, q).max()) <= v + 1e-12 and float(A.wert(c, p, x).max()) <= v + 1e-12
            assert halt == (abs(p + q - 1) < 1e-9 or ev.steckt_fest(p, q)), (p, q)


def test_beide_zugleich_von_439_der_441_starts():
    g = np.round(np.arange(0, 21) / 20, 2)
    p, q = (v.ravel() for v in np.meshgrid(g, g, indexing="ij"))
    _, _, werte = A.gradient(A.koeffizienten(SPIEL), p, q, schritte=2000, eta=C.ETA)
    ok = werte >= 0.25 - 1e-3
    assert int(ok.sum()) == 439
    assert sorted((float(a), float(b)) for a, b, o in zip(p, q, ok) if not o) == [(0.0, 0.0), (1.0, 1.0)]
    assert "439 der 441 Rasterstarts" in README and "441 Starts" in README


@pytest.mark.parametrize("eta,schritt", [(0.5, 31), (0.2, 176)])
def test_schritte_bis_zur_mitte(eta, schritt):
    *_, pfad = A.gradient(A.koeffizienten(SPIEL), 0.1, 0.9, schritte=2000, eta=eta, spur=True)
    assert ev.erster_schritt_ueber(pfad, 0.249) == schritt
    assert f"nach {schritt} Schritten" in README or f"erst nach {schritt}" in README


def test_schrittweite_0_05_reicht_in_2000_schritten_nicht():
    _, _, wert, _ = A.gradient(A.koeffizienten(SPIEL), 0.1, 0.9, schritte=2000, eta=0.05, spur=True)
    assert wert[0] < 0.249 and ev.prozent(float(wert[0])) == "24,8 %" and "(24,8 %)" in README


def test_tabelle_groessere_spiele_im_readme():
    for t in ev.gross_tabelle(GROSS):
        zellen = (f"{t['wachen']}, {t['tueren']}, {t['gegnerzuege']}", str(t["spiele"]), ev.prozent(t["nachbessern"], 0), ev.prozent(t["zugleich"], 0),
                  ev.prozent(t["slsqp"], 0), f"{t['ohne_treffer_nach']} / {t['ohne_treffer_zugleich']} / {t['ohne_treffer_slsqp']}", str(t["reihenfolge"]))
        assert _zeile(*zellen) in README, zellen


def test_tabelle_zwei_tueren_andere_chancen():
    anzahl = []
    for k in (2, 3, 4):
        g = [z for z in ZWEI if z["gegnerzuege"] == k]
        assert len(g) == 200
        verfehlt = sum(z["zugleich"] < 1 - 1e-9 for z in g)
        anzahl.append(verfehlt)
        zellen = [str(k)] + [ev.prozent(sum(z[n] for z in g) / 200, 0) for n in ("wache1", "wache2", "zugleich")] + [str(verfehlt)]
        assert _zeile(*zellen) in README, zellen
    assert (min(anzahl), max(anzahl)) == (92, 110) and "92 bis 110 von je 200" in README


def test_zahlen_in_app_und_hilfetexten():
    assert C.TOLERANZ == 1e-3 and "0,1 Prozentpunkte" in APP and "je Spiel werden 20 zufällige Starts" in APP
    assert C.ETA == 0.5 and r"\eta = 0{,}5" in APP
    s = ev.analyse(0.9, 0.9)
    assert ev.prozent(s.hoechst) == "25,0 %" and ev.prozent(0.5) == "50,0 %"
    at = AppTest.from_file(str(WURZEL / "app.py"), default_timeout=300)
    at.run()
    assert any("Mit gemeinsamem Los wären es 50,0 %" in c.value for c in at.caption)
    assert any("Endpunkte: Wache 1 zuerst 10 % / 90 %, Wache 2 zuerst 90 % / 10 %" in c.value for c in at.caption)


def test_mit_gemeinsamem_los_sind_es_die_haelfte():
    """Los: je zur Hälfte beide an Tür 1 oder beide an Tür 2, dann gewinnt an jeder Tür die Hälfte; mehr geht nicht."""
    assert min(0.5 * 1 + 0.5 * 0, 0.5 * 0 + 0.5 * 1) == 0.5


def test_keine_offenen_stellen_und_keine_inneren_woerter():
    for text in (README, APP, *C.PRESET_HELP.values()):
        assert "TODO" not in text and not re.search(r"\bStück\b|\bPhase 0\b|\bE2-\d\b", text)


def test_der_beste_unterwegs_gesehene_wert_haengt_nicht_an_der_letzten_nachkommastelle():
    """Die Endwerte neben dem Grat kippen mit der Rundung, der beste unterwegs gesehene Wert nicht: auch mit gestörten Starts 439 von 441."""
    g = np.round(np.arange(0, 21) / 20, 2)
    p, q = (v.ravel() for v in np.meshgrid(g, g, indexing="ij"))
    for stoerung in (1e-15, -1e-15):
        _, _, werte = A.gradient(A.koeffizienten(SPIEL), np.clip(p + stoerung, 0, 1), q, schritte=2000, eta=C.ETA)
        assert int((werte >= 0.25 - 1e-3).sum()) == 439
    assert "unterwegs auf 0,1 Prozentpunkte" in README


@pytest.mark.parametrize("k,mehr_schritte,niedriger", [(2, 2, 1), (3, 8, 3), (4, 1, 0)])
def test_verfehlte_starts_haben_beide_ursachen(k, mehr_schritte, niedriger):
    """Je Zahl der Gegnerzüge ein Spiel, in dem zehnmal so viele Schritte einem verfehlten Start helfen, und eines, in dem ein Start deutlich darunter bleibt."""
    import messung

    g = np.round(np.arange(0, 7) / 6, 6)
    p, q = (v.ravel() for v in np.meshgrid(g, g, indexing="ij"))

    def spaeter(instanz):
        u = messung.zwei_tueren_spiel(k, instanz)
        c, v = A.koeffizienten(u), A.exakt(u)[0]
        fehlt = A.gradient(c, p, q, schritte=2000)[2] < v - 1e-3
        assert fehlt.any()
        return A.gradient(c, p[fehlt], q[fehlt], schritte=20000)[2], v

    werte, v = spaeter(mehr_schritte)
    assert (werte >= v - 1e-3).any()
    werte, v = spaeter(niedriger)
    assert (werte < v - 0.01).any()
    assert "teils niedrigere Gipfel, teils die schrumpfenden Schritte" in README


def test_readme_testzahl_stimmt_mit_der_sammlung():
    lauf = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "tests"], cwd=WURZEL,
                          capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)
    anzahl = int(re.search(r"(\d+) tests collected", lauf.stdout).group(1))
    assert f"Zusammen {anzahl} Tests" in README
