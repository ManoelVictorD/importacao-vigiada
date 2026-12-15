"""Leitura segura de artefatos, CLI, relatórios e garantias estruturais."""

import io
import json
import tarfile
import zipfile
from pathlib import Path

import pytest

from importacao_vigiada import exemplos
from importacao_vigiada.cli import main
from importacao_vigiada.leitura import (
    ErroDeLeitura,
    carregar_release,
    release_de_manifesto,
    release_de_tar,
    release_de_zip,
)
from importacao_vigiada.regras import comparar
from importacao_vigiada.relatorio import para_html, para_json, para_markdown, para_texto

RAIZ = Path(__file__).resolve().parents[1]


def test_manifesto_sem_pacote_recusa():
    with pytest.raises(ErroDeLeitura):
        release_de_manifesto({"versao": "1", "arquivos": []})


def test_manifesto_caminho_traversal_recusa():
    with pytest.raises(ErroDeLeitura):
        release_de_manifesto(
            {"pacote": "x", "versao": "1", "arquivos": [{"caminho": "../fora.py", "conteudo": "x"}]}
        )


def test_zip_em_memoria():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("pacote/__init__.py", "__version__ = '1'\n")
    rel = release_de_zip(buf.getvalue(), "pacote", "1")
    assert "pacote/__init__.py" in rel.arquivos


def test_zip_com_traversal_recusa():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("../mal.py", "x")
    with pytest.raises(ErroDeLeitura):
        release_de_zip(buf.getvalue(), "pacote", "1")


def test_zip_invalido_recusa():
    with pytest.raises(ErroDeLeitura):
        release_de_zip(b"nao-e-zip", "pacote", "1")


def test_tar_em_memoria_e_link_recusado():
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        dados = b"x = 1\n"
        info = tarfile.TarInfo("pacote/core.py")
        info.size = len(dados)
        tf.addfile(info, io.BytesIO(dados))
    rel = release_de_tar(buf.getvalue(), "pacote", "1")
    assert "pacote/core.py" in rel.arquivos

    buf2 = io.BytesIO()
    with tarfile.open(fileobj=buf2, mode="w:gz") as tf:
        info = tarfile.TarInfo("atalho")
        info.type = tarfile.SYMTYPE
        info.linkname = "/etc/passwd"
        tf.addfile(info)
    with pytest.raises(ErroDeLeitura):
        release_de_tar(buf2.getvalue(), "pacote", "1")


def test_diretorio_local(tmp_path):
    (tmp_path / "core.py").write_text("x = 1\n", encoding="utf-8")
    rel = carregar_release(str(tmp_path))
    assert "core.py" in rel.arquivos


def test_origem_inexistente():
    with pytest.raises(ErroDeLeitura):
        carregar_release("/caminho/que/nao/existe.json")


def test_cli_demo_suspeita(capsys):
    assert main(["demo", "--cenario", "suspeita"]) == 0
    assert "BLOQUEAR" in capsys.readouterr().out


def test_cli_regras(capsys):
    assert main(["regras"]) == 0
    saida = capsys.readouterr().out
    assert "R01" in saida and "R13" in saida


def test_cli_comparar_portao_bloqueia():
    codigo = main(
        [
            "comparar",
            str(RAIZ / "examples/anterior.json"),
            str(RAIZ / "examples/nova-suspeita.json"),
            "--falhar-se-bloquear",
        ]
    )
    assert codigo == 2


def test_cli_comparar_limpa_passa():
    codigo = main(
        [
            "comparar",
            str(RAIZ / "examples/anterior.json"),
            str(RAIZ / "examples/nova-limpa.json"),
            "--falhar-se-bloquear",
        ]
    )
    assert codigo == 0


def test_cli_erro_de_leitura():
    assert main(["comparar", "nao-existe.json", "tambem-nao.json"]) == 1


def test_relatorios_todos_os_formatos():
    v = comparar(exemplos.anterior(), exemplos.nova_suspeita())
    assert "BLOQUEAR" in para_texto(v)
    assert "## Achados" in para_markdown(v)
    dados = json.loads(para_json(v))
    assert dados["decisao"] == "BLOQUEAR"
    assert dados["assinatura"]["observacao"]
    assert "BLOQUEAR" in para_html(v)


def test_html_escapa_conteudo():
    rel = release_de_manifesto(
        {"pacote": "<script>alert(1)</script>", "versao": "2", "arquivos": []}
    )
    html = para_html(comparar(exemplos.anterior(), rel))
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_nucleo_sem_import_de_rede():
    proibidos = ("socket", "urllib.request", "http.client", "requests", "httpx")
    for caminho in (RAIZ / "src").rglob("*.py"):
        for linha in caminho.read_text(encoding="utf-8").splitlines():
            limpa = linha.strip()
            for modulo in proibidos:
                assert not limpa.startswith((f"import {modulo}", f"from {modulo}")), (
                    f"{caminho}: import de rede {modulo}"
                )


def test_nucleo_nunca_executa_codigo_analisado():
    import ast

    for caminho in (RAIZ / "src").rglob("*.py"):
        arvore = ast.parse(caminho.read_text(encoding="utf-8"))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Call) and isinstance(no.func, ast.Name):
                assert no.func.id not in ("eval", "exec", "__import__"), caminho


def test_demo_sem_rede_e_sem_console():
    app = (RAIZ / "docs/app.js").read_text(encoding="utf-8")
    for termo in ("fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "console."):
        assert termo not in app
    indice = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    assert "connect-src 'none'" in indice
    assert "frame-ancestors" not in indice


def test_exemplos_sao_sinteticos_e_declarados():
    texto = (RAIZ / "examples/nova-suspeita.json").read_text(encoding="utf-8")
    assert ".invalid" in texto  # domínio reservado, nunca resolve
