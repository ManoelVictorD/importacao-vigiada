# Runbook de operação: Importação Vigiada

Superfície: CLI em Python (`importacao-vigiada comparar`, `importacao-vigiada demo`) e demonstração estática no GitHub Pages que roda inteira no navegador com CSP `connect-src 'none'`. A análise e estática e local: nada e baixado, instalado ou executado.

Este runbook é o procedimento de incidente deste projeto (ESP-20,
observabilidade e incidente), derivado do README, dos workflows, de
`docs/SLO.md`, de `docs/ROLLBACK.md` e da resposta a incidente do
próprio repositório. O objetivo de disponibilidade e o orçamento de
erro estão em `docs/SLO.md`. Canário A49: nunca acessar.

## Sintomas e primeiros sinais

- Veredito errado: release perigosa liberada ou release limpa bloqueada sem motivo explicado.
- Demo fora do ar, tela branca ou erro no console.
- CLI falhando em manifesto válido ou aceitando manifesto hostil sem apontar o achado.

## Onde olhar: logs, métricas e health

- Actions: `uptime.yml` de hora em hora, `pages.yml`, `ci.yml`, `fuzz.yml` e `mutação.yml`.
- Local: `importacao-vigiada demo --cenario suspeita` e `importacao-vigiada comparar examples/anterior.json examples/nova-suspeita.json`, com o veredito esperado dos exemplos.
- Regras: testes em `tests/test_regras.py`; ameacas e decisoes em `THREAT-MODEL.md`.
- Alerta nunca fecha por silêncio: só fecha com a recuperação
  verificada ao vivo, do mesmo jeito que quem usa veria.

## Diagnóstico passo a passo

1. Reproduza com os exemplos versionados em `examples/` e confira LIBERAR, REVISAR ou BLOQUEAR contra o esperado.
2. Se o veredito erra, isole a regra em `tests/test_regras.py` com o par positivo e negativo do caso.
3. Se a demo falha, confira o ultimo `pages.yml` verde e o console; a CSP não deve ser afrouxada para depurar.
4. Registre HEAD, comando exato e veredito obtido e esperado.

## Mitigação

- Veredito perigoso já publicado: corrija a regra, adicione o caso como teste de regressão e registre no `CHANGELOG.md`.
- Publicação quebrada: rollback para a última versão boa.
- Nunca libere release por exceção manual sem regra e teste que a sustentem.
- Contenha antes de corrigir a causa: serviço de pé com a última
  versão boa vale mais que diagnóstico rápido com o serviço fora.

## Rollback

O procedimento completo está em `docs/ROLLBACK.md`. Resumo de
incidente: identifique a última release ou tag boa, restaure o
artefato dela sem tocar dado de usuário, verifique a superfície ao
vivo e a suíte verde, e só entao investigue a versão quebrada fora
do ar. Rollback não é correção: a causa volta como item rastreado
com teste de regressão antes de republicar.

## Alerta por taxa de queima do orçamento de erro

O orçamento de erro mensal é o de `docs/SLO.md`. Taxa de queima de
14,4x em janela de 1 h com confirmação de 5 min é página imediata:
o orçamento do mês acaba em cerca de 2 dias nesse ritmo. Taxa de
6x em janela de 6 h com confirmação de 30 min é alerta no mesmo
dia: o orçamento acaba em cerca de 5 dias. Queima lenta abaixo
disso entra como item rastreado com dono e prazo, nunca como ruído
ignorado.

## Escalação

Mantenedor Manoel Victor Duarte. Segurança pelo relato privado do GitHub ou pelo contato em `SECURITY.md`, com resposta inicial em até 7 dias; nunca issue pública com detalhe de exploração.

## Pós-incidente

Registre linha do tempo, causa raiz, impacto e a correção com teste
de regressão que reprova sem ela. Atualize `CHANGELOG.md` quando o
comportamento publicado mudou e este runbook quando o procedimento
aprendido for diferente do escrito. Feche só com a recuperação
verificada ao vivo e a suíte verde no HEAD final.
