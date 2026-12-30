"""AppTest: jedes Preset, Regler an den Rändern, Knopf „beide zugleich“ in allen Fällen, Permalink, PDF."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import ogl_constants as C
import ogl_evaluation as ev

APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _qp(at, name):
    """Je nach Streamlit-Version Text oder Liste."""
    wert = at.query_params[name]
    return wert[0] if isinstance(wert, list) else wert


def _app(**params) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in params.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metrik(at, label):
    return next(m for m in at.metric if m.label == label)


def test_startseite():
    at = _app()
    assert [_metrik(at, n).value for n in ("Am Start", "Wache 1 zuerst", "Wache 2 zuerst", "Bestwert ohne Los")] == ["1,0 %", "9,0 %", "9,0 %", "25,0 %"]
    assert at.expander[-1].label == "📐 Mathematische Formulierung"
    assert not at.toggle[0].value


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset_mit_und_ohne_gemeinsame_schritte(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    at.toggle(key="zugleich").set_value(True).run()
    assert not at.exception, [str(e) for e in at.exception]
    preset = C.PRESETS[name]
    s = ev.analyse(preset["p"] / 100, preset["q"] / 100)
    assert _metrik(at, "Wache 1 zuerst").value == ev.prozent(s.ende1[2])
    meldungen = [e.value for e in list(at.info) + list(at.success)]
    if name == "Beide an derselben Tür":
        assert any("Hier ist die Steigung null" in m for m in meldungen)
    elif name == "Treffer":
        assert any("schon die höchste Stelle" in m for m in meldungen)
    elif name == "Weit daneben":
        assert any("Nach 31 Schritten" in m for m in meldungen)


@pytest.mark.parametrize("p,q", [(0, 0), (0, 100), (100, 0), (100, 100), (0, 50), (50, 100)])
def test_regler_an_den_raendern(p, q):
    at = _app()
    at.sidebar.slider(key="p_wahl").set_value(p)
    at.sidebar.slider(key="q_wahl").set_value(q)
    at.toggle(key="zugleich").set_value(True).run()
    assert not at.exception, [str(e) for e in at.exception]
    assert _metrik(at, "Am Start").value == ev.prozent(ev.wert(p / 100, q / 100))


def test_permalink_uebernimmt_begrenzt_und_ignoriert_unlesbares():
    at = _app(p="87", q="250")
    assert at.sidebar.slider(key="p_wahl").value == 85 and at.sidebar.slider(key="q_wahl").value == 100
    at = _app(p="x", q="-5")
    assert at.sidebar.slider(key="p_wahl").value == C.DEFAULT_P and at.sidebar.slider(key="q_wahl").value == 0


def test_permalink_spiegelt_die_einstellung():
    at = _app()
    at.sidebar.slider(key="q_wahl").set_value(50).run()
    assert _qp(at, "p") == "90" and _qp(at, "q") == "50"


def test_pdf():
    at = _app()
    at.button(key="pdf_knopf").click().run()
    assert not at.exception and at.session_state["pdf"][0][:5] == b"%PDF-"
    at.sidebar.slider(key="p_wahl").set_value(50).run()
    assert not at.exception and at.session_state["pdf"][1] == (90, 90)
