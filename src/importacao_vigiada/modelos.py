"""Modelos de dados da Importação Vigiada.

Uma *release* é descrita por um manifesto (JSON) ou lida de um diretório,
de um ``.zip``/``.whl`` ou de um ``.tar.gz`` local. Nada aqui executa código
da release analisada: o conteúdo dos arquivos é tratado sempre como dado
texto/bytes para análise estática.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

SEVERIDADES = ("critico", "alto", "medio", "baixo")
PESO_SEVERIDADE = {"critico": 50, "alto": 25, "medio": 10, "baixo": 3}
ROTULO_SEVERIDADE = {
    "critico": "CRÍTICO",
    "alto": "ALTO",
    "medio": "MÉDIO",
    "baixo": "BAIXO",
}


@dataclass(frozen=True)
class ArquivoRelease:
    """Um arquivo dentro da release, com conteúdo para análise estática."""

    caminho: str
    conteudo: bytes = b""
    sha256_declarado: str = ""

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.conteudo).hexdigest()

    @property
    def tamanho(self) -> int:
        return len(self.conteudo)

    @property
    def texto(self) -> str:
        return self.conteudo.decode("utf-8", errors="replace")

    @property
    def eh_binario(self) -> bool:
        if b"\x00" in self.conteudo[:4096]:
            return True
        return self.conteudo[:4] in (b"\x7fELF", b"MZ\x90\x00") or self.conteudo[:2] == b"MZ"


@dataclass
class Release:
    """Metadados + arquivos de uma versão de pacote."""

    pacote: str
    versao: str
    arquivos: dict[str, ArquivoRelease] = field(default_factory=dict)
    workflow: dict = field(default_factory=dict)
    assinatura: dict = field(default_factory=dict)
    metadados: dict = field(default_factory=dict)

    def caminhos(self) -> set[str]:
        return set(self.arquivos)


@dataclass(frozen=True)
class Achado:
    """Um sinal encontrado na comparação, explicado em pt-BR."""

    regra: str
    severidade: str
    titulo: str
    o_que_mudou: str
    por_que_importa: str
    o_que_fazer: str
    arquivo: str = ""

    @property
    def peso(self) -> int:
        return PESO_SEVERIDADE[self.severidade]

    def para_dict(self) -> dict:
        return {
            "regra": self.regra,
            "severidade": self.severidade,
            "titulo": self.titulo,
            "arquivo": self.arquivo,
            "o_que_mudou": self.o_que_mudou,
            "por_que_importa": self.por_que_importa,
            "o_que_fazer": self.o_que_fazer,
        }


@dataclass
class Veredito:
    """Resultado da comparação entre a release anterior e a nova."""

    pacote: str
    versao_anterior: str
    versao_nova: str
    achados: list[Achado] = field(default_factory=list)
    arquivos_novos: list[str] = field(default_factory=list)
    arquivos_alterados: list[str] = field(default_factory=list)
    arquivos_removidos: list[str] = field(default_factory=list)
    assinatura_presente: bool = False
    assinatura_verificada: bool = False

    @property
    def pontuacao(self) -> int:
        return sum(a.peso for a in self.achados)

    @property
    def decisao(self) -> str:
        if any(a.severidade == "critico" for a in self.achados) or self.pontuacao >= 75:
            return "BLOQUEAR"
        if self.pontuacao >= 20:
            return "REVISAR"
        return "LIBERAR"

    @property
    def explicacao(self) -> str:
        if self.decisao == "BLOQUEAR":
            return (
                "Não atualize. A release nova traz mudança que executa código na "
                "importação/instalação ou que foge do padrão histórico do pacote. "
                "Assinatura válida, quando existe, só prova quem publicou — não "
                "prova que o conteúdo é limpo."
            )
        if self.decisao == "REVISAR":
            return (
                "Não atualize no automático. Há mudança incomum para este pacote; "
                "uma pessoa precisa olhar o diff e aprovar antes de a atualização entrar."
            )
        return (
            "Nenhuma mudança de risco foi encontrada nesta comparação. Atualize com "
            "registro (guarde este relatório) e continue comparando a próxima release."
        )

    def para_dict(self) -> dict:
        return {
            "pacote": self.pacote,
            "versao_anterior": self.versao_anterior,
            "versao_nova": self.versao_nova,
            "decisao": self.decisao,
            "pontuacao": self.pontuacao,
            "explicacao": self.explicacao,
            "assinatura": {
                "presente": self.assinatura_presente,
                "verificada": self.assinatura_verificada,
                "observacao": (
                    "Assinatura prova origem, não limpeza; ela nunca reduz a pontuação."
                ),
            },
            "diff": {
                "arquivos_novos": self.arquivos_novos,
                "arquivos_alterados": self.arquivos_alterados,
                "arquivos_removidos": self.arquivos_removidos,
            },
            "achados": [a.para_dict() for a in self.achados],
        }
