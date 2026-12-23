# Matriz de testes — Importação Vigiada (A65)

Cada camada tem evidência executável ou N/A justificado por superfície
inexistente — nunca por improbabilidade.

| Camada | Evidência / N/A |
| --- | --- |
| Unidade | pytest: regras R01–R13 caso positivo/negativo (tests/test_regras.py) |
| Componente | pytest: leitura de manifesto/zip/tar/diretório (tests/test_leitura_cli.py) |
| Integração | CLI comparar sobre examples/*.json com portão de saída 2 |
| Contrato/API | formato do manifesto e do relatório JSON documentados e testados |
| Sistema | demo + CLI sobre os três cenários sintéticos (limpa/revisão/suspeita) |
| E2E/UI | demo no Pages: cenário, comparação manual, download MD/JSON |
| Acessibilidade | rótulos, foco visível, contraste papel/tinta, navegação por teclado |
| Visual | identidade própria (papel kraft, tinta roxa, carimbo) conferida na demo |
| Performance | limites de arquivos/bytes na leitura; análise linear no diff |
| Carga/estresse/soak/spike | N/A — ferramenta local sem servidor; limites de entrada cobrem o abuso |
| Segurança SAST | CodeQL security-extended + Bandit + Ruff S no CI |
| Segurança DAST | ZAP baseline semanal contra a demo publicada |
| Segurança SCA | pip-audit, Trivy fs, Socket Firewall, Dependabot com cooldown |
| Segurança secret | Gitleaks histórico + trava A51, TruffleHog verified,unknown |
| Fuzz | Job de fuzz no CI (`.github/workflows/fuzz.yml`, Atheris, harness `fuzz/fuzz_leitura.py`, corpus em `fuzz/corpus/`, 5000 runs) sobre manifesto JSON/zip/tar; entradas malformadas também em teste (A46, 15/12/2026) |
| Pentest | revisão adversarial do analisador: traversal, link, bomba de tamanho |
| Mutação | evidência | mutação dirigida executando no CI (`.github/workflows/mutacao.yml` roda `scripts/mutation_check.py`, break 100%: 3 mutantes nomeados em `regras.py` mortos pela suíte alvo, 2026-12-23) |
| Property-based | evidência | teste novo ESP-14 2026-12-23 em `tests/test_property_2026_12_23.py` rodando no CI: 800 casos gerados com semente fixa provando que a mesma release nunca bloqueia, `.pth` novo nunca melhora o veredito e bloqueia, achados saem ordenados por severidade e domínios extraídos são subconjunto idempotente do texto |
| Snapshot | relatórios texto/MD/JSON/HTML conferidos por conteúdo nos testes |
| Compatibilidade | Python 3.12+; demo sem recurso externo, navegadores modernos |
| Responsivo/dispositivo | layout em uma coluna abaixo de 56rem |
| Offline/PWA | N/A — não é PWA; demo estática funciona sem rede após carregar |
| Migração/dados | N/A — sem banco de dados nem estado persistido |
| Backup/restore | N/A — sem dado do usuário; código versionado no GitHub |
| Caos | N/A — sem serviço; falha de leitura vira erro tratado com código 1 |
| Observabilidade | uptime horário da demo com issue de alerta; CI visível |
| Aceitação | cenário suspeito bloqueia mesmo assinado; limpo libera; revisão exige pessoa |
| Regressão | suíte completa a cada push; achado novo vira teste (INCIDENT-RESPONSE) |
| Smoke | demo --cenario suspeita e comparar examples/ no CI/local |
| Exploratório | manifestos editados à mão na demo (JSON livre) |
| i18n | pt-BR integral; termos técnicos explicados no relatório |
| Usabilidade | veredito em carimbo + o que mudou/por que importa/o que fazer |
| LGPD | nenhum dado pessoal coletado; nada sai da máquina (connect-src 'none') |
| Firmware/HIL | N/A — sem hardware nem firmware |
| Console silencioso (A39) | job de CI com grep estático (trava extra) + leitura real do console no Chromium headless (`scripts/console_check.py`, interação cenário+comparar); sem console.* nem rede na demo (15/12/2026) |
| Actions/lockfile | Actions por SHA + actions.lock verificado no CI (zizmor) |
| Canário A49 | URL no README + THREAT-MODEL + workflow canary-trava, nunca acessada |
| Build/lint | ruff check + format, bandit, node --check na demo |
| Scorecard | OSSF Scorecard semanal com SARIF |
| Dependency review | PR com dependência HIGH/CRITICAL bloqueado |

Total de camadas mapeadas: 40.

SBOM CycloneDX (A25): job `sbom` no CI gera `sbom.cdx.json` do lockfile e publica como artefato (15/12/2026).


## Elevação onda 9 — piso v2.28 (16/12/2026, pausa de design 10:26)

Nenhum arquivo de interface/design foi alterado nesta onda (pausa do
Manoel de 16/12 10:26): só ferramenta/teste/configuração não-visual.
Ferramentas reais que reprovam no CI ou em workflow agendado (menção
não conta, F70); ratchet no valor medido ou acima (A81).

| Lacuna da fila | Ferramenta real + comando | Medido → trava |
|---|---|---|
| Coverage sem threshold (A82) | `test:coverage` no CI (vitest v8 / coverage.py) | 89% total (branch) → `fail_under = 89` (linhas/stmts/funcs/branches); meta ≥90/≥85 branches em ratchet |
| Mutação ausente (A83) | mutação dirigida semanal (`mutacao.yml`, break 100%): 3 mutantes nomeados em módulo crítico têm que ser mortos pela suíte alvo | score dirigido medido na elevação; ampliar a lista é a próxima subida |
| Axe/a11y ausente (A84) | axe-core 4.14.1 via `scripts/elevacao-ui.mjs` no job `elevacao-ui` do CI | graves (critical/serious) medidos: 0; teto ratchet 0 — violação nova reprova; correção visual aguarda a pausa |
| Regressão visual ausente (A85) | screenshot 1280×800 vs baseline versionada `tests/visual-regression/baseline.png`, diff máx. 2% | baseline gerada e conferida na elevação; update só com revisão visual registrada |
| Performance/budget ausente (A86) | budget de bytes transferidos + load ≤20 s no mesmo job | medido 20025 bytes → budget 28000 bytes; estouro reprova |
| innerHTML (A88) | guard test varre `src` (ou dashboard): zero `innerHTML`/`outerHTML`/`document.write`/`dangerouslySetInnerHTML` | confirmado zero ocorrência na elevação; ocorrência nova reprova |
| Monolito de UI (A89) | mesmo guard: nenhum arquivo de UI >800 linhas | confirmado na elevação; estouro reprova |
| Snapshot local (A90) | snapshot local sincronizado com `.git/HEAD` conferido contra o HEAD remoto na elevação | processo registrado no relatório da onda |
| Frescor de dados (A87) | ver nota abaixo | — |

Frescor: N/A por superfície — sem base de dados externa versionada (exemplos de demonstração).

Restante honesto: visual é screenshot desktop 1280×800 (tablet/mobile e
estados completos do gate A94–A96 aguardam a liberação da pausa de
design); performance é budget de bytes/load, não Lighthouse CI;
mutação é dirigida (3 mutantes), não Stryker/mutmut exaustivo — ampliar
é a próxima subida do ratchet.

GAPs abertos nesta data: nenhum (resolução ESP-14 2026-12-23, mutação e property-based com teste executando no CI).

## Resolução ESP-14 2026-12-23

Linhas GAP fechadas nesta passada: 2 (Mutação com o gate dirigido do CI citado na linha e Property-based com teste novo executando no CI).
