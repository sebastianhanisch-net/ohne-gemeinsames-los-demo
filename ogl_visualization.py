"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), Beschriftungen mit Dezimalkomma, Legende außerhalb der Daten."""

import numpy as np
import plotly.graph_objects as go

import ogl_algorithm as A
import ogl_constants as C
from ogl_evaluation import Start, spiel

_ANTEIL_ACHSE = dict(range=[-0.04, 1.04], tickvals=[0, 0.25, 0.5, 0.75, 1], ticktext=["0 %", "25 %", "50 %", "75 %", "100 %"], fixedrange=True,
                     showgrid=False, zeroline=False)


def _weg(punkte, name, farbe, dash, breite=3):
    x, y = [p for p, _ in punkte], [q for _, q in punkte]
    return go.Scatter(x=x, y=y, mode="lines+markers", name=name, line=dict(color=farbe, width=breite, dash=dash),
                      marker=dict(size=7, color=farbe), hovertemplate="Wache 1: %{x:.0%}, Wache 2: %{y:.0%}<extra>" + name + "</extra>")


def figur_karte(s: Start, gemeinsam: list | None = None) -> go.Figure:
    """Karte des Werts über (Anteil Wache 1, Anteil Wache 2) an Tür 1, mit den Wegen beider Reihenfolgen und auf Wunsch dem gemeinsamen Weg."""
    g = np.linspace(0, 1, C.KARTE_PUNKTE)
    werte = A.wert(A.koeffizienten(spiel()), g[None, :], g[:, None])      # Zeile: q, Spalte: p
    fig = go.Figure()
    fig.add_trace(go.Heatmap(x=g, y=g, z=100 * werte, zmin=0, zmax=25, colorscale="Viridis", colorbar=dict(title=dict(text="Wert in %", side="top"), thickness=14, len=0.8),
                             hovertemplate="Wache 1: %{x:.0%}, Wache 2: %{y:.0%}<br>Wert %{z:.1f} %<extra></extra>"))
    fig.add_trace(_weg([(p, q) for p, q, _, _ in s.lauf1], "Wache 1 zuerst", C.FARBE_W1, "solid", 4))
    fig.add_trace(_weg([(p, q) for p, q, _, _ in s.lauf2], "Wache 2 zuerst", C.FARBE_W2, "dash", 4))
    if gemeinsam:
        fig.add_trace(_weg([(p, q) for p, q, _ in gemeinsam[::20] + gemeinsam[-1:]], "beide zugleich", "#ffffff", "dot", 3))
    fig.add_trace(go.Scatter(x=[s.p0], y=[s.q0], mode="markers", name="Start", marker=dict(size=14, color=C.FARBE_START, line=dict(width=3, color="#111827")),
                             hovertemplate="Start: Wache 1 %{x:.0%}, Wache 2 %{y:.0%}<extra></extra>"))
    enden = {(round(s.ende1[0], 9), round(s.ende1[1], 9)), (round(s.ende2[0], 9), round(s.ende2[1], 9))}
    fig.add_trace(go.Scatter(x=[p for p, _ in enden], y=[q for _, q in enden], mode="markers", name="Endpunkte",
                             marker=dict(size=13, symbol="x", color="#ffffff", line=dict(width=1, color="#111827")),
                             hovertemplate="Endpunkt: Wache 1 %{x:.0%}, Wache 2 %{y:.0%}<extra></extra>"))
    fig.update_layout(height=480, margin=dict(l=10, r=10, t=60, b=45), plot_bgcolor="rgba(0,0,0,0)", separators=",.",
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                      xaxis=dict(title="Wache 1: Anteil an Tür 1", **_ANTEIL_ACHSE), yaxis=dict(title="Wache 2: Anteil an Tür 1", **_ANTEIL_ACHSE))
    return fig


def figur_linien(linien: dict) -> go.Figure:
    """Wert beim Weggehen vom Endpunkt um d (Prozentpunkte): nur Wache 1, nur Wache 2, beide gegenläufig."""
    stil = {"nur Wache 1": (C.FARBE_W1, "solid"), "nur Wache 2": (C.FARBE_W2, "dash"), "beide gegenläufig": ("#2F6B65", "dot")}
    fig = go.Figure()
    for name, (d, werte) in linien.items():
        farbe, dash = stil[name]
        fig.add_trace(go.Scatter(x=100 * d, y=100 * werte, mode="lines", name=name, line=dict(color=farbe, width=3, dash=dash),
                                 hovertemplate="%{x:.0f} Punkte: %{y:.1f} %<extra>" + name + "</extra>"))
    fig.add_vline(x=0, line=dict(color="rgba(128,128,128,0.8)", width=1.5, dash="dash"))
    fig.update_layout(height=320, margin=dict(l=10, r=10, t=40, b=45), plot_bgcolor="rgba(0,0,0,0)", separators=",.",
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                      xaxis=dict(title="Weggehen vom Endpunkt (Prozentpunkte)", range=[-100, 100], dtick=25, fixedrange=True),
                      yaxis=dict(title="Wert in %", range=[-1, 27], dtick=5, fixedrange=True))
    return fig
