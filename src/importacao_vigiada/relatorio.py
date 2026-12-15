"""Relatórios do veredito em texto, Markdown e JSON — sempre em pt-BR."""

from __future__ import annotations

import html
import json

from .modelos import ROTULO_SEVERIDADE, Veredito

CARIMBO = {"BLOQUEAR": "⛔ BLOQUEAR", "REVISAR": "⚠️ REVISAR", "LIBERAR": "✅ LIBERAR"}


def para_texto(veredito: Veredito) -> str:
    linhas = [
        f"IMPORTAÇÃO VIGIADA — {veredito.pacote} "
        f"{veredito.versao_anterior} → {veredito.versao_nova}",
        f"Veredito: {CARIMBO[veredito.decisao]} (pontuação de risco: {veredito.pontuacao})",
        "",
        veredito.explicacao,
        "",
        f"Assinatura: {'presente' if veredito.assinatura_presente else 'ausente'}"
        f"{', verificada' if veredito.assinatura_verificada else ''} — "
        "assinatura prova origem, não limpeza; nunca reduz a pontuação.",
        f"Diff: {len(veredito.arquivos_novos)} novo(s), "
        f"{len(veredito.arquivos_alterados)} alterado(s), "
        f"{len(veredito.arquivos_removidos)} removido(s).",
    ]
    if not veredito.achados:
        linhas += ["", "Nenhum achado nas regras aplicadas."]
    for achado in veredito.achados:
        linhas += [
            "",
            f"[{ROTULO_SEVERIDADE[achado.severidade]} · {achado.regra}] {achado.titulo}",
            f"  O que mudou: {achado.o_que_mudou}",
            f"  Por que importa: {achado.por_que_importa}",
            f"  O que fazer: {achado.o_que_fazer}",
        ]
    return "\n".join(linhas) + "\n"


def para_markdown(veredito: Veredito) -> str:
    linhas = [
        f"# Importação Vigiada — {veredito.pacote} "
        f"{veredito.versao_anterior} → {veredito.versao_nova}",
        "",
        f"**Veredito: {CARIMBO[veredito.decisao]}** (pontuação de risco: {veredito.pontuacao})",
        "",
        veredito.explicacao,
        "",
        f"- Assinatura: {'presente' if veredito.assinatura_presente else 'ausente'}"
        f"{', verificada' if veredito.assinatura_verificada else ''} "
        "(prova origem, não limpeza; nunca reduz a pontuação)",
        f"- Arquivos novos: {len(veredito.arquivos_novos)} · "
        f"alterados: {len(veredito.arquivos_alterados)} · "
        f"removidos: {len(veredito.arquivos_removidos)}",
        "",
        "## Achados",
        "",
    ]
    if not veredito.achados:
        linhas.append("Nenhum achado nas regras aplicadas.")
    for achado in veredito.achados:
        linhas += [
            f"### [{ROTULO_SEVERIDADE[achado.severidade]} · {achado.regra}] {achado.titulo}",
            "",
            f"- **O que mudou:** {achado.o_que_mudou}",
            f"- **Por que importa:** {achado.por_que_importa}",
            f"- **O que fazer:** {achado.o_que_fazer}",
            "",
        ]
    return "\n".join(linhas)


def para_json(veredito: Veredito) -> str:
    return json.dumps(veredito.para_dict(), ensure_ascii=False, indent=2) + "\n"


def para_html(veredito: Veredito) -> str:
    """HTML autossuficiente e escapado, sem script e sem recurso externo."""

    def item(a):
        return (
            f"<li><strong>[{ROTULO_SEVERIDADE[a.severidade]} · "
            f"{html.escape(a.regra)}] {html.escape(a.titulo)}</strong><br>"
            f"O que mudou: {html.escape(a.o_que_mudou)}<br>"
            f"Por que importa: {html.escape(a.por_que_importa)}<br>"
            f"O que fazer: {html.escape(a.o_que_fazer)}</li>"
        )

    itens = "".join(item(a) for a in veredito.achados)
    itens = itens or "<li>Nenhum achado nas regras aplicadas.</li>"
    return (
        '<!DOCTYPE html>\n<html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta http-equiv="Content-Security-Policy" '
        "content=\"default-src 'none'; style-src 'unsafe-inline'\">"
        f"<title>Importação Vigiada — {html.escape(veredito.pacote)}</title></head>"
        '<body style="font-family:Georgia,serif;max-width:46rem;margin:2rem auto;'
        'padding:0 1rem;color:#2a1836;background:#f7efe0">'
        f"<h1>{html.escape(veredito.pacote)} "
        f"{html.escape(veredito.versao_anterior)} → {html.escape(veredito.versao_nova)}</h1>"
        f"<p><strong>Veredito: {CARIMBO[veredito.decisao]}</strong> "
        f"(pontuação de risco: {veredito.pontuacao})</p>"
        f"<p>{html.escape(veredito.explicacao)}</p><ul>{itens}</ul></body></html>\n"
    )
