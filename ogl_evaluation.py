"""Kennzahlen eines Startpunkts, die vorgerechneten Tabellen und die Verdikte als reine Funktionen (Art, Text).

p, q sind in diesem Modul Anteile zwischen 0 und 1; die Regler der App liefern Prozent."""

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

import ogl_algorithm as A
import ogl_constants as C

DATEN = Path(__file__).resolve().parent / "data"


def komma(x: float, stellen: int = 3) -> str:
    text = f"{x:.{stellen}f}"
    if float(text) == 0:
        text = text.lstrip("-")      # keine „-0,0 %“ aus Rundungsresten
    return text.replace(".", ",")


def prozent(x: float, stellen: int = 1) -> str:
    """0.09 -> „9,0 %“."""
    return f"{komma(100 * x, stellen)} %"


def plan_text(p: float, q: float) -> str:
    """„10 % / 90 %“: Anteile der Wache 1 und der Wache 2 an Tür 1."""
    return f"{komma(100 * p, 0)} % / {komma(100 * q, 0)} %"


def spiel():
    return A.spiel_beide()


def wert(p: float, q: float) -> float:
    return float(A.wert(A.koeffizienten(spiel()), p, q))


def hoechster_wert() -> float:
    return A.exakt(spiel())[0]


@dataclass(frozen=True)
class Start:
    p0: float
    q0: float
    wert0: float
    lauf1: list            # [(p, q, Wert, Wache)] mit Wache 1 zuerst
    lauf2: list            # dasselbe mit Wache 2 zuerst
    hoechst: float

    @property
    def ende1(self):
        return self.lauf1[-1]

    @property
    def ende2(self):
        return self.lauf2[-1]

    def erreicht(self, ende) -> bool:
        return ende[2] >= self.hoechst - C.TOLERANZ

    @property
    def schlechterer_endpunkt(self):
        """Der Endpunkt mit dem kleineren Wert; bei Gleichstand der mit Wache 1 zuerst."""
        return self.ende1 if self.ende1[2] <= self.ende2[2] + 1e-12 else self.ende2


def analyse(p0: float, q0: float) -> Start:
    u = spiel()
    return Start(p0, q0, wert(p0, q0), A.abwechselnd(u, p0, q0, erste=1), A.abwechselnd(u, p0, q0, erste=2), hoechster_wert())


def steckt_fest(p: float, q: float) -> bool:
    """(0, 0) und (1, 1): beide gehen nie zusammen an die andere Tür, die gemeinsame Richtung ist null."""
    return (abs(p) < 1e-9 and abs(q) < 1e-9) or (abs(p - 1) < 1e-9 and abs(q - 1) < 1e-9)


def schon_hoechst(p: float, q: float) -> bool:
    return wert(p, q) >= hoechster_wert() - 1e-12


def gemeinsamer_weg(p: float, q: float) -> list:
    """Weg von „beide zugleich“ ab (p, q): Liste (p, q, Wert)."""
    *_, pfad = A.gradient(A.koeffizienten(spiel()), p, q, schritte=C.SCHRITTE, eta=C.ETA, spur=True)
    return pfad


def erster_schritt_ueber(pfad: list, schwelle: float) -> int | None:
    return next((t for t, (_, _, v) in enumerate(pfad) if v >= schwelle), None)


def linien(p: float, q: float, punkte: int = 401) -> dict:
    """Was passiert, wenn man vom Punkt (p, q) um d weggeht: nur Wache 1, nur Wache 2, beide gegenläufig (p + d, q − d).
    Jede Linie ist (d, Wert); d läuft über alle Werte, bei denen die Anteile zwischen 0 und 1 bleiben.
    Bei (0, 0) und (1, 1) entfällt die dritte Linie."""
    c = A.koeffizienten(spiel())
    d = np.linspace(-1, 1, 2 * punkte - 1)
    gebiete = {"nur Wache 1": (p + d, np.full_like(d, q)), "nur Wache 2": (np.full_like(d, p), q + d)}
    if not steckt_fest(p, q):
        gebiete["beide gegenläufig"] = (p + d, q - d)
    ergebnis = {}
    for name, (x, y) in gebiete.items():
        ok = (x > -1e-9) & (x < 1 + 1e-9) & (y > -1e-9) & (y < 1 + 1e-9)
        ergebnis[name] = (d[ok], A.wert(c, np.clip(x[ok], 0, 1), np.clip(y[ok], 0, 1)))
    return ergebnis


def verdict_start(p0: float, q0: float) -> tuple[str, str]:
    s = analyse(p0, q0)
    e1, e2 = s.erreicht(s.ende1), s.erreicht(s.ende2)
    bestens = prozent(s.hoechst)
    if e1 and e2:
        return "success", f"**In beiden Reihenfolgen erreicht:** Egal wer anfängt, das Nachbessern kommt auf den höchsten Wert von {bestens}."
    if e1 or e2:
        gut, schlecht = ("Wache 1", "Wache 2") if e1 else ("Wache 2", "Wache 1")
        wert_schlecht = s.ende2[2] if e1 else s.ende1[2]
        return "info", (f"**Nur in einer Reihenfolge erreicht:** Fängt {gut} an, werden {bestens} erreicht, fängt {schlecht} an, nur {prozent(wert_schlecht)}.")
    return "warning", (f"**In beiden Reihenfolgen unter dem höchsten Wert:** Das Nachbessern bleibt bei {prozent(s.ende1[2])} bzw. {prozent(s.ende2[2])} stehen, "
                       f"möglich wären {bestens}. Keine Wache kann allein etwas verbessern.")


# --- vorgerechnete Tabellen -----------------------------------------------------------------------------------------------------------------


def lade_gross(datei: Path = DATEN / "gross.csv") -> list[dict]:
    ganz = ("wachen", "tueren", "gegnerzuege", "instanz")
    with open(datei, encoding="utf-8", newline="") as f:
        return [{k: (int(v) if k in ganz else float(v)) for k, v in zeile.items()} for zeile in csv.DictReader(f, delimiter=";")]


def lade_zwei_tueren(datei: Path = DATEN / "zwei_tueren.csv") -> list[dict]:
    with open(datei, encoding="utf-8", newline="") as f:
        return [{k: (int(v) if k in ("gegnerzuege", "instanz") else float(v)) for k, v in zeile.items()} for zeile in csv.DictReader(f, delimiter=";")]


GROSS_KLASSEN = ((2, 3, 3), (2, 4, 4), (2, 5, 5), (3, 2, 4))


def gross_tabelle(zeilen: list[dict]) -> list[dict]:
    """Je Klasse: Anteil der Starts am höchsten Wert (Mittel über die Spiele), Spiele ohne Treffer und Spiele, bei denen die Reihenfolge ≥ 0,2 ausmacht."""
    tabelle = []
    for klasse in GROSS_KLASSEN:
        g = [z for z in zeilen if (z["wachen"], z["tueren"], z["gegnerzuege"]) == klasse]
        tabelle.append({
            "wachen": klasse[0], "tueren": klasse[1], "gegnerzuege": klasse[2], "spiele": len(g),
            "nachbessern": sum(z["nach_mittel"] for z in g) / len(g),
            "zugleich": sum(z["gradient"] for z in g) / len(g),
            "slsqp": sum(z["slsqp"] for z in g) / len(g),
            "ohne_treffer_nach": sum(z["nach_max"] == 0 for z in g),
            "ohne_treffer_zugleich": sum(z["gradient"] == 0 for z in g),
            "ohne_treffer_slsqp": sum(z["slsqp"] == 0 for z in g),
            "reihenfolge": sum(z["nach_max"] - z["nach_min"] >= 0.2 - 1e-9 for z in g),
        })
    return tabelle
