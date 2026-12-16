#!/usr/bin/env python3
"""Mutação dirigida (elevação onda 9, 16/12/2026, piso A83): cada mutante
nomeado é aplicado numa cópia temporária e a suíte alvo tem que matá-lo.
Score mínimo (break) = 100% dos mutantes dirigidos mortos; ampliar a
lista é a próxima subida do ratchet (meta na matriz)."""
import os, pathlib, shutil, subprocess, sys, tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
THRESHOLDS = {"high": 100, "low": 100, "break": 100}
TEST_CMD = ['python3', '-m', 'pytest', '-q', 'tests/test_regras.py']
MUTANTS = [['src/importacao_vigiada/regras.py', 'ordem = {"critico": 0, "alto": 1, "medio": 2, "baixo": 3}', 'ordem = {"critico": 3, "alto": 2, "medio": 1, "baixo": 0}', 'severidade ordenada ao contrário'], ['src/importacao_vigiada/regras.py', 'nova.arquivos[c].sha256 != anterior.arquivos[c].sha256', 'nova.arquivos[c].sha256 == anterior.arquivos[c].sha256', 'arquivo alterado detectado ao contrário'], ['src/importacao_vigiada/regras.py', 'return "." + nome.rsplit(".", 1)[-1].lower() if "." in nome else ""', 'return ""', 'extensão sempre vazia (binário/.pth invisíveis)']]

vivos = 0
for arquivo, original, mutado, descricao in MUTANTS:
    with tempfile.TemporaryDirectory(prefix="onda9-mut-") as tmp:
        destino = pathlib.Path(tmp) / "repo"
        shutil.copytree(RAIZ, destino, ignore=shutil.ignore_patterns(
            "node_modules", "dist", "coverage", "__pycache__", ".venv", "tools-elevacao"))
        alvo = destino / arquivo
        fonte = alvo.read_text()
        if original not in fonte:
            print(f"ERRO: trecho do mutante não encontrado em {arquivo}: {original}")
            sys.exit(2)
        alvo.write_text(fonte.replace(original, mutado, 1))
        env = dict(os.environ, PYTHONPATH=str(destino / "src"))
        proc = subprocess.run(TEST_CMD, cwd=destino, env=env,
                              capture_output=True, text=True, timeout=600)
        morto = proc.returncode != 0
        print(f"{'MORTO' if morto else 'VIVO '} — {descricao}")
        if not morto:
            vivos += 1
score = ((len(MUTANTS) - vivos) / len(MUTANTS)) * 100
print(f"mutation score dirigido: {score:.1f}% (break {THRESHOLDS['break']}%)")
if score < THRESHOLDS["break"]:
    print(f"FALHA: {vivos} mutante(s) vivo(s).")
    sys.exit(1)
print(f"OK: {len(MUTANTS)}/{len(MUTANTS)} mutantes mortos.")
