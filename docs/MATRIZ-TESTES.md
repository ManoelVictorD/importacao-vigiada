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
| Fuzz | entradas malformadas: JSON inválido, sintaxe quebrada, zip/tar inválidos em teste |
| Pentest | revisão adversarial do analisador: traversal, link, bomba de tamanho |
| Mutação | N/A registrado — regras cobertas por pares positivo/negativo por regra |
| Property-based | N/A registrado — diff determinístico coberto por cenários e casos-limite |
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
| Console silencioso (A39) | job de CI + leitura real do console; sem console.* nem rede na demo |
| Actions/lockfile | Actions por SHA + actions.lock verificado no CI (zizmor) |
| Canário A49 | URL no README + THREAT-MODEL + workflow canary-trava, nunca acessada |
| Build/lint | ruff check + format, bandit, node --check na demo |
| Scorecard | OSSF Scorecard semanal com SARIF |
| Dependency review | PR com dependência HIGH/CRITICAL bloqueado |

Total de camadas mapeadas: 40.
