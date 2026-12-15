"""CLI da Importação Vigiada — automação de portão de atualização.

Uso típico em CI/automação de dependências::

    importacao-vigiada comparar anterior.json nova.json --falhar-se-bloquear

Código de saída: 0 = liberar/revisar sem trava; 2 = bloqueado (com
``--falhar-se-bloquear``) ou revisar com ``--falhar-se-revisar``; 1 = erro
de uso/leitura. A ferramenta nunca baixa, instala nem executa o pacote
analisado — ela lê artefatos locais já presentes na máquina.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import exemplos
from .leitura import ErroDeLeitura, carregar_release
from .regras import CATALOGO_REGRAS, comparar
from .relatorio import para_html, para_json, para_markdown, para_texto

FORMATOS = {"texto": para_texto, "md": para_markdown, "json": para_json, "html": para_html}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="importacao-vigiada",
        description=(
            "Compara a release nova de um pacote com a anterior e bloqueia a "
            "atualização explicando em pt-BR. Análise estática local: nada é "
            "baixado, instalado ou executado."
        ),
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    comparar_parser = sub.add_parser(
        "comparar", help="compara duas releases (manifesto .json, diretório, .zip/.whl, .tar.gz)"
    )
    comparar_parser.add_argument("anterior", help="release anterior (conhecida/boa)")
    comparar_parser.add_argument("nova", help="release nova (candidata à atualização)")
    comparar_parser.add_argument("--formato", choices=sorted(FORMATOS), default="texto")
    comparar_parser.add_argument("-o", "--saida", help="grava o relatório neste arquivo")
    comparar_parser.add_argument(
        "--falhar-se-bloquear",
        action="store_true",
        help="sai com código 2 se o veredito for BLOQUEAR (portão de CI)",
    )
    comparar_parser.add_argument(
        "--falhar-se-revisar",
        action="store_true",
        help="sai com código 2 também se o veredito for REVISAR",
    )

    demo = sub.add_parser("demo", help="roda um cenário sintético embutido")
    demo.add_argument("--cenario", choices=sorted(exemplos.CENARIOS), default="suspeita")
    demo.add_argument("--formato", choices=sorted(FORMATOS), default="texto")

    sub.add_parser("regras", help="lista o catálogo de regras de detecção")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.comando == "regras":
            for codigo, descricao, severidade in CATALOGO_REGRAS:
                print(f"{codigo} [{severidade}] {descricao}")
            return 0
        if args.comando == "demo":
            veredito = comparar(exemplos.anterior(), exemplos.CENARIOS[args.cenario]())
            print(FORMATOS[args.formato](veredito), end="")
            return 0
        anterior = carregar_release(args.anterior)
        nova = carregar_release(args.nova)
        if anterior.pacote != nova.pacote and "local" not in (anterior.versao, nova.versao):
            print(
                f"aviso: pacotes com nomes diferentes ({anterior.pacote} × {nova.pacote})",
                file=sys.stderr,
            )
        veredito = comparar(anterior, nova)
        relatorio = FORMATOS[args.formato](veredito)
        if args.saida:
            Path(args.saida).write_text(relatorio, encoding="utf-8")
            print(f"relatório gravado em {args.saida} — veredito: {veredito.decisao}")
        else:
            print(relatorio, end="")
        if veredito.decisao == "BLOQUEAR" and args.falhar_se_bloquear:
            return 2
        if veredito.decisao == "REVISAR" and args.falhar_se_revisar:
            return 2
        return 0
    except ErroDeLeitura as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
