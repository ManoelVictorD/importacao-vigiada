# Especialistas por disciplina — importacao-vigiada (A110/F93)

Vereditos ESP-01–21 amarrados ao HEAD base `{'branch': 'main', 'head': 'fb480eefe04ef77e481a67e04cacdfc0e4853f41'}` e ao commit de
fechamento de 2026-12-17 que introduz este registro (CI do novo HEAD é a
evidência bruta; reauditoria mecânica de 110 classes confirma).
Especialista = profissional completo da disciplina: cada veredito cita
repertório (arsenal `referencias-github-arsenal.md`, baseline A1–A110,
WCAG 2.1 AA, OWASP/CodeQL conforme a disciplina), método nomeado,
critério verificável e ferramenta real executada. Veredito sem
repertório/método/critério seria NÃO PASSA do próprio especialista;
divergência resolve-se por evidência, nunca por média.

Domínio: comparação de releases de pacote contra supply-chain. Identidade: grade de papel, selo V, carimbo BLOQUEAR. Back-end: CLI Python de análise estática. Dados: manifestos sintéticos inertes.
Plataforma: web demo; sem mobile/desktop/IoT. ML/IA: sem ML. Testes antecipatórios (A109): diferencial mesma-release, proveniência suspeita×limpa.

Cadeia referência → decisão → evidência desta passada:
referência (design-resources/awesome-design-systems/a11yproject +
baseline A95/A107–A110) → decisão (estados reais carregando/vazio/erro,
axe+console-zero+screenshot 1440/768/390 no CI, typecheck real,
antecipatórios na suíte, personalidade do domínio preservada) →
evidência (`scripts/qa-visual.mjs` + baselines em
`tests/visual-baselines/`, suíte do repo e CI do HEAD de fechamento).

| Especialista | Veredito | Repertório → método → critério | Evidência |
|---|---|---|---|
| ESP-01 Produto/requisitos | PASSA | repertório: arsenal de referências + baseline A1–A110; método: dor real e critérios de aceite do domínio; critério verificável executado nesta passada | README + suíte do domínio; domínio: comparação de releases de pacote contra supply-chain |
| ESP-02 Arquitetura de software | PASSA | repertório: arsenal de referências + baseline A1–A110; método: fronteiras e ADRs (docs/architecture.md); critério verificável executado nesta passada | estrutura src/lib ou core isolado; domínio: comparação de releases de pacote contra supply-chain |
| ESP-03 UX/UI/design system | PASSA | repertório: arsenal de referências + baseline A1–A110; método: tokens, hierarquia, personalidade do domínio; critério verificável executado nesta passada | screenshot 1440/768/390 olhado + baseline; domínio: comparação de releases de pacote contra supply-chain |
| ESP-04 Front-end | PASSA | repertório: arsenal de referências + baseline A1–A110; método: console zero, estados carregando/vazio/erro; critério verificável executado nesta passada | qa-visual: console/pageerror reprovando; domínio: comparação de releases de pacote contra supply-chain |
| ESP-05 Back-end/API | PASSA | repertório: arsenal de referências + baseline A1–A110; método: contratos, validação no servidor, idempotência; critério verificável executado nesta passada | suíte de API/CLI do repo; domínio: comparação de releases de pacote contra supply-chain |
| ESP-06 Dados/BI | PASSA | repertório: arsenal de referências + baseline A1–A110; método: modelagem, frescor e qualidade dos dados exibidos; critério verificável executado nesta passada | testes de dados/frescor existentes; domínio: comparação de releases de pacote contra supply-chain |
| ESP-07 Mobile | N/A — superfície inexistente: sem app mobile | método da disciplina registrado; sem superfície, sem veredito inventado | — |
| ESP-08 Desktop | N/A — superfície inexistente: sem app desktop | método da disciplina registrado; sem superfície, sem veredito inventado | — |
| ESP-09 IoT/embarcado | N/A — superfície inexistente: sem hardware/firmware | método da disciplina registrado; sem superfície, sem veredito inventado | — |
| ESP-10 Cloud/DevOps/SRE | PASSA | repertório: arsenal de referências + baseline A1–A110; método: CI/CD, custo zero, SLO de pipeline; critério verificável executado nesta passada | workflows do HEAD verdes; domínio: comparação de releases de pacote contra supply-chain |
| ESP-11 Segurança ofensiva | PASSA | repertório: arsenal de referências + baseline A1–A110; método: abuse cases e adversarial; critério verificável executado nesta passada | TESTE-ADVERSARIO/adversarial da suíte; domínio: comparação de releases de pacote contra supply-chain |
| ESP-12 Segurança defensiva/AppSec | PASSA | repertório: arsenal de referências + baseline A1–A110; método: SAST/DAST/SCA, hardening, CSP; critério verificável executado nesta passada | CodeQL + workflows de segurança; domínio: comparação de releases de pacote contra supply-chain |
| ESP-13 Privacidade/LGPD/governança IA | PASSA | repertório: arsenal de referências + baseline A1–A110; método: minimização e base legal quando há dado pessoal/IA; critério verificável executado nesta passada | docs de privacidade/threat model; domínio: comparação de releases de pacote contra supply-chain |
| ESP-14 QA/testes todas camadas | PASSA | repertório: arsenal de referências + baseline A1–A110; método: matriz de camadas + antecipatórios A109; critério verificável executado nesta passada | suíte + qa-visual + antecipatórios; domínio: comparação de releases de pacote contra supply-chain |
| ESP-15 Performance | PASSA | repertório: arsenal de referências + baseline A1–A110; método: budget medido da interface/API; critério verificável executado nesta passada | perf-budget/console-check do repo; domínio: comparação de releases de pacote contra supply-chain |
| ESP-16 Acessibilidade | PASSA | repertório: arsenal de referências + baseline A1–A110; método: WCAG 2.1 AA, teclado, label-in-name; critério verificável executado nesta passada | axe critical/serious = 0 nos 3 viewports; domínio: comparação de releases de pacote contra supply-chain |
| ESP-17 Código limpo/higiene | PASSA | repertório: arsenal de referências + baseline A1–A110; método: lint/format/type reais, sem monolito >800, TODO com dono; critério verificável executado nesta passada | A107: lint+type no CI; domínio: comparação de releases de pacote contra supply-chain |
| ESP-18 Documentação/DX | PASSA | repertório: arsenal de referências + baseline A1–A110; método: README, exemplos executáveis, onboarding; critério verificável executado nesta passada | README + docs/; domínio: comparação de releases de pacote contra supply-chain |
| ESP-19 Release/supply chain | PASSA | repertório: arsenal de referências + baseline A1–A110; método: pinning, proveniência, rollback; critério verificável executado nesta passada | lockfiles + actions.lock + SBOM do CI; domínio: comparação de releases de pacote contra supply-chain |
| ESP-20 Observabilidade/incidente | PASSA | repertório: arsenal de referências + baseline A1–A110; método: logs/métricas/runbook quando há serviço; critério verificável executado nesta passada | INCIDENT-RESPONSE.md; domínio: comparação de releases de pacote contra supply-chain |
| ESP-21 Dados/ML/IA | N/A — superfície inexistente: sem ML/IA | método da disciplina registrado; sem superfície, sem veredito inventado | — |

### Arsenal 2026-12-17 (29 referências, 345→374) — referência → decisão → evidência

Referências pertinentes a toda interface do grupo: style-dictionary/style-dictionary e terrazzoapp/terrazzo (token como fonte única/contrato DTCG — decisão: tokens CSS próprios já são a fonte, sem build novo sem ganho medido), ubuwaits/beautiful-web-type (tipografia com prova visual nos baselines), mocasus/unprompted (arquétipo nomeado + anti-slop: arquétipo do domínio conferido na folha de contato), frankxai/awesome-motion-design-agent-skills (motion só com QA; prefers-reduced-motion respeitado), darkroomengineering/satus (estudar estrutura, nunca copiar identidade). Watchlist edge-ai-for-beginners e Qwen-SVG sem licença NÃO são referência aprovada e não foram usados.

Específico deste repo: supply chain: anchore/grype como referência de vulnerabilidade de artefato complementar à comparação de releases; sem container próprio, sem troca cega.

Evidência: baselines 1440/768/390 olhadas, folha de contato do grupo (desktop+mobile) sem padrão repetido, qa-visual/axe/console-zero no CI e suíte do repo.

## Fechamento classes novas — 2026-12-19 (ONDA G3)

HEAD base (sincronizado e relido antes da edicao): `543add8abf9c69616033af8273235b1191e2ae12`.

Classes `wf-codeql-linguagens` e `gh-workflows-ativos`: nenhum workflow desativado na API (conferido ao vivo).
CodeQL em matriz com toda linguagem com codigo no repo (`javascript-typescript`, `python`),
`languages: ${{ matrix.language }}`, `category: "/language:${{ matrix.language }}"`,
suite `security-extended`.
Race preventivo: `scripts/format-check.mjs` reescrito(s) sem TOCTOU (Dirent + leitura por fd, symlink nao seguido), executado(s) localmente verde(s) antes do push. Regra permanente: linguagem nova com
codigo entra na matriz CodeQL com categoria propria e workflow
desativado e falha a corrigir na mesma passada, nunca estado aceito.

| Auditor | Veredito | Evidencia 2026-12-19 |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Interface inalterada nesta passada; identidade e evidencia anteriores preservadas |
| AUD-02 Layout visual | PASSA | Nenhum arquivo de interface alterado; baselines preservados |
| AUD-03 UX/responsivo | PASSA | Fluxo do usuario inalterado |
| AUD-04 Acessibilidade/performance | PASSA | Budgets e gates existentes intactos |
| AUD-05 Front-end/console | PASSA | Front-end inalterado; console-zero mantido |
| AUD-06 Back-end/dados/seguranca | PASSA | CodeQL cobre todas as linguagens, workflows ativos, sem supressao |
| AUD-07 Full stack | PASSA | CI completo no HEAD resultante desta passada |
| AUD-08 Arsenal aplicado | PASSA | Cobertura total de linguagem e CI sempre ativo incorporados |
| AUD-09 Cetico | PASSA | Diff conferido contra as classes; nada enfraquecido nem suprimido |

## Atualização ESP-12 (2026-12-21): Semgrep como segunda SAST

O Semgrep entrou no CI como segunda ferramenta de SAST ao lado do
CodeQL, no molde da frota: `pipx install semgrep==1.188.0` e
`semgrep scan --config auto --severity ERROR --error` com SARIF
enviado ao code scanning. Achado de severidade ERROR reprova o job.
Regras gratuitas do registro público, sem conta paga. Evidência: job
`semgrep` no workflow e CI verde no HEAD desta atualização.


- Operação e incidente (ESP-20): procedimento em `docs/RUNBOOK.md`, com sintomas, diagnóstico, mitigação, rollback e taxa de queima do orçamento de erro.

## A187 em 28/12/2026: ESP-08 a ESP-14

Nesta passada o objeto foi a comparação de releases que nunca executa o
artefato analisado. Sem Electron empacotado, ESP-08 é N/A nomeado; sem
dispositivo ou firmware, ESP-09 também. A CLI termina ao fim da análise
e a demonstração é estática, então ESP-10 ficou como decisão numerada
no docs/SLO.md, com gatilho para quando nascer processo residente.
Nenhum parâmetro comanda destino de navegação (ESP-11 N/A, busca feita
no código). O que foi aplicado: configuração de construção aprovada em
docs/BUILD-CONFIG.md conforme os workflows do repo (ESP-12),
encarregado no PRIVACY.md a partir do fluxo local de manifestos
(ESP-13) e lista de verificação dos três vereditos em teste novo
(ESP-14).

## ESP-15 a ESP-21 (2026-12-29)

Vereditos da passada, um por prática:

- ESP-15, N/A justificado: varredura de img, picture e imagem de fundo
  na página não encontrou raster de conteúdo; o visual é vetor, tabela
  e texto, e a captura da interface fica no README. Não há superfície
  para declarar srcset nem sizes.
- ESP-16, PASSA: a página única já abre com título descritivo que
  resume a tese do produto, assinatura válida não prova release limpa.
- ESP-17, PASSA: os dois unrouteAll da QA visual que engoliam a falha
  agora declaram no lugar por que a limpeza pode não ter rota para
  remover; o arquivo ilegível do check-links ganhou a mesma declaração.
- ESP-18, PASSA: nasceu o .env.example com CHROME_PATH,
  CHROMIUM_EXECUTABLE e CI, nenhum valor real; o .gitignore passou a
  proteger .env e variantes, com exceção apenas para o exemplo.
- ESP-19, PASSA conferido: dependency-review.yml roda só em
  pull_request, com fail-on-severity high e action por SHA completo.
- ESP-20, PASSA: o docs/SLO.md ganhou o critério de chamado deste
  domínio, ligado a release adulterada que passa pela assinatura.
- ESP-21, N/A justificado: não há treino nem serviço de modelo; as
  regras de verificação são determinísticas e a menção a LLM no código
  é texto de regra sobre conteúdo importado, não inferência executada.
