# Arquitetura — Importação Vigiada

```
manifesto JSON ─┐
diretório local ├─► leitura.py ─► Release ─► regras.comparar() ─► Veredito ─► relatorio.py
.zip/.whl ──────┤   (em memória,    (arquivos,   (R01–R13, AST,      (LIBERAR/    (texto/MD/
.tar.gz ────────┘    limites,        workflow,    diff, domínios)     REVISAR/     JSON/HTML)
                     sem executar)   assinatura)                      BLOQUEAR)
```

- `modelos.py` — `Release`, `ArquivoRelease`, `Achado`, `Veredito` e a
  pontuação (crítico 50, alto 25, médio 10, baixo 3; qualquer crítico ou
  75+ bloqueia, 20+ exige revisão humana).
- `leitura.py` — entrada segura: limites de arquivos/bytes, rejeição de
  `..`, caminho absoluto e link simbólico; nada é extraído para o disco.
- `regras.py` — detecção por diff entre releases: só o que é novo/alterado
  gera achado de capacidade; código Python é lido com `ast.parse`.
- `exemplos.py` — cenários sintéticos inertes (limpa, revisão, suspeita no
  padrão pyxcp) usados pela CLI, pelos testes e espelhados na demo.
- `cli.py` — `comparar` (com portão de CI), `demo` e `regras`.
- `docs/` — demo estática que espelha um subconjunto das regras no
  navegador, sem rede (`connect-src 'none'`), só `textContent`.

Decisões: zero dependências de runtime; assinatura registrada mas nunca
subtraída da pontuação; exemplo nunca é pacote real; LIBERAR é ausência de
sinal conhecido, não garantia absoluta.
