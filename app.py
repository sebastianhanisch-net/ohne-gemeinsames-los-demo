"""Jede würfelt für sich - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Zwei Wachen ohne gemeinsames Los: Findet man den besten Plan, indem eine Wache nach der anderen nachbessert? Alles zum Beispiel wird live gerechnet
(kein Löser); die Tabelle der größeren Spiele ist vorgerechnet (data/gross.csv, Neuberechnung: tools/messung.py).

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")       # ein BLAS-Thread vor dem ersten numpy-Import: weniger Rundungsunterschiede
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import ogl_constants as C
import ogl_evaluation as ev
from ogl_layout import dunkles_design, kopf_css
from ogl_pdf_export import bericht
from ogl_presets import (
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)
from ogl_visualization import figur_karte, figur_linien

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Jede würfelt für sich – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _gross():
    return ev.gross_tabelle(ev.lade_gross())


@st.cache_data(show_spinner=False, max_entries=60)
def _weg(p, q):
    return ev.gemeinsamer_weg(p, q)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in ogl_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🎲 Jede würfelt für sich")
st.markdown(
    """
Zwei Wachen, zwei Türen, ein Gegner, und **kein gemeinsames Los**: Jede Wache würfelt für sich. Der Gegner kennt, wie oft jede welche Tür nimmt, nicht den einzelnen Wurf.
Gewonnen ist, wenn **beide** an seiner Tür stehen. Findet man den besten Plan, indem **eine Wache nach der anderen** nachbessert?

Weiter unten: **Warum kommt keine allein weg?**, **Bei größeren Spielen**, **Wo die Annahmen enden** und die **Mathematische Formulierung**.
"""
)

with st.expander("So bessert eine Wache nach", expanded=True):
    st.markdown(
        """
1. Ein **Plan** besteht aus zwei Zahlen: wie oft Wache 1 und wie oft Wache 2 an **Tür 1** geht (sonst an Tür 2). Tür 1 gewinnt, wenn beide dort sind, Tür 2 ebenso;
   der Plan ist so viel wert wie die **schlechtere** der beiden Türen.
2. **Nachbessern:** Eine Wache ändert ihren Anteil, während der der anderen fest bleibt, und nimmt den für sie besten. Sie ändert nur, wenn es wirklich besser wird.
3. Dann die andere, und so weiter, bis keine mehr allein etwas verbessern kann.
4. **Beide zugleich:** beide machen gemeinsam kleine Schritte in Richtung der schlechteren Tür, und die Schritte werden immer kleiner.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Start: Anteil an Tür 1**")
    p_prozent = st.slider("Wache 1", 0, 100, step=C.ANTEIL_SCHRITT, format="%d %%", key="p_wahl", help="Wie oft Wache 1 beim Start an Tür 1 geht; sonst geht sie an Tür 2.")
    q_prozent = st.slider("Wache 2", 0, 100, step=C.ANTEIL_SCHRITT, format="%d %%", key="q_wahl", help="Dasselbe für Wache 2.")

p0, q0 = p_prozent / 100, q_prozent / 100
sync_query_params({"p_wahl": int(p_prozent), "q_wahl": int(q_prozent)})
s = ev.analyse(p0, q0)
verdikt = ev.verdict_start(p0, q0)
ende = s.schlechterer_endpunkt
ende_p, ende_q = ende[0], ende[1]

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
st.markdown("Die Zahlen sind der Anteil der Fälle, in denen das Team gewinnt, wenn der Gegner am besten wählt.")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Am Start", ev.prozent(s.wert0))
m2.metric("Wache 1 zuerst", ev.prozent(s.ende1[2]), help="Ergebnis, wenn Wache 1 beginnt und beide abwechselnd nachbessern, bis keine mehr allein weiterkommt.")
m3.metric("Wache 2 zuerst", ev.prozent(s.ende2[2]), help="Ergebnis, wenn Wache 2 beginnt.")
m4.metric("Bestwert ohne Los", ev.prozent(s.hoechst), help="Durch Aufzählen aller Stellen bestimmt, an denen das Höchste liegen kann.")
st.caption(f"Mit gemeinsamem Los wären es {ev.prozent(0.5)}: [Zwei Wachen](https://sebastianhanisch-zwei-wachen-demo.streamlit.app).")

karte, erklaerung = st.container(), st.container()
with erklaerung:
    st.markdown(
        "Die Farbe zeigt, wie viel ein Plan wert ist. Der **Grat** läuft von links oben nach rechts unten, die höchste Stelle liegt in seiner Mitte.\n\n"
        "Eine Wache allein kann nur **waagrecht** (Wache 1) oder **senkrecht** (Wache 2) gehen. Vom Grat führt beides bergab; nur ganz an seinen Enden bleibt es flach."
    )
    zugleich = st.toggle("Jetzt beide zugleich", key="zugleich", help="Vom schlechteren der beiden Endpunkte aus machen beide Wachen gemeinsam kleine Schritte.")
    weg = None
    if zugleich:
        if ev.steckt_fest(ende_p, ende_q):
            st.info("Hier ist die Steigung null: Die gemeinsamen Schritte bleiben stehen, obwohl nebenan höhere Werte liegen.")
        elif ev.schon_hoechst(ende_p, ende_q):
            st.info("Der Endpunkt ist schon die höchste Stelle; es gibt nichts zu verbessern.")
        else:
            weg = _weg(ende_p, ende_q)
            schritt = ev.erster_schritt_ueber(weg, s.hoechst - C.TOLERANZ)
            st.success(f"Vom Endpunkt {ev.plan_text(ende_p, ende_q)} ({ev.prozent(ende[2])}) aus gehen beide gleichzeitig. Nach {schritt} Schritten ist der Wert "
                       f"höchstens {ev.komma(100 * C.TOLERANZ, 1)} Prozentpunkte unter {ev.prozent(s.hoechst)}.")
with karte:
    st.plotly_chart(figur_karte(s, weg), width="stretch", key="bild_karte")
    st.caption(f"Start {ev.plan_text(p0, q0)} (Wache 1 / Wache 2 an Tür 1). Endpunkte: Wache 1 zuerst {ev.plan_text(s.ende1[0], s.ende1[1])}, "
               f"Wache 2 zuerst {ev.plan_text(s.ende2[0], s.ende2[1])}.")
pdf_bereich = st.container()

getattr(st, verdikt[0])(verdikt[1])

with st.expander("Warum kommt keine allein weg?"):
    st.plotly_chart(figur_linien(ev.linien(ende_p, ende_q)), width="stretch", key="bild_linien")
    text = f"Was passiert, wenn man vom Endpunkt {ev.plan_text(ende_p, ende_q)} (dem schlechteren der beiden) weggeht? Waagrecht steht, wie weit sich die Anteile ändern. "
    if ev.schon_hoechst(ende_p, ende_q):
        text += "Der Endpunkt ist die höchste Stelle: alle drei Wege führen bergab."
    elif ev.steckt_fest(ende_p, ende_q):
        text += ("Allein kommt keine Wache weg: Geht eine weg, bleibt der Wert, weil die andere nie an die andere Tür geht. An dieser Ecke entfällt die dritte Linie "
                 "(gegenläufig ist von hier aus nicht möglich).")
    else:
        text += ("**Nur Wache 1** und **nur Wache 2** haben ihren höchsten Punkt genau am Endpunkt: Wer allein weggeht, verliert oder bleibt gleich. Bei **beide gegenläufig** "
                 f"steigt die Linie bis {ev.prozent(s.hoechst)}.")
    st.markdown(text)

with st.expander("Bei größeren Spielen"):
    st.markdown("Größere Spiele (mehr Türen oder drei Wachen) haben hier zufällige Gewinnchancen; je Spiel werden 20 zufällige Starts probiert. "
                "Gezählt wird, bei wie vielen Starts ein Verfahren den höchsten Wert erreicht (auf 0,1 Prozentpunkte). Als Ergebnis gilt der beste Plan, den es unterwegs gesehen hat; "
                "bei „beide zugleich“ liegt der letzte Schritt öfter daneben. Die Tabelle ist **vorgerechnet**.")
    zeilen = "\n".join(f"| {t['wachen']} | {t['tueren']} | {t['gegnerzuege']} | {t['spiele']} | {ev.prozent(t['nachbessern'], 0)} | {ev.prozent(t['zugleich'], 0)} | {t['reihenfolge']} |"
                       for t in _gross())
    st.markdown("| Wachen | Türen je Wache | Züge des Gegners | Spiele | eine nach der anderen | beide zugleich | Spiele, bei denen die Reihenfolge den Anteil erfolgreicher Starts um 20 Prozentpunkte oder mehr verschiebt |\n"
                "|---|---|---|---|---|---|---|\n" + zeilen)
    st.caption("„Eine nach der anderen“ ist über alle Reihenfolgen der Wachen gemittelt; die beste Antwort kommt hier aus einem linearen Programm. „Beide zugleich“ macht hier 4000 Schritte "
               "und nimmt bei zwei gleich schlechten Gegnerzügen den ersten; die Gleichstandsregel aus dem Beispiel ist nicht eingebaut.")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was das bedeutet |
|---|---|
| **„Keine Wache allein kann verbessern“** | heißt nicht „bester Plan“: genau das zeigt das Beispiel. |
| **Die Verfahren in der beschriebenen Fassung** | Nur bei echter Verbesserung ändern; schrumpfende Schritte; die Regel bei Gleichstand; eine feste Schrittzahl. Andere Fassungen können anders enden. |
| **Beide zugleich** | ist kein sicheres Verfahren: Im Beispiel bleibt es an zwei Ecken stehen (beide immer an Tür 1 oder immer an Tür 2), und bei anderen Gewinnchancen gibt es zweite, niedrigere Gipfel. |
| **Zwei Wachen, zwei Türen, beide müssen hin** | Mit anderen Gewinnchancen oder mehr Türen sind die Zahlen andere. Die größeren Spiele sind erfunden; ihre Anteile gelten für diese Erzeugung und diese Größen. |

Verwandt: Was ein gemeinsames Los bringt, zeigt [Zwei Wachen](https://sebastianhanisch-zwei-wachen-demo.streamlit.app). Wie **ein** Spieler gegen einen Gegner mischt, zeigt
[Nullsummenspiele](https://sebastianhanisch-nullsummenspiel-demo.streamlit.app); wie getrennt lernende Partner ohne Gegner in schlechten Lösungen hängen, zeigt
[Die Summe als Ausweg](https://sebastianhanisch-wertzerlegung-demo.streamlit.app).
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind die Gewinnchancen $u(a_1, a_2, b)$ für die Türen der beiden Wachen und den Zug des Gegners. Gesucht sind die Anteile $p$ und $q$, mit denen die Wachen an Tür 1 gehen,
so dass der schlechteste Fall so gut wie möglich ist.

| Symbol | Bedeutung |
|---|---|
| $p, q$ | Anteil, mit dem Wache 1 bzw. Wache 2 an Tür 1 geht (Werte zwischen 0 und 1) |
| $b$ | Zug des Gegners (im Beispiel: Tür 1 oder Tür 2) |
| $f_b(p, q)$ | Gewinnwahrscheinlichkeit, wenn der Gegner $b$ wählt |
| $v$ | Wert des Plans: das Kleinste aller $f_b$ |

**Programm.** $\max_{p, q, v} v$ unter $v \le f_b(p, q)$ für alle $b$, mit $f_b(p, q) = c_{0b} + c_{1b}\,p + c_{2b}\,q + c_{3b}\,pq$. Im Beispiel ist $f_1 = pq$ und $f_2 = (1-p)(1-q)$.
Durch das Produkt $pq$ ist es nicht konvex.

**Höchster Wert (exakt).** Das Höchste liegt an einer Ecke, an einem Randschnitt zweier $f_b$ oder an einem inneren Punkt, an dem drei $f_b$ gleich sind oder an dem zwei gleich sind und ihre
Steigungen parallel liegen. Diese Punkte werden aufgezählt und ausgewertet; ein Löser ist nicht nötig.

**Nachbessern.** Bei festem $q$ ist jedes $f_b$ in $p$ eine Gerade: Die beste Antwort ist das Höchste der unteren Hülle. Gibt es mehrere beste Anteile, gilt der dem alten nächste.

**Beide zugleich.** Schritt $t$: $(p, q) \leftarrow (p, q) + \tfrac{\eta}{\sqrt{t+1}} \cdot \tfrac12\, g$, auf $[0,1]^2$ begrenzt, mit $\eta = 0{,}5$. Ist genau eine $f_b$ die kleinste, ist $g$ ihre Steigung;
sind zwei auf $10^{-12}$ gleich, ist $g$ der kürzeste Vektor auf der Strecke zwischen beiden Steigungen. Damit hängt der Weg nicht an der Nummer der Wache. Neben dem Grat kann dagegen schon die letzte Nachkommastelle den Zickzack verschieben; vom Haltepunkt aus läuft der Weg gerade.

**Ein Haltepunkt muss kein Gleichgewicht sein.** Am Punkt $(p, q) = (0{,}1;\ 0{,}9)$ müsste der Gegner, damit Wache 1 nichts gewinnen kann, Tür 1 mit $0{,}1$ nehmen, für Wache 2 aber mit $0{,}9$. Beides
zugleich geht nicht. B. von Stengel und D. Koller (1997) zeigen: Ein Plan, den keine Wache allein verbessern kann, muss nicht Teil eines Gleichgewichts sein. Dort heißt das Team ohne Los
ein Spieler mit Gedächtnislücke.

**Ein zweiter Gipfel?** Im Beispiel nicht: $\log \min(f_1, f_2) = \min\big(\log p + \log q,\ \log(1-p) + \log(1-q)\big)$ ist konkav (eigene Überlegung), es gibt also keine zweite Höchststelle
mit positivem Wert. Bei anderen Gewinnchancen gibt es sie.

**Allgemeine Verfahren.** SLSQP (ein allgemeines Verfahren für Optimierung mit Nebenbedingungen) trifft in den größeren Spielen ähnlich oft wie der gemeinsame Schritt. Auch hier zählt der beste unterwegs gesehene Plan (Anteile der Starts in Prozent,
in der Reihenfolge der Tabelle oben): """ + ", ".join(ev.prozent(t["slsqp"], 0) for t in _gross()) + r""".

**Literatur.** N. Basilico, A. Celli, G. De Nittis, N. Gatti: *Team-maxmin equilibrium: efficiency bounds and algorithms*, AAAI 2017 (arXiv 1611.06134) zeigen das am selben Spiel: Starten beide fest an
derselben Tür, bleibt ihr Verfahren (es verbessert je Schritt eine Wache) bei 0 statt 0,25. B. von Stengel, D. Koller: *Team-maxmin equilibria*, Games and Economic Behavior 21, 1997.
K. A. Hansen, T. D. Hansen, P. B. Miltersen, T. B. Sørensen: *Approximability and parameterized complexity of minmax values*, 2008: Den Wert ohne Los bei zwei Teammitgliedern mit je $n$ Zügen
und Ausgang 0 oder 1 auf $1/n^\varepsilon$ genau zu nähern ist NP-schwer; für jede feste Genauigkeit gibt es ein quasipolynomielles Verfahren.
        """
    )

with pdf_bereich:
    zeilen_pdf = [("Start (Wache 1 / Wache 2 an Tür 1)", ev.plan_text(p0, q0)), ("Wert am Start", ev.prozent(s.wert0)),
                  ("Wache 1 bessert zuerst", f"{ev.plan_text(s.ende1[0], s.ende1[1])}: {ev.prozent(s.ende1[2])}"),
                  ("Wache 2 bessert zuerst", f"{ev.plan_text(s.ende2[0], s.ende2[1])}: {ev.prozent(s.ende2[2])}"),
                  ("Höchster Wert ohne Los", ev.prozent(s.hoechst))]
    stand = (p_prozent, q_prozent)
    if st.button("📄 PDF erstellen", key="pdf_knopf"):
        st.session_state["pdf"] = (bericht("Jede würfelt für sich", zeilen_pdf, [verdikt[1]]), stand)
    if st.session_state.get("pdf", (None, None))[1] == stand:
        st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="ohne-gemeinsames-los.pdf", mime="application/pdf", key="pdf_laden")

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Team gegen Gegner: das gemeinsame Los](https://sebastianhanisch.net/konzepte-team-gegen-gegner.html)."
)
