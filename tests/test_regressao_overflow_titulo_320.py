"""Regressao AUD-02 21/12/2026: bloco do titulo 112-354px em 320px."""

from pathlib import Path

CSS = (Path(__file__).resolve().parents[1] / "docs/styles.css").read_text(encoding="utf-8")


def test_titulo_encolhe_ao_lado_do_selo_em_320():
    assert ".topo > div { min-width: 0; }" in CSS
    assert "h1 { overflow-wrap: break-word; }" in CSS
    assert "@media (max-width: 22.5rem)" in CSS
    assert "font-size: clamp(1.55rem, 9vw, 2.1rem)" in CSS


def test_cls_skeleton_fora_do_fluxo():
    # AUD-04 21/12/2026: CLS tablet 0,108 pelo skeleton na grade.
    assert "position: absolute; top: 1.5rem" in CSS
