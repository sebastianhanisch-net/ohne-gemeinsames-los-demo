"""Kern der Demo (nur numpy): zwei Wachen, zwei Türen, K Züge des Gegners.

U hat die Form (2, 2, K): U[a1, a2, b] = Gewinnwahrscheinlichkeit, wenn Wache 1 Tür a1, Wache 2 Tür a2 und der Gegner b wählt.
p = Anteil, mit dem Wache 1 Tür 1 nimmt, q = dasselbe für Wache 2. f_b(p, q) = c0 + c1 p + c2 q + c3 pq; der Plan (p, q) ist min_b f_b(p, q) wert.

exakt()      höchster Wert ohne Los, durch Aufzählen aller Kandidatenpunkte (kein Löser)
abwechselnd() eine Wache nach der anderen nimmt ihre beste Antwort; sie ändert sich nur bei echter Verbesserung
gradient()   beide Wachen zugleich in kleinen Schritten in Richtung der schlechtesten Tür (projizierter Supergradient);
             Schritt t hat die Länge eta / sqrt(t+1) mal Richtung / 2 (die Schritte schrumpfen).
             Sind zwei Züge gleich schlecht (auf 1e-12), gilt die Richtung, die beide am schnellsten verbessert
             (kürzester Vektor auf der Strecke zwischen beiden Steigungen). Damit hängt der Weg nicht an der
             Nummer der Wache; neben dem Grat kann die letzte Binärstelle den Zickzack trotzdem verschieben."""

import numpy as np

EPS = 1e-12
GLEICH = 1e-12


def koeffizienten(U):
    u00, u01, u10, u11 = U[0, 0], U[0, 1], U[1, 0], U[1, 1]
    return np.stack([u11, u01 - u11, u10 - u11, u00 - u01 - u10 + u11], axis=1)   # (K, 4)


def wert(C, p, q):
    """min_b f_b(p, q); p und q dürfen Felder sein."""
    p = np.asarray(p, dtype=float)[..., None]
    q = np.asarray(q, dtype=float)[..., None]
    return (C[:, 0] + C[:, 1] * p + C[:, 2] * q + C[:, 3] * p * q).min(axis=-1)


def _quad(A, B, C):
    if abs(A) < 1e-14:
        return [] if abs(B) < 1e-14 else [-C / B]
    D = B * B - 4 * A * C
    if D < -1e-14:
        return []
    r = np.sqrt(max(D, 0.0))
    return [(-B + r) / (2 * A), (-B - r) / (2 * A)]


def kandidaten(C):
    """Alle Punkte, an denen das Maximum von min_b f_b liegen kann."""
    K = len(C)
    pts = [(0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 1.0)]
    # Ränder: eine Wache rein, die andere frei -> Schnittpunkte zweier Geraden
    for fest in (0.0, 1.0):
        for a in range(K):
            for b in range(a + 1, K):
                d = C[a] - C[b]
                s, t = d[0] + d[1] * fest, d[2] + d[3] * fest          # p fest: s + t q
                if abs(t) > 1e-14:
                    pts.append((fest, -s / t))
                s, t = d[0] + d[2] * fest, d[1] + d[3] * fest          # q fest: s + t p
                if abs(t) > 1e-14:
                    pts.append((-s / t, fest))
    # Innen, zwei Züge gleich schlecht: f_a = f_b und Gradienten parallel (letzteres ist eine Gerade)
    for a in range(K):
        for b in range(K):
            if a == b:
                continue
            a0, a1, a2, a3 = C[a]
            d0, d1, d2, d3 = C[a] - C[b]
            al, be, ga = a1 * d2 - a2 * d1, a1 * d3 - a3 * d1, a3 * d2 - a2 * d3
            if abs(ga) > 1e-14:
                for p in _quad(-d3 * be, ga * d1 - d2 * be - d3 * al, ga * d0 - d2 * al):
                    pts.append((p, -(al + be * p) / ga))
            elif abs(be) > 1e-14:
                p = -al / be
                nen = d2 + d3 * p
                if abs(nen) > 1e-14:
                    pts.append((p, -(d0 + d1 * p) / nen))
    # Innen, drei Züge gleich schlecht: zwei bilineare Gleichungen
    for a in range(K):
        for b in range(a + 1, K):
            for c in range(b + 1, K):
                d0, d1, d2, d3 = C[a] - C[b]
                e0, e1, e2, e3 = C[a] - C[c]
                for p in _quad(e1 * d3 - e3 * d1, e0 * d3 + e1 * d2 - e2 * d1 - e3 * d0, e0 * d2 - e2 * d0):
                    nen = d2 + d3 * p
                    if abs(nen) > 1e-12:
                        pts.append((p, -(d0 + d1 * p) / nen))
                    else:
                        nen2 = e2 + e3 * p
                        if abs(nen2) > 1e-12:
                            pts.append((p, -(e0 + e1 * p) / nen2))
    P = np.array(pts, dtype=float)
    ok = np.all((P > -1e-9) & (P < 1 + 1e-9), axis=1)
    return np.clip(P[ok], 0.0, 1.0)


def exakt(U):
    """(höchster Wert ohne Los, p, q). Gleichstand: kleinstes p, dann kleinstes q (auf 9 Stellen)."""
    C = koeffizienten(U)
    P = kandidaten(C)
    v = wert(C, P[:, 0], P[:, 1])
    best = float(v.max())
    top = P[v > best - 1e-10]
    i = np.lexsort((np.round(top[:, 1], 9), np.round(top[:, 0], 9)))[0]
    return best, float(top[i, 0]), float(top[i, 1])


def beste_antwort_1d(s, t, alt):
    """max über x in [0,1] von min_b (s_b + t_b x). Behält `alt`, wenn nichts echt besser ist;
    sonst den Maximierer, der `alt` am nächsten liegt."""
    xs = [0.0, 1.0, float(alt)]
    K = len(s)
    for a in range(K):
        for b in range(a + 1, K):
            dt = t[a] - t[b]
            if abs(dt) > 1e-14:
                x = (s[b] - s[a]) / dt
                if 0.0 <= x <= 1.0:
                    xs.append(float(x))
    X = np.array(xs)
    v = (s[None, :] + t[None, :] * X[:, None]).min(axis=1)
    best = v.max()
    if v[2] >= best - EPS:
        return float(alt), float(v[2])
    opt = X[v >= best - EPS]
    x = float(opt[np.argmin(np.abs(opt - alt))])
    return x, float(best)


def abwechselnd(U, p, q, runden=100, erste=1):
    """Verlauf [(p, q, Wert, wer)]; endet, wenn keine Wache allein echt verbessern kann. `erste` = Wache, die beginnt."""
    C = koeffizienten(U)
    verlauf = [(p, q, float(wert(C, p, q)), 0)]
    for _ in range(runden):
        geaendert = False
        for wer in (erste, 3 - erste):
            if wer == 1:
                p2, _ = beste_antwort_1d(C[:, 0] + C[:, 2] * q, C[:, 1] + C[:, 3] * q, p)
                neu = abs(p2 - p) > 1e-12
                p = p2 if neu else p
            else:
                q2, _ = beste_antwort_1d(C[:, 0] + C[:, 1] * p, C[:, 2] + C[:, 3] * p, q)
                neu = abs(q2 - q) > 1e-12
                q = q2 if neu else q
            if neu:
                geaendert = True
                verlauf.append((p, q, float(wert(C, p, q)), wer))
        if not geaendert:
            break
    return verlauf


def gradient(C, p, q, schritte=2000, eta=0.5, spur=False):
    """Beide zugleich; p und q dürfen Felder von Startpunkten sein. Rückgabe: bester Punkt, bester Wert (und Spur)."""
    p = np.atleast_1d(np.asarray(p, dtype=float)).copy()
    q = np.atleast_1d(np.asarray(q, dtype=float)).copy()
    bp, bq = p.copy(), q.copy()
    bv = np.full(p.shape, -np.inf)
    pfad = []
    for t in range(schritte + 1):
        f = C[:, 0] + C[:, 1] * p[:, None] + C[:, 2] * q[:, None] + C[:, 3] * p[:, None] * q[:, None]
        b = np.argmin(f, axis=1)
        v = f[np.arange(len(p)), b]
        besser = v > bv
        bv = np.where(besser, v, bv)
        bp = np.where(besser, p, bp)
        bq = np.where(besser, q, bq)
        if spur:
            pfad.append((float(p[0]), float(q[0]), float(v[0])))
        if t == schritte:
            break
        gp = C[b, 1] + C[b, 3] * q
        gq = C[b, 2] + C[b, 3] * p
        nah = f <= v[:, None] + GLEICH
        paar = nah.sum(axis=1) >= 2
        if paar.any():
            # zweiter gleich schlechter Zug (bei drei und mehr: die ersten beiden)
            rest = nah.copy()
            rest[np.arange(len(p)), b] = False
            b2 = np.argmax(rest, axis=1)
            dp = gp - (C[b2, 1] + C[b2, 3] * q)
            dq = gq - (C[b2, 2] + C[b2, 3] * p)
            nn = dp * dp + dq * dq
            lam = np.where(nn > 0, np.clip((gp * dp + gq * dq) / np.where(nn > 0, nn, 1.0), 0.0, 1.0), 0.0)
            gp = np.where(paar, gp - lam * dp, gp)
            gq = np.where(paar, gq - lam * dq, gq)
        step = eta / np.sqrt(t + 1.0)
        p = np.clip(p + step * gp / 2.0, 0.0, 1.0)
        q = np.clip(q + step * gq / 2.0, 0.0, 1.0)
    return (bp, bq, bv, pfad) if spur else (bp, bq, bv)


def spiel_beide():
    """Zwei Türen, beide Wachen müssen zur Tür des Gegners."""
    U = np.zeros((2, 2, 2))
    U[0, 0, 0] = 1.0
    U[1, 1, 1] = 1.0
    return U
