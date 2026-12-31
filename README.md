# Jede würfelt für sich – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-ohne-gemeinsames-los-demo.streamlit.app/)**

Zwei Wachen, zwei Türen, ein Gegner, und **kein gemeinsames Los**: Jede Wache würfelt für sich. Gewonnen ist, wenn beide an seiner Tür stehen. Findet man den besten Plan, indem **eine Wache nach der
anderen nachbessert**? Teil der Konzepte-Demos für die Website „Sebastian Hanisch – Operations Research und Machine Learning“, Reihe „Team gegen Gegner“.

## Warum dieses Problem

„Jeder verbessert seinen Teil, bis nichts mehr geht“ ist der naheliegende Weg, einen gemeinsamen Plan zu finden. Er kann an einem Plan enden, den keine Wache allein verbessern kann, obwohl beide zusammen mehr
erreichen.

**Kernbotschaft:** Nein, nicht sicher. Beim Beispiel „zwei Türen, beide müssen hin“ kann man an einem Plan enden, den keine Wache allein verbessern kann, obwohl beide zusammen mehr erreichen: zum Beispiel
9,0 % statt 25,0 %.

**Voraussetzungen:** zwei Wachen, jede mit eigenem Würfel; der Gegner kennt, wie oft jede welche Tür nimmt, nicht den einzelnen Wurf; „nachbessern“ heißt: eine Wache nimmt den für sie besten Anteil, während
der der anderen fest bleibt, und ändert nur bei echter Verbesserung. Welche Wache beginnt, ändert bei manchen Starts das Ende; die App zeigt beide Reihenfolgen. „Beide zugleich“ heißt: kleine Schritte, die
immer kleiner werden.

## Modell

- Plan: (p, q), die Anteile, mit denen Wache 1 und Wache 2 an Tür 1 gehen.
- Tür 1 gewinnt mit p·q, Tür 2 mit (1−p)(1−q). Der Plan ist das Kleinere der beiden wert.
- Höchster Wert ohne Los: 25,0 % (beide mit 50 %). Mit gemeinsamem Los wären es 50,0 % (Demo „Zwei Wachen“).

## Methodik

- **Höchster Wert:** Alle Stellen, an denen das Höchste liegen kann (Ecken, Randschnitte, innere Punkte mit drei gleich schlechten Gegnerzügen oder mit zwei, deren Steigungen parallel liegen), werden aufgezählt; kein Löser. Geprüft gegen ein Raster und
  gegen ein Schrankenverfahren (`tests/test_oracle_ohne_gemeinsames_los.py`).
- **Nachbessern:** abwechselnd, beide Reihenfolgen; nur bei echter Verbesserung (Schwelle 10⁻¹²), dann der dem alten nächste beste Anteil.
- **Beide zugleich:** Schritt t mit Länge 0,5/√(t+1) mal Richtung/2, höchstens 2000 Schritte. Sind beide Türen gleich schlecht, gilt die Richtung, die beide verbessert.

## Befunde

**Nachbessern im Beispiel** (p und q in Prozent: Anteil an Tür 1; hinter jedem Endpunkt sein Wert):

| Start (Wache 1 / Wache 2) | Wert am Start | Ende, Wache 1 zuerst | Ende, Wache 2 zuerst |
|---|---|---|---|
| 90 % / 90 % | 1,0 % | 10 % / 90 % (9,0 %) | 90 % / 10 % (9,0 %) |
| 90 % / 50 % | 5,0 % | 50 % / 50 % (25,0 %) | 90 % / 10 % (9,0 %) |
| 90 % / 10 % | 9,0 % | 90 % / 10 % (9,0 %) | 90 % / 10 % (9,0 %) |
| 70 % / 30 % | 21,0 % | 70 % / 30 % (21,0 %) | 70 % / 30 % (21,0 %) |
| 20 % / 60 % | 12,0 % | 40 % / 60 % (24,0 %) | 20 % / 80 % (16,0 %) |
| 100 % / 100 % | 0,0 % | 100 % / 100 % (0,0 %) | 100 % / 100 % (0,0 %) |
| 30 % / 100 % | 0,0 % | 30 % / 70 % (21,0 %) | 30 % / 70 % (21,0 %) |

Von 101 × 101 Starts enden höchstens 0,1 Prozentpunkte unter dem höchsten Wert: mit Wache 1 zuerst 721 (7,1 %), mit Wache 2 zuerst 721, in beiden Reihenfolgen 77, in keiner 8836. Je Lauf ändert sich höchstens
eine Wache einmal.

**Haltepunkte** sind alle Pläne mit p + q = 100 % (Wert p·(1−p)) und die beiden Ecken (beide immer an Tür 1 oder immer an Tür 2, Wert 0). Von den Haltepunkten auf der Linie führt das gemeinsame Weggehen (eine hinauf, die
andere hinunter) zur Mitte.

**Beide zugleich** kommt von 439 der 441 Rasterstarts (21 × 21) unterwegs auf 0,1 Prozentpunkte an den höchsten Wert heran; die zwei Ausnahmen sind die beiden Ecken. Der letzte Schritt pendelt dabei oft knapp neben dem Grat. Vom Haltepunkt 10 % / 90 % läuft der Weg gerade zur Mitte, der
Wert sinkt nie; mit Schrittweite 0,5 ist er nach 31 Schritten auf 0,1 Prozentpunkte am höchsten Wert, mit Schrittweite 0,2 erst nach 176. Mit Schrittweite 0,05 reichen 2000 Schritte nicht (24,8 %).

**Größere Spiele** (Gewinnchancen zufällig gleichverteilt, je Spiel 20 Zufallsstarts; Anteil der Starts, bei denen der beste unterwegs gesehene Plan eines Verfahrens höchstens 0,1 Prozentpunkte unter dem höchsten Wert liegt; vorgerechnet):

| Wachen, Türen, Züge des Gegners | Spiele | eine nach der anderen | Gradient (beide zugleich) | SLSQP | Spiele ohne Treffer: nachbessern / Gradient / SLSQP | Spiele, bei denen die Reihenfolge den Anteil erfolgreicher Starts um 20 Prozentpunkte oder mehr verschiebt |
|---|---|---|---|---|---|---|
| 2, 3, 3 | 50 | 41 % | 76 % | 77 % | 2 / 0 / 0 | 20 |
| 2, 4, 4 | 50 | 18 % | 61 % | 62 % | 5 / 0 / 0 | 17 |
| 2, 5, 5 | 30 | 8 % | 53 % | 54 % | 9 / 0 / 0 | 4 |
| 3, 2, 4 | 50 | 28 % | 64 % | 66 % | 2 / 1 / 1 | 34 |

„Ohne Treffer beim Nachbessern“ heißt: in keiner Reihenfolge. Anders als im Beispiel kommt beim Nachbessern die beste Antwort hier aus einem linearen Programm; der Gradient macht 4000 Schritte und nimmt bei gleich schlechten Gegnerzügen den ersten.

**Zwei Türen, andere Gewinnchancen** (je 200 Zufallsspiele, 49 Starts; Anteil der Starts am höchsten Wert, bei „beide zugleich“ zählt der beste unterwegs gesehene Plan):

| Züge des Gegners | Wache 1 zuerst | Wache 2 zuerst | beide zugleich | Spiele, in denen „beide zugleich“ von einem Teil der Starts aus nicht oben ankommt |
|---|---|---|---|---|
| 2 | 70 % | 71 % | 83 % | 110 |
| 3 | 55 % | 52 % | 84 % | 93 |
| 4 | 50 % | 51 % | 85 % | 92 |

## Ehrliche Grenzen

- „Keine Wache allein kann verbessern“ heißt nicht „bester Plan“.
- Die Aussagen über Verfahren gelten für die beschriebenen Fassungen (nur bei echter Verbesserung; schrumpfende Schritte; Gleichstandsregel; Schrittzahl).
- „Beide zugleich“ ist kein sicheres Verfahren: im Beispiel bleibt es an den beiden Ecken stehen, und bei anderen Gewinnchancen gibt es niedrigere Gipfel. Bei 2 bis 4 Gegnerzügen erreicht es bei 92 bis 110 von je 200
  Zufallsspielen von einem Teil der Starts auch unterwegs den höchsten Wert nicht; Ursache sind teils niedrigere Gipfel, teils die schrumpfenden Schritte.
- Die Zufallsspiele sind erfunden; die Anteile gelten für gleichverteilte Gewinnchancen und diese Größen.
- Dass gemeinsame Schritte im Beispiel durchkommen, ist an 441 Starts gemessen. Der Logarithmus des Werts ist dort konkav, es gibt also keine zweite Höchststelle mit positivem Wert (eigene Überlegung).
- Dass Nachbessern stecken bleiben kann, ist bekannt.

## Literatur

- N. Basilico, A. Celli, G. De Nittis, N. Gatti: *Team-maxmin equilibrium: efficiency bounds and algorithms*, AAAI 2017, arXiv 1611.06134 (in Teilen gelesen). Sie zeigen das am selben Spiel: Starten beide fest an
  derselben Tür, bleibt ihr Verfahren (es verbessert je Schritt eine Wache) bei 0 statt 0,25.
- B. von Stengel, D. Koller: *Team-maxmin equilibria*, Games and Economic Behavior 21, 1997 (Volltext gelesen). Ein Plan, den keine Wache allein verbessern kann, muss nicht Teil eines Gleichgewichts sein.
- K. A. Hansen, T. D. Hansen, P. B. Miltersen, T. B. Sørensen: *Approximability and parameterized complexity of minmax values*, 2008 (in Teilen gelesen): Den Wert ohne Los bei zwei Teammitgliedern mit je n
  Zügen und Ausgang 0 oder 1 auf 1/n^ε genau zu nähern ist NP-schwer; für jede feste Genauigkeit gibt es ein quasipolynomielles Verfahren.

## Tests

`tests/test_claims.py` und `tests/test_presets.py` rechnen die Zahlen dieser README, der Hilfetexte und der App nach (die Tabellen der größeren Spiele aus den Dateien, mit Stichproben neu in `test_oracle_tabellen.py`). Dazu: Handrechnung
(`test_algorithm.py`), ein zweiter Rechenweg (`test_oracle_ohne_gemeinsames_los.py`), Verdikte, Randfälle, Presets, AppTest, Layout, Footer, Laufzeit-Importe und `modul_frisch`. Zusammen 111 Tests.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `ogl_algorithm.py` | höchster Wert (Aufzählung), Nachbessern, gemeinsame Schritte |
| `ogl_evaluation.py` | Kennzahlen, Linien, Tabellen, Verdikt |
| `ogl_constants.py`, `ogl_presets.py`, `ogl_layout.py` | Reglerwerte und Presets, Permalink, fester Kopf |
| `ogl_visualization.py`, `ogl_pdf_export.py` | Abbildungen, PDF |
| `ogl_rng.py` | eigener Zufallsgenerator (SplitMix64) |
| `data/gross.csv`, `data/zwei_tueren.csv` | vorgerechnete Zufallsspiele |
| `tools/messung.py`, `tools/schranke.py` | Erzeugung der Tabellen, Schrankenverfahren |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `requirements.txt`, `requirements-dev.txt` | Laufzeit- und Testbibliotheken |
| `.streamlit/config.toml`, `.github/workflows/tests.yml`, `.gitignore` | Einstellungen und CI |

## Bewusst nicht umgesetzt

- Keine live gerechneten Zufallsspiele in der App, nur die vorgerechnete Tabelle unter „Bei größeren Spielen“; was ein gemeinsames Los an Zufallsspielen bringt, steht in der Demo „Zwei Wachen“.
- Kein Lernen im wiederholten Spiel.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Team gegen Gegner: das gemeinsame Los](https://sebastianhanisch.net/konzepte-team-gegen-gegner.html).
