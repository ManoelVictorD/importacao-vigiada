# SLO e recuperação — Importação Vigiada — assinatura válida não prova release limpa

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Encerramento gracioso (ESP-10, A187 em 28/12/2026)

Decisão fundamentada de ausência: este repo é CLI Python de execução curta e demonstração estática, sem processo residente. Números
próprios conferidos nesta passada: 0 processos servidor de longa duração,
0 conexões aceitas para drenar, 8 arquivos em src/ e
14 workflows. Sem processo residente não há SIGTERM para
tratar nem conexão em andamento para concluir, por isso handler seria
código morto. Gatilho de revisão: ao nascer servidor, daemon, worker ou
transporte residente, o encerramento gracioso com parada de aceite,
drenagem e prazo declarado entra no mesmo commit que cria o processo,
com teste executável do sinal.

## Quando chamar uma pessoa (ESP-20, 2026-12-29)

O chamado a uma pessoa exige o trio completo ao mesmo tempo: pressa
real, gesto possível na hora e dano que alguém de fora enxerga. Aqui,
o trio se fecha quando uma release com assinatura válida mas conteúdo
trocado atravessa a vigia e pode ser instalada por quem confia nela;
quando a conferência de integridade passa a aprovar tudo, inclusive a
fixture adulterada dos testes; ou quando a origem de um artefato some
do registro e ninguém consegue dizer de onde ele veio. Atraso de
espelho, fila de CI e aviso informativo de dependência não chamam
ninguém: viram registro para a próxima revisão, porque transformar
rotina em alarme ensina a equipe a ignorar o alarme de verdade.
