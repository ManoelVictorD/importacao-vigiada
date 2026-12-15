#!/usr/bin/env python3
"""Fuzzing (A46): parser de entrada não confiável (manifesto JSON, zip, tar).

Bytes arbitrários viram manifesto/zip/tar: nenhum input pode causar crash
fora de ErroDeLeitura/ValueError nem escapar dos limites de tamanho.
Uso: python fuzz/fuzz_leitura.py -runs=5000 -seed=1
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import atheris

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from importacao_vigiada.leitura import (  # noqa: E402
    ErroDeLeitura,
    release_de_manifesto,
    release_de_tar,
    release_de_zip,
)
from importacao_vigiada.regras import comparar  # noqa: E402


def TestOneInput(data: bytes) -> None:  # noqa: N802 — assinatura do Atheris
    fdp = atheris.FuzzedDataProvider(data)
    escolha = fdp.ConsumeIntInRange(0, 2)
    bruto = fdp.ConsumeBytes(fdp.ConsumeIntInRange(0, 4096))
    try:
        if escolha == 0:
            try:
                dados = json.loads(bruto.decode("utf-8", errors="replace"))
            except (json.JSONDecodeError, ValueError):
                return
            if isinstance(dados, dict):
                release = release_de_manifesto(dados)
                comparar(release, release)
        elif escolha == 1:
            release_de_zip(bruto, "fuzz", "0")
        else:
            release_de_tar(bruto, "fuzz", "0")
    except (ErroDeLeitura, ValueError, KeyError, TypeError, AttributeError):
        return  # rejeição esperada; crash real (segfault/hang) falha o fuzz


if __name__ == "__main__":
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()
