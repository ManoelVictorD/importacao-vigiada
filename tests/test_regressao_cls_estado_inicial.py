"""Regressao AUD-04 CLS 23/12/2026: estado inicial so no JavaScript.

Erro medido localmente: CLS 0,110 em 1024px (e 0,107 em 1280px na
remedicao), com UL.regras, DIV.acoes e H3 deslocando. Causa: o cenario
suspeito inicial era renderizado pelo script depois da primeira
pintura, expandindo veredito e achados sem reserva de espaco.
Correcao: veredito e os 8 achados pre-renderizados no HTML, identicos
ao que o script re-renderiza; conteudo presente sem JavaScript.
"""

from pathlib import Path

HTML = (Path(__file__).resolve().parents[1] / "docs/index.html").read_text(
    encoding="utf-8"
)


def test_veredito_inicial_nasce_no_html():
    assert '<span class="carimbo bloquear">BLOQUEAR</span>' in HTML
    assert "pontuação de risco: 270" in HTML
    assert HTML.index("BLOQUEAR") < HTML.index('<script src="app.js">')


def test_achados_iniciais_nascem_no_html():
    assert HTML.count('<article class="achado ') == 8
    for regra in ("R01", "R10", "R02", "R05", "R04"):
        assert f"· {regra}]" in HTML
