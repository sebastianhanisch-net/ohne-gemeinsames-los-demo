"""Konstanten: Reglerwerte, Presets, Farben und feste Verfahrensgrößen."""

ANTEIL_SCHRITT = 5                          # Regler in Prozent (0 bis 100), Schritt 5
DEFAULT_P, DEFAULT_Q = 90, 90

TOLERANZ = 1e-3                             # „am höchsten Wert“: höchstens so weit darunter
ETA = 0.5                                   # Schrittweite der gemeinsamen Schritte
SCHRITTE = 2000
KARTE_PUNKTE = 101

FARBE_W1 = "#1f6fb2"
FARBE_W2 = "#b4541d"
FARBE_GEMEINSAM = "#111827"
FARBE_START = "#ffffff"

PRESETS = {
    "Weit daneben": {"p": 90, "q": 90},
    "Kommt darauf an, wer anfängt": {"p": 90, "q": 50},
    "Beide an derselben Tür": {"p": 100, "q": 100},
    "Treffer": {"p": 50, "q": 50},
}
PRESET_HELP = {
    "Weit daneben": "Beide Wachen starten mit 90 % an Tür 1: In beiden Reihenfolgen endet das Nachbessern bei 9,0 % statt 25,0 %.",
    "Kommt darauf an, wer anfängt": "Wache 1 bei 90 %, Wache 2 bei 50 %: Fängt Wache 1 an, werden 25,0 % erreicht, fängt Wache 2 an, nur 9,0 %.",
    "Beide an derselben Tür": "Beide gehen immer an Tür 1: Das Nachbessern bleibt bei 0,0 % stehen.",
    "Treffer": "Beide mit 50 %: Der Start ist schon der beste Plan ohne Los, 25,0 %.",
}
