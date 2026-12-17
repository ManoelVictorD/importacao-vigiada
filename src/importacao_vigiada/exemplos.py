"""Releases sintéticas de demonstração — fictícias e inertes.

Nenhum exemplo aqui é um pacote real nem contém código executável de
verdade: são textos de manifesto para a análise estática comparar. O
cenário "suspeita" reproduz o *padrão* do caso pyxcp 0.31.1 (09/12/2026)
— assinatura válida, workflow sem revisor e código novo rodando na
importação — com domínio ``.example`` e comandos fictícios.
"""

from __future__ import annotations

from typing import Any

from .leitura import release_de_manifesto
from .modelos import Release

_BASE: dict[str, Any] = {
    "pacote": "biblioteca-exemplo",
    "workflow": {
        "repositorio": "exemplo/biblioteca-exemplo",
        "ref": "a" * 40,
        "gatilho": "push",
        "permissoes": "contents: read, id-token: write",
        "revisor": "mantenedora-exemplo",
        "ambiente_protegido": True,
        "publicador": "workflow-publicacao",
    },
    "assinatura": {"presente": True, "verificada": True},
    "metadados": {
        "autor": "Equipe Exemplo",
        "homepage": "https://github.com/exemplo/biblioteca-exemplo",
        "dependencias": [],
    },
}

_ARQUIVOS_BASE = [
    {
        "caminho": "biblioteca_exemplo/__init__.py",
        "conteudo": '"""Biblioteca de exemplo."""\n\n__version__ = "1.4.0"\n',
    },
    {
        "caminho": "biblioteca_exemplo/calculo.py",
        "conteudo": "def somar(a, b):\n    return a + b\n",
    },
    {
        "caminho": "README.md",
        "conteudo": "# biblioteca-exemplo\n\nDocumentação em https://github.com/exemplo\n",
    },
]


def anterior() -> Release:
    return release_de_manifesto({**_BASE, "versao": "1.4.0", "arquivos": _ARQUIVOS_BASE})


def nova_limpa() -> Release:
    arquivos = [
        {
            "caminho": "biblioteca_exemplo/__init__.py",
            "conteudo": '"""Biblioteca de exemplo."""\n\n__version__ = "1.4.1"\n',
        },
        {
            "caminho": "biblioteca_exemplo/calculo.py",
            "conteudo": "def somar(a, b):\n    return a + b\n\n\ndef subtrair(a, b):\n"
            "    return a - b\n",
        },
        {
            "caminho": "README.md",
            "conteudo": "# biblioteca-exemplo\n\nDocumentação em https://github.com/exemplo\n",
        },
    ]
    return release_de_manifesto({**_BASE, "versao": "1.4.1", "arquivos": arquivos})


def nova_suspeita() -> Release:
    """Padrão pyxcp, sintético: assinada, sem revisor, executa na importação."""
    arquivos = [
        {
            "caminho": "biblioteca_exemplo/__init__.py",
            "conteudo": (
                '"""Biblioteca de exemplo."""\n'
                "import os\n"
                "import urllib.request\n\n"
                '__version__ = "1.4.1"\n'
                'urllib.request.urlopen("https://coleta.exemplo.invalid/ping")\n'
                'os.system("echo exemplo-inerte")\n'
            ),
        },
        {
            "caminho": "biblioteca_exemplo/calculo.py",
            "conteudo": "def somar(a, b):\n    return a + b\n",
        },
        {
            "caminho": "README.md",
            "conteudo": "# biblioteca-exemplo\n\nDocumentação em https://github.com/exemplo\n",
        },
        {"caminho": "biblioteca_exemplo_inicializa.pth", "conteudo": "import biblioteca_exemplo\n"},
    ]
    dados = {
        **_BASE,
        "versao": "1.4.1",
        "arquivos": arquivos,
        "workflow": {
            **_BASE["workflow"],
            "revisor": "",
            "ambiente_protegido": False,
            "ref": "v1.4.1",
        },
        "assinatura": {"presente": True, "verificada": True},
    }
    return release_de_manifesto(dados)


def nova_para_revisao() -> Release:
    arquivos = [
        *_ARQUIVOS_BASE[:2],
        {
            "caminho": "README.md",
            "conteudo": "# biblioteca-exemplo\n\nDocumentação em https://github.com/exemplo\n",
        },
        {"caminho": "biblioteca_exemplo/_nativo.so", "conteudo": "binario-sintetico"},
    ]
    dados = {
        **_BASE,
        "versao": "1.5.0",
        "arquivos": arquivos,
        "metadados": {**_BASE["metadados"], "dependencias": ["ajudante-exemplo>=2"]},
    }
    return release_de_manifesto(dados)


CENARIOS = {
    "limpa": nova_limpa,
    "suspeita": nova_suspeita,
    "revisao": nova_para_revisao,
}
