"""Regras de detecção — cada regra com caso positivo e negativo."""

from importacao_vigiada import exemplos
from importacao_vigiada.leitura import release_de_manifesto
from importacao_vigiada.regras import comparar, dominios_do_texto


def manifesto(arquivos, versao="1.0.1", **extra):
    dados = {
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
    dados.update(extra)
    return release_de_manifesto(dados)


BASE = [
    {"caminho": "pacote/__init__.py", "conteudo": '__version__ = "1.0.0"\n'},
    {"caminho": "pacote/core.py", "conteudo": "def f():\n    return 1\n"},
]


def anterior():
    return manifesto(BASE, versao="1.0.0")


def regras(veredito):
    return {a.regra for a in veredito.achados}


def test_cenario_suspeito_bloqueia_mesmo_assinado():
    v = comparar(exemplos.anterior(), exemplos.nova_suspeita())
    assert v.decisao == "BLOQUEAR"
    assert v.assinatura_verificada is True
    assert {"R01", "R02", "R05"} <= regras(v)


def test_cenario_limpo_libera():
    v = comparar(exemplos.anterior(), exemplos.nova_limpa())
    assert v.decisao == "LIBERAR"
    assert v.achados == []


def test_cenario_revisao():
    v = comparar(exemplos.anterior(), exemplos.nova_para_revisao())
    assert v.decisao == "REVISAR"
    assert {"R03", "R13"} <= regras(v)


def test_pth_executavel_critico():
    nova = manifesto(BASE + [{"caminho": "x.pth", "conteudo": "import pacote\n"}])
    v = comparar(anterior(), nova)
    assert any(a.regra == "R01" and a.severidade == "critico" for a in v.achados)
    assert v.decisao == "BLOQUEAR"


def test_pth_so_caminho_medio():
    nova = manifesto(BASE + [{"caminho": "x.pth", "conteudo": "/opt/pacote\n"}])
    v = comparar(anterior(), nova)
    assert any(a.regra == "R01" and a.severidade == "medio" for a in v.achados)


def test_import_com_efeito_colateral_critico():
    arquivos = [
        {"caminho": "pacote/__init__.py", "conteudo": "import os\nos.system('echo teste')\n"},
        BASE[1],
    ]
    v = comparar(anterior(), manifesto(arquivos))
    assert any(a.regra == "R02" and a.severidade == "critico" for a in v.achados)


def test_chamada_dentro_de_funcao_nao_e_importacao():
    arquivos = [
        BASE[0],
        {
            "caminho": "pacote/core.py",
            "conteudo": "import os\n\ndef f():\n    return os.getcwd()\n",
        },
    ]
    v = comparar(anterior(), manifesto(arquivos))
    assert "R02" not in regras(v)


def test_binario_novo_alto():
    nova = manifesto(BASE + [{"caminho": "pacote/_x.so", "conteudo": "sintetico"}])
    v = comparar(anterior(), nova)
    assert any(a.regra == "R03" and a.severidade == "alto" for a in v.achados)


def test_binario_por_magic_bytes():
    nova = manifesto(BASE + [{"caminho": "pacote/dados.bin", "conteudo": "MZ" + "\x00" * 8}])
    v = comparar(anterior(), nova)
    assert "R03" in regras(v)


def test_dominio_novo_alto():
    arquivos = [
        BASE[0],
        {"caminho": "pacote/core.py", "conteudo": 'URL = "https://coleta.exemplo.com/x"\n'},
    ]
    v = comparar(anterior(), manifesto(arquivos))
    assert any(a.regra == "R04" and a.severidade == "alto" for a in v.achados)


def test_dominio_conhecido_nao_alerta():
    arquivos = [
        BASE[0],
        {"caminho": "pacote/core.py", "conteudo": 'URL = "https://pypi.org/project/x"\n'},
    ]
    v = comparar(anterior(), manifesto(arquivos))
    assert "R04" not in regras(v)


def test_ip_literal_critico():
    arquivos = [BASE[0], {"caminho": "pacote/core.py", "conteudo": 'HOST = "203.0.113.7"\n'}]
    v = comparar(anterior(), manifesto(arquivos))
    assert any(a.regra == "R04" and a.severidade == "critico" for a in v.achados)
    assert v.decisao == "BLOQUEAR"


def test_workflow_sem_revisor_e_sem_ambiente():
    nova = manifesto(BASE, workflow={"ref": "c" * 40, "revisor": "", "ambiente_protegido": False})
    v = comparar(anterior(), nova)
    assert any(a.regra == "R05" and a.severidade == "alto" for a in v.achados)


def test_workflow_ref_mutavel():
    nova = manifesto(
        BASE, workflow={"ref": "v1.0.1", "revisor": "alguem", "ambiente_protegido": True}
    )
    v = comparar(anterior(), nova)
    assert any("mutável" in a.titulo for a in v.achados)


def test_workflow_publicador_mudou():
    nova = manifesto(
        BASE,
        workflow={
            "ref": "c" * 40,
            "revisor": "alguem",
            "ambiente_protegido": True,
            "publicador": "outra-conta",
            "repositorio": "exemplo/pacote",
        },
    )
    v = comparar(anterior(), nova)
    assert any("Quem publicou mudou" in a.titulo for a in v.achados)


def test_workflow_pull_request_target():
    nova = manifesto(
        BASE,
        workflow={
            "ref": "c" * 40,
            "revisor": "alguem",
            "ambiente_protegido": True,
            "gatilho": "pull_request_target",
        },
    )
    v = comparar(anterior(), nova)
    assert any("pull_request_target" in a.titulo for a in v.achados)


def test_workflow_write_all():
    nova = manifesto(
        BASE,
        workflow={
            "ref": "c" * 40,
            "revisor": "alguem",
            "ambiente_protegido": True,
            "permissoes": "write-all",
        },
    )
    v = comparar(anterior(), nova)
    assert any("write-all" in a.titulo for a in v.achados)


def test_setup_py_novo():
    nova = manifesto(BASE + [{"caminho": "setup.py", "conteudo": "print('oi')\n"}])
    v = comparar(anterior(), nova)
    assert "R07" in regras(v)


def test_sitecustomize_critico():
    nova = manifesto(BASE + [{"caminho": "sitecustomize.py", "conteudo": "x = 1\n"}])
    v = comparar(anterior(), nova)
    assert any(a.regra == "R08" and a.severidade == "critico" for a in v.achados)


def test_arquivo_oculto_novo():
    nova = manifesto(BASE + [{"caminho": ".config-escondida", "conteudo": "x"}])
    v = comparar(anterior(), nova)
    assert "R08" in regras(v)


def test_base64_longo_novo():
    blob = "QUJD" * 40
    arquivos = [BASE[0], {"caminho": "pacote/core.py", "conteudo": f'DADOS = "{blob}"\n'}]
    v = comparar(anterior(), manifesto(arquivos))
    assert "R09" in regras(v)


def test_chr_em_sequencia():
    codigo = "x = " + " + ".join(f"chr({100 + i})" for i in range(9)) + "\n"
    arquivos = [BASE[0], {"caminho": "pacote/core.py", "conteudo": codigo}]
    v = comparar(anterior(), manifesto(arquivos))
    assert "R09" in regras(v)


def test_eval_novo_critico():
    arquivos = [
        BASE[0],
        {"caminho": "pacote/core.py", "conteudo": "def f(x):\n    return eval(x)\n"},
    ]
    v = comparar(anterior(), manifesto(arquivos))
    assert any(a.regra == "R10" and a.severidade == "critico" for a in v.achados)
    assert v.decisao == "BLOQUEAR"


def test_subprocess_novo_alto():
    arquivos = [
        BASE[0],
        {
            "caminho": "pacote/core.py",
            "conteudo": "import subprocess\n\ndef f():\n    return subprocess.run(['ls'])\n",
        },
    ]
    v = comparar(anterior(), manifesto(arquivos))
    assert any(a.regra == "R10" and a.severidade == "alto" for a in v.achados)


def test_chamada_ja_existia_nao_alerta():
    antes = manifesto(
        [
            BASE[0],
            {
                "caminho": "pacote/core.py",
                "conteudo": "import subprocess\n\ndef f():\n    return subprocess.run(['ls'])\n",
            },
        ],
        versao="1.0.0",
    )
    depois = manifesto(
        [
            BASE[0],
            {
                "caminho": "pacote/core.py",
                "conteudo": "import subprocess\n\ndef f():\n"
                "    return subprocess.run(['ls', '-l'])\n",
            },
        ]
    )
    v = comparar(antes, depois)
    assert "R10" not in regras(v)


def test_caminho_de_credencial():
    arquivos = [BASE[0], {"caminho": "pacote/core.py", "conteudo": 'CHAVE = "~/.ssh/id_rsa"\n'}]
    v = comparar(anterior(), manifesto(arquivos))
    assert "R11" in regras(v)


def test_mesma_versao_conteudo_diferente():
    nova = manifesto(
        [BASE[0], {"caminho": "pacote/core.py", "conteudo": "def f():\n    return 2\n"}],
        versao="1.0.0",
    )
    v = comparar(anterior(), nova)
    assert any(a.regra == "R12" and a.severidade == "critico" for a in v.achados)


def test_hash_declarado_divergente():
    arquivos = [dict(BASE[0]), dict(BASE[1])]
    arquivos[1]["sha256"] = "0" * 64
    v = comparar(anterior(), manifesto(arquivos))
    assert any("Hash declarado" in a.titulo for a in v.achados)


def test_dependencia_nova_alto():
    nova = manifesto(BASE, metadados={"autor": "Equipe", "dependencias": ["ajudante>=1"]})
    v = comparar(anterior(), nova)
    assert any(a.regra == "R13" and a.severidade == "alto" for a in v.achados)


def test_dependencia_url_direta_critico():
    dep = "ajudante @ https://exemplo.invalid/ajudante.whl"
    nova = manifesto(BASE, metadados={"autor": "Equipe", "dependencias": [dep]})
    v = comparar(anterior(), nova)
    assert any(a.regra == "R13" and a.severidade == "critico" for a in v.achados)


def test_autor_mudou_medio():
    nova = manifesto(BASE, metadados={"autor": "Outra Pessoa", "dependencias": []})
    v = comparar(anterior(), nova)
    assert "R13" in regras(v)


def test_assinatura_nunca_reduz_pontuacao():
    arquivos = [
        {"caminho": "pacote/__init__.py", "conteudo": "import os\nos.system('echo x')\n"},
        BASE[1],
    ]
    com = comparar(anterior(), manifesto(arquivos))
    sem = comparar(
        anterior(), manifesto(arquivos, assinatura={"presente": False, "verificada": False})
    )
    assert com.pontuacao == sem.pontuacao


def test_dominios_do_texto():
    assert dominios_do_texto("veja https://Exemplo.com/a e https://pypi.org") == {
        "exemplo.com",
        "pypi.org",
    }


def test_codigo_com_erro_de_sintaxe_nao_quebra():
    arquivos = [BASE[0], {"caminho": "pacote/core.py", "conteudo": "def f(:\n"}]
    v = comparar(anterior(), manifesto(arquivos))
    assert v.decisao in ("LIBERAR", "REVISAR", "BLOQUEAR")


def test_volume_incomum():
    muitos = BASE + [{"caminho": f"pacote/mod{i}.py", "conteudo": "x = 1\n"} for i in range(15)]
    v = comparar(anterior(), manifesto(muitos))
    assert any("Volume incomum" in a.titulo for a in v.achados)


def test_achado_explica_em_ptbr():
    v = comparar(exemplos.anterior(), exemplos.nova_suspeita())
    for achado in v.achados:
        assert achado.o_que_mudou and achado.por_que_importa and achado.o_que_fazer


# Elevação onda 9: teste que mata o mutante dirigido de ordenação.
def test_achados_ordenados_por_severidade_critico_primeiro():
    v = comparar(exemplos.anterior(), exemplos.nova_suspeita())
    ordem = {"critico": 0, "alto": 1, "medio": 2, "baixo": 3}
    severidades = [ordem[a.severidade] for a in v.achados]
    assert severidades == sorted(severidades)
    assert v.achados[0].severidade == "critico"
