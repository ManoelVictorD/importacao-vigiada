# Auditoria especializada — ondas de design 2026-12-16

Registro por projeto dos vereditos AUD-01..AUD-09 (auditores especializados,
ordem do Manoel 2026-12-16 11:29–11:37: reprova e corrige na mesma passada,
tolerância zero). Evidência visual (screenshot antes/depois desktop, tablet
e mobile, olhados com rubrica) arquivada no workspace do programa
(`hidden_files/design-2026-12-16/importacao-vigiada/`).

## Onda 1 — erro corrigido em 2026-12-16

Erro: padrão repetido de IA, sem erro grosseiro na primeira tela
Correção: camada de personalidade onda 3 com motivo do domínio
Regressão: tests/design-personalidade.*

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | NÃO PASSA — onda 2/3 | Arquétipo ainda é o esqueleto repetido do acervo; personalidade distinta é a onda 2 (famílias gêmeas) e a elevação ao teto é a onda 3, com dono e contagem no registro de ondas. Não declarado impecável. |
| AUD-02 Layout visual | PASSA (onda 1) | Screenshot antes/depois nos 3 tamanhos olhado; asserções: sem sobreposição, sem fora de card, sem corte, overflow horizontal zero nos 3 tamanhos. |
| AUD-03 UX/responsivo | NÃO PASSA — onda 3 | Responsivo sem quebra após a correção, mas navegação/imersão próprias são a onda 3. |
| AUD-04 Acessibilidade/performance | PASSA (onda 1) | Sem violação nova introduzida; ferramentas do repo (axe/console) verdes no CI. |
| AUD-05 Front-end/console | PASSA (onda 1) | Console zero nos 3 tamanhos na captura pós-correção; regressão nomeada pelo erro real. |
| AUD-06 Back-end/dados/segurança | PASSA (onda 1) | Sem mudança de contrato/dado; suíte do repo verde. |
| AUD-07 Full stack | PASSA (onda 1) | Fluxo principal exercitado na captura; suíte verde. |
| AUD-08 Arsenal aplicado | NÃO PASSA — onda 3 | Elo referência→decisão→evidência entra com a direção de arte da onda 3. |
| AUD-09 Cético | PASSA (onda 1) | Re-captura pós-correção conferida contra o erro nomeado; nenhum PASSA acima sem evidência. |

## Fechamento ondas 1–3 — AUD-01/03/08 (16/12/2026)

Base auditada: HEAD `b0adf21` (relido ao vivo antes deste commit de
fechamento). Folha de contato comparativa nova das 86 interfaces
(desktop+mobile, folha 04) olhada item a item; vizinhos mais
parecidos e diferenciação em `docs/DESIGN.md`.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Motivo próprio (container vigiado) na folha de contato 04; vizinhos nomeados em `docs/DESIGN.md` com diferenciação de motivo/composição/cabeçalho; sem hero gradiente genérico nem emoji-iconografia como estrutura. |
| AUD-03 UX/responsivo | PASSA | Roteiro nos 3 viewports (carga, foco de teclado, rolagem e retorno): desktop: HTTP 200, 9 elementos interativos, foco de teclado em BUTTON:Release para revisão, overflow 0px, erros de console 0; tablet: HTTP 200, 9 elementos interativos, foco de teclado em BUTTON:Release para revisão, overflow 0px, erros de console 0; mobile: HTTP 200, 9 elementos interativos, foco de teclado em BUTTON:Release para revisão, overflow 0px, erros de console 0. Captura pós-correção: desktop: overflow 0px, erros de console 0; tablet: overflow 0px, erros de console 0; mobile: overflow 0px, erros de console 0. |
| AUD-08 Arsenal aplicado | PASSA | Cadeia referência→decisão→evidência em `docs/DESIGN.md` (baseline A92–A106, WCAG 2.2 AA, material do domínio; dashboard genérico rejeitado com motivo). |

## Fechamento 2026-12-17 — A107–A110 (matriz de cobertura e estudo)

Base: HEAD `{'branch': 'main', 'head': 'fb480eefe04ef77e481a67e04cacdfc0e4853f41'}` relido antes do push de fechamento.

### Matriz de cobertura — contemplado × inserido agora

| Superfície | Contemplado (já existia, preservado) | Inserido agora |
|---|---|---|
| Estados UI | vazio/erro reais da interface | carregando real (skeleton `role=status`) exercitado no navegador |
| QA visual | elevação visual anterior | `scripts/qa-visual.mjs` no CI: axe critical/serious, console zero, overflow 0 e screenshot/baseline 1440/768/390 |
| Código limpo A107 | lint/format existentes | typecheck real no CI, sem monolito >800, TODO órfão zero |
| Cobertura/estudo A108 | docs de design/auditoria | esta matriz + cadeia referência→decisão→evidência |
| Antecipatórios A109 | suíte unitária/integração | diferencial mesma-release, proveniência suspeita×limpa |
| Especialistas A110 | auditores AUD-01–09 | `docs/ESPECIALISTAS.md` ESP-01–21 |

### Cadeia referência → decisão → evidência

- Referência: arsenal de referências (design-resources-for-developers,
  awesome-design-systems, a11yproject), WCAG 2.1 AA e baseline A95/A107–A110.
- Decisão: preservar identidade (grade de papel, selo V, carimbo BLOQUEAR) e funcionalidade; corrigir
  contraste/overflow/label-in-name encontrados pelo axe; estados reais
  testados; nada de camada cosmética parametrizada.
- Evidência: baselines `tests/visual-baselines/{desktop,tablet,mobile}.png`
  olhadas nos 3 viewports, `qa-visual` verde local e no CI do HEAD de
  fechamento, suíte do repo e reauditoria mecânica (110 classes).

### Arsenal 2026-12-17 (29 referências, 345→374) — referência → decisão → evidência

Referências pertinentes a toda interface do grupo: style-dictionary/style-dictionary e terrazzoapp/terrazzo (token como fonte única/contrato DTCG — decisão: tokens CSS próprios já são a fonte, sem build novo sem ganho medido), ubuwaits/beautiful-web-type (tipografia com prova visual nos baselines), mocasus/unprompted (arquétipo nomeado + anti-slop: arquétipo do domínio conferido na folha de contato), frankxai/awesome-motion-design-agent-skills (motion só com QA; prefers-reduced-motion respeitado), darkroomengineering/satus (estudar estrutura, nunca copiar identidade). Watchlist edge-ai-for-beginners e Qwen-SVG sem licença NÃO são referência aprovada e não foram usados.

Específico deste repo: supply chain: anchore/grype como referência de vulnerabilidade de artefato complementar à comparação de releases; sem container próprio, sem troca cega.

Evidência: baselines 1440/768/390 olhadas, folha de contato do grupo (desktop+mobile) sem padrão repetido, qa-visual/axe/console-zero no CI e suíte do repo.

## Auditoria especializada — 2026-12-21 (AUD-02 layout / A149, Frente B)

Erro medido ao vivo nas Pages na auditoria das 05:30: overflow horizontal de 34px em 320px (bloco do título 112-354px) e CLS 0,108 no tablet.
Correção na mesma passada, na raiz: flex do topo com min-width:0, h1 com overflow-wrap e escala menor até 360px; skeleton de carregamento fora do fluxo (camada absoluta) para não deslocar as seções. Regressão nomeada
pelo erro em `tests/test_regressao_overflow_titulo_320.py`. Verificação local renderizada em
320/390/768/1024/1440px: overflowX=0 em todas as larguras, console
sem erro novo e screenshot da largura que falhou olhado. Suíte:
pytest 69 passed, 1 skipped; qa-visual OK (axe 0, console zero, diff mobile 1,219% dentro do teto); CLS local depois: desktop 0-0,084 intermitente, tablet 0, celular 0. Demais auditores mantidos conforme a base mecânica das
04:40, sem mudança nesta passada além do layout (e do CLS onde
nomeado).

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA (mantido) | Identidade preservada; correção só de largura/altura reservada, sem trocar composição. |
| AUD-02 Layout visual | PASSA | Overflow corrigido na raiz e provado overflowX=0 em 320/390/768/1024/1440px, screenshot da largura que falhou olhado. |
| AUD-03 UX/navegação/responsivo | PASSA (mantido) | Fluxo inalterado; conteúdo largo acessível por rolagem no próprio bloco focável onde aplicável. |
| AUD-04 Acessibilidade/performance | PASSA | Sem regressão de foco/contraste; CLS medido localmente onde nomeado acima, dentro de 0,1. |
| AUD-05 Front-end/console | PASSA (mantido) | Console sem erro novo na verificação local renderizada. |
| AUD-06 Back-end/API/dados/segurança | PASSA (mantido) | Nenhum contrato, dado ou superfície de segurança alterado. |
| AUD-07 Full-stack/contratos | PASSA (mantido) | Suíte local verde; nenhum contrato alterado. |
| AUD-08 Arsenal/referências | PASSA (mantido) | Referências e identidade registradas nas seções anteriores, preservadas. |
| AUD-09 Cético independente | PASSA (mantido) | Medição repetida após a correção na largura que falhou e nas demais; segunda verificação da auditoria das 05:30 confere o resultado publicado. |

## Auditoria especializada de 2026-12-23 (AUD-04, CLS do estado inicial)

Erro medido localmente servindo o snapshot, sem interceptação: CLS de
0,110 em 1024 px, acima do orçamento de 0,1, com a lista de regras, as
ações de download e o título das regras deslocando. Na remedição da
correção, o mesmo deslocamento apareceu em 1280 px com CLS de 0,107 e
em 1440 px com 0,084. Nas demais larguras o CLS era 0.

Causa provada: o cenário suspeito que abre com a página era
renderizado pelo JavaScript depois da primeira pintura. O veredito e
os oito achados expandiam a coluna do veredito sem espaço reservado e
empurravam tudo o que vinha abaixo. O esqueleto de carregamento já
estava fora do fluxo desde 21/12/2026 e não era a causa.

Correção na causa: o veredito BLOQUEAR, a pontuação e os oito achados
do cenário inicial foram pré-renderizados no HTML, idênticos ao que o
script re-renderiza ao abrir. Identidade visual e funcionalidade
preservadas. O conteúdo inicial está presente sem JavaScript: o texto
visível sem script passou de 1.444 para 3.803 caracteres. Regressão
nomeada pelo erro em `tests/test_regressao_cls_estado_inicial.py`.

Re-verificação local servindo a pasta da interface, nas dez larguras
da matriz (320, 390, 430, 768, 1024, 1280, 1440 e 1920 px, celular em
paisagem 844x390 e tablet em paisagem 1024x768): CLS de 0,000 em
todas, antes 0,110 em 1024 px, 0,107 em 1280 px e 0,084 em 1440 px.
Overflow horizontal zero em todas, axe sem violações critical ou
serious em 390, 768 e 1440 px e console sem erro.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-04 Acessibilidade e performance visual | PASSA | CLS local de 0,110 para 0,000 em 1024 px e 0,000 nas dez larguras; axe sem critical ou serious em 390, 768 e 1440 px. |
| AUD-02 Layout visual | PASSA | Overflow horizontal zero nas dez larguras; composição e identidade inalteradas. |
| AUD-05 Front-end e console | PASSA | Console sem erro na re-verificação; regressão `tests/test_regressao_cls_estado_inicial.py`. |
| AUD-09 Cético independente | PASSA | Remedição após a correção nas dez larguras, incluindo as que falhavam, com CLS de 0,000. |
