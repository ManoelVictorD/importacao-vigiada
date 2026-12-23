"""Property-based (ESP-14, 2026-12-23): invariantes do veredito sobre
manifestos gerados com semente fixa, sem dependencia nova. Cada
propriedade roda centenas de casos na suite que o CI executa."""

import random
import string

from importacao_vigiada.leitura import release_de_manifesto
from importacao_vigiada.regras import comparar, dominios_do_texto

RANK = {"LIBERAR": 0, "REVISAR": 1, "BLOQUEAR": 2}
ORDEM = {"critico": 0, "alto": 1, "medio": 2, "baixo": 3}


def manifesto(arquivos, versao="1.0.1"):
    return release_de_manifesto(
        {
            "pacote": "pacote-teste",
            "versao": versao,
            "workflow": {
                "ref": "b" * 40,
                "revisor": "alguem",
                "ambiente_protegido": True,
                "publicador": "workflow",
                "repositorio": "exemplo/pacote",
            },
            "assinatura": {"presente": True, "verificada": True},
            "metadados": {"autor": "Equipe", "dependencias": []},
            "arquivos": arquivos,
        }
    )


def arquivos_aleatorios(rng, n):
    arquivos = []
    for i in range(n):
        nome = "".join(rng.choices(string.ascii_lowercase, k=6))
        conteudo = "".join(rng.choices(string.ascii_letters + " \n", k=40))
        arquivos.append({"caminho": f"pacote/{nome}_{i}.py", "conteudo": f"# {conteudo}\n"})
    return arquivos


def test_propriedade_mesma_release_nunca_bloqueia():
    rng = random.Random(20261223)
    for _ in range(200):
        arquivos = arquivos_aleatorios(rng, rng.randint(1, 8))
        v = comparar(manifesto(arquivos, "1.0.0"), manifesto(arquivos, "1.0.1"))
        assert v.decisao in RANK
        assert v.decisao != "BLOQUEAR", v.achados


def test_propriedade_pth_novo_nunca_melhora_veredito():
    rng = random.Random(20261224)
    for _ in range(200):
        base = arquivos_aleatorios(rng, rng.randint(1, 6))
        antes = comparar(manifesto(base, "1.0.0"), manifesto(base, "1.0.1"))
        com_pth = base + [{"caminho": "pacote/inicio.pth", "conteudo": "import pacote\n"}]
        depois = comparar(manifesto(base, "1.0.0"), manifesto(com_pth, "1.0.1"))
        assert RANK[depois.decisao] >= RANK[antes.decisao]
        assert depois.decisao == "BLOQUEAR"


def test_propriedade_achados_ordenados_por_severidade():
    rng = random.Random(20261225)
    for _ in range(200):
        base = arquivos_aleatorios(rng, rng.randint(1, 6))
        nova = (
            base
            + arquivos_aleatorios(rng, rng.randint(0, 4))
            + [{"caminho": "pacote/novo.pth", "conteudo": "import os\n"}]
        )
        v = comparar(manifesto(base, "1.0.0"), manifesto(nova, "1.0.1"))
        chaves = [(ORDEM[a.severidade], a.regra, a.arquivo) for a in v.achados]
        assert chaves == sorted(chaves)


def test_propriedade_dominios_subconjunto_e_idempotente():
    rng = random.Random(20261226)
    palavras = [
        "exemplo.com",
        "teste.org",
        "sem-dominio",
        "a.b.c.br",
        "https://exemplo.com/x",
        "texto puro",
    ]
    for _ in range(200):
        texto = " ".join(rng.choices(palavras, k=rng.randint(0, 6)))
        dominios = dominios_do_texto(texto)
        assert dominios == dominios_do_texto(texto)
        for dominio in dominios:
            assert dominio in texto
