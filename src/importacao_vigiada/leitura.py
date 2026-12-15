"""Leitura segura de releases: manifesto JSON, diretório, .zip/.whl, .tar.gz.

Nada é extraído para o disco e nada é executado. Arquivos compactados são
lidos em memória com limites de tamanho/quantidade e rejeição de caminho
que tente escapar do pacote (``..``, caminho absoluto, link simbólico).
"""

from __future__ import annotations

import io
import json
import tarfile
import zipfile
from pathlib import Path

from .modelos import ArquivoRelease, Release

LIMITE_ARQUIVOS = 2000
LIMITE_BYTES_TOTAL = 50 * 1024 * 1024
LIMITE_BYTES_ARQUIVO = 10 * 1024 * 1024


class ErroDeLeitura(ValueError):
    """Entrada inválida ou insegura para análise."""


def _caminho_seguro(caminho: str) -> str:
    normalizado = caminho.replace("\\", "/").strip("/")
    partes = [p for p in normalizado.split("/") if p not in ("", ".")]
    if not partes or any(p == ".." for p in partes) or ":" in partes[0]:
        raise ErroDeLeitura(f"caminho inseguro no artefato: {caminho!r}")
    return "/".join(partes)


def _conferir_limites(arquivos: dict[str, ArquivoRelease]) -> None:
    if len(arquivos) > LIMITE_ARQUIVOS:
        raise ErroDeLeitura(f"artefato com mais de {LIMITE_ARQUIVOS} arquivos")
    total = sum(a.tamanho for a in arquivos.values())
    if total > LIMITE_BYTES_TOTAL:
        raise ErroDeLeitura("artefato acima do limite de tamanho para análise local")


def release_de_manifesto(dados: dict) -> Release:
    """Monta uma Release a partir do manifesto JSON documentado no README."""
    if not isinstance(dados, dict):
        raise ErroDeLeitura("manifesto precisa ser um objeto JSON")
    pacote = str(dados.get("pacote") or "").strip()
    versao = str(dados.get("versao") or "").strip()
    if not pacote or not versao:
        raise ErroDeLeitura("manifesto precisa de 'pacote' e 'versao'")
    arquivos: dict[str, ArquivoRelease] = {}
    for item in dados.get("arquivos") or []:
        if not isinstance(item, dict) or not item.get("caminho"):
            raise ErroDeLeitura("cada arquivo do manifesto precisa de 'caminho'")
        caminho = _caminho_seguro(str(item["caminho"]))
        conteudo = item.get("conteudo") or ""
        if not isinstance(conteudo, str):
            raise ErroDeLeitura(f"conteúdo de {caminho} precisa ser texto")
        bruto = conteudo.encode("utf-8")
        if len(bruto) > LIMITE_BYTES_ARQUIVO:
            raise ErroDeLeitura(f"arquivo {caminho} acima do limite de análise")
        arquivos[caminho] = ArquivoRelease(
            caminho=caminho,
            conteudo=bruto,
            sha256_declarado=str(item.get("sha256") or ""),
        )
    _conferir_limites(arquivos)
    return Release(
        pacote=pacote,
        versao=versao,
        arquivos=arquivos,
        workflow=dados.get("workflow") or {},
        assinatura=dados.get("assinatura") or {},
        metadados=dados.get("metadados") or {},
    )


def release_de_diretorio(pasta: Path, pacote: str, versao: str) -> Release:
    arquivos: dict[str, ArquivoRelease] = {}
    for caminho in sorted(pasta.rglob("*")):
        if caminho.is_symlink():
            raise ErroDeLeitura(f"link simbólico recusado: {caminho}")
        if not caminho.is_file():
            continue
        relativo = _caminho_seguro(str(caminho.relative_to(pasta)))
        bruto = caminho.read_bytes()
        if len(bruto) > LIMITE_BYTES_ARQUIVO:
            raise ErroDeLeitura(f"arquivo {relativo} acima do limite de análise")
        arquivos[relativo] = ArquivoRelease(caminho=relativo, conteudo=bruto)
    _conferir_limites(arquivos)
    return Release(pacote=pacote, versao=versao, arquivos=arquivos)


def release_de_zip(bruto: bytes, pacote: str, versao: str) -> Release:
    arquivos: dict[str, ArquivoRelease] = {}
    try:
        with zipfile.ZipFile(io.BytesIO(bruto)) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                if info.file_size > LIMITE_BYTES_ARQUIVO:
                    raise ErroDeLeitura(f"arquivo {info.filename} acima do limite")
                caminho = _caminho_seguro(info.filename)
                arquivos[caminho] = ArquivoRelease(caminho=caminho, conteudo=zf.read(info))
    except zipfile.BadZipFile as erro:
        raise ErroDeLeitura("arquivo .zip/.whl inválido") from erro
    _conferir_limites(arquivos)
    return Release(pacote=pacote, versao=versao, arquivos=arquivos)


def release_de_tar(bruto: bytes, pacote: str, versao: str) -> Release:
    arquivos: dict[str, ArquivoRelease] = {}
    try:
        with tarfile.open(fileobj=io.BytesIO(bruto), mode="r:*") as tf:
            for membro in tf.getmembers():
                if membro.issym() or membro.islnk():
                    raise ErroDeLeitura(f"link recusado no tar: {membro.name}")
                if not membro.isfile():
                    continue
                if membro.size > LIMITE_BYTES_ARQUIVO:
                    raise ErroDeLeitura(f"arquivo {membro.name} acima do limite")
                caminho = _caminho_seguro(membro.name)
                extraido = tf.extractfile(membro)
                conteudo = extraido.read() if extraido else b""
                arquivos[caminho] = ArquivoRelease(caminho=caminho, conteudo=conteudo)
    except tarfile.TarError as erro:
        raise ErroDeLeitura("arquivo .tar inválido") from erro
    _conferir_limites(arquivos)
    return Release(pacote=pacote, versao=versao, arquivos=arquivos)


def carregar_release(origem: str, pacote: str = "", versao: str = "") -> Release:
    """Carrega de manifesto .json, diretório, .zip/.whl ou .tar.gz local."""
    caminho = Path(origem)
    if not caminho.exists():
        raise ErroDeLeitura(f"origem não encontrada: {origem}")
    if caminho.is_dir():
        return release_de_diretorio(caminho, pacote or caminho.name, versao or "local")
    nome = caminho.name.lower()
    if nome.endswith(".json"):
        try:
            dados = json.loads(caminho.read_text(encoding="utf-8"))
        except json.JSONDecodeError as erro:
            raise ErroDeLeitura(f"JSON inválido em {origem}: {erro.msg}") from erro
        return release_de_manifesto(dados)
    bruto = caminho.read_bytes()
    if nome.endswith((".zip", ".whl")):
        return release_de_zip(bruto, pacote or caminho.stem, versao or "local")
    if nome.endswith((".tar.gz", ".tgz", ".tar")):
        return release_de_tar(bruto, pacote or caminho.stem, versao or "local")
    raise ErroDeLeitura(
        "formato não suportado: use manifesto .json, diretório, .zip/.whl ou .tar.gz"
    )
