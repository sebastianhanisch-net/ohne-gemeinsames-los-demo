"""Presets: vollständig, auf dem Raster, das erste ist die Standardeinstellung; die Hilfetexte nennen die gerechneten Zahlen."""

import ogl_constants as C
import ogl_evaluation as ev
import ogl_presets as P


def test_jedes_preset_hat_hilfe_und_alle_schluessel():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        for key, wert in preset.items():
            assert P.einrasten(wert, P.SETTING_SPECS[P.PRESET_KEYS[key]]) == wert


def test_das_erste_preset_ist_die_standardeinstellung():
    assert next(iter(C.PRESETS.values())) == {"p": C.DEFAULT_P, "q": C.DEFAULT_Q}


def test_setting_specs_decken_jeden_preset_schluessel_ab():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_hilfetexte_nennen_die_endwerte():
    for name, preset in C.PRESETS.items():
        s = ev.analyse(preset["p"] / 100, preset["q"] / 100)
        text = C.PRESET_HELP[name]
        assert ev.prozent(s.ende1[2]) in text and ev.prozent(s.ende2[2]) in text, name
