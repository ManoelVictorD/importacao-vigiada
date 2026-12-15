# Modelo de ameaças — Importação Vigiada

## Ativos

1. **A máquina de quem atualiza** — o ativo principal: release comprometida
   executa código com os privilégios de quem instala/importa.
2. **A integridade da decisão** — veredito adulterado libera o que deveria
   bloquear.
3. **O repositório e a demo publicada** — cadeia de suprimentos.

## Fronteiras de confiança

- Todo artefato/manifesto analisado é **entrada não confiável** — inclusive
  (principalmente) o que parece assinado e legítimo. Conteúdo analisado é
  dado, nunca código: nada é executado, importado ou extraído para o disco.
- Não há backend, conta, banco nem chamada externa: a fronteira é a própria
  máquina (CLI) ou a aba do navegador (demo).

## Caso de referência

pyxcp 0.31.1 (09/12/2026): release assinada pelo workflow legítimo do PyPI
executando código malicioso na importação. Lição incorporada como desenho:
assinatura prova origem, não limpeza — ela nunca reduz a pontuação, e o
workflow sem revisor/ambiente protegido é achado próprio (R05).

## Ameaças e mitigações (OWASP Top 10:2025, recorte aplicável)

| Ameaça | Mitigação |
| --- | --- |
| Release comprometida com assinatura válida (A03 Supply Chain, A08 Integridade) | Comparação de conteúdo release × anterior (R01–R13); assinatura nunca subtrai pontuação |
| Código executando na importação/instalação | R02 (`__init__.py` via AST), R01 (`.pth`), R07 (build), R08 (sitecustomize) |
| Exfiltração para domínio/IP novo | R04 (diff de domínios, IP literal crítico) |
| Binário opaco escondendo payload | R03 (extensão e magic bytes) |
| Ofuscação escondendo payload do diff | R09 (base64 longo, `chr()` em sequência), R10 (chamadas perigosas novas) |
| Roubo de credencial da máquina/CI | R11 (caminho de credencial), R10 (`os.environ` novo) |
| Workflow de publicação comprometido | R05 (sem revisor/proteção, ref mutável, publicador/origem trocados, `pull_request_target`, `write-all`) |
| Artefato analisado atacando o analisador (zip slip, bomba de descompressão, link) | Leitura em memória com limites, rejeição de `..`/absoluto/link; teste de traversal e de link em tar |
| XSS via manifesto na demo/relatório HTML | Demo só usa `textContent`; HTML exportado escapado com CSP `default-src 'none'` |
| Segredo vazado no repositório | Gitleaks histórico completo + trava A51, TruffleHog verificado, secret scanning + push protection, pre-commit |
| Cadeia de suprimentos deste repo | `uv.lock`, pip-audit, Trivy, Socket Firewall, Dependabot com cooldown, Actions por SHA + `actions.lock`, zizmor, Scorecard, Dependency Review |
| Site publicado vulnerável | ZAP DAST semanal, `security.txt`, console silencioso (A39), frame-buster, CSP sem `frame-ancestors` em meta |

## Cobertura por catálogo (A57–A64)

- **A57 catálogo de ameaças:** superfície = CLI local + demo estática +
  artefato não confiável; ameaças mapeadas na tabela acima, sem declarar
  cobertura absoluta.
- **A58 nível de garantia:** ferramenta local sem conta/dado pessoal;
  controles proporcionais (validação de entrada, limites, escape).
- **A59 LLM/agente:** nenhum modelo no núcleo; manifesto é dado, nunca
  instrução — texto do artefato não comanda a ferramenta.
- **A60 KEV/ameaça nova:** pacote malicioso novo entra como regra/teste de
  regressão na mesma passada em que for identificado.
- **A61 SLSA/proveniência:** a ferramenta registra workflow/assinatura da
  release analisada; este repo usa Actions por SHA + `actions.lock`.
- **A62 superfícies:** sem servidor, sem banco, sem container, sem PWA —
  N/A por superfície inexistente, registrado abaixo.
- **A63 fator humano:** veredito REVISAR exige pessoa; explicação em pt-BR
  com o que mudou, por que importa e o que fazer.
- **A64 resposta exercitada:** `INCIDENT-RESPONSE.md` com quem, conter,
  prazo, comunicar e registrar; achado vira regra/teste.

## Canário de detecção (A49)

<!-- canário A49: URL de detecção plantada; nunca acessar -->
Canário de detecção (A49): https://canarytokens.com/CANARIO_A49_URL

A URL acima é um tripwire: se for acessada, o mantenedor é alertado.
Nunca acesse a URL do canário para testar.

## Fora de escopo / não aplicável

- Container: não há imagem Docker (CLI + site estático).
- Autenticação/autorização, banco de dados, RLS: não há contas nem backend.
- PWA/service worker: não é PWA; nada é cacheado além do navegador.
- Domínio próprio: demo no `github.io` padrão.
- Download de pacote: fora de escopo por desenho — baixar release suspeita
  é o erro que a ferramenta evita.

## Resposta a incidente

Ver `INCIDENT-RESPONSE.md`. Relato privado: ver `SECURITY.md`.
