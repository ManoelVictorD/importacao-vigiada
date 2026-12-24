# Produto: Importação Vigiada: assinatura válida não prova release limpa



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## ESP-01 Produto: árvore de oportunidade e solução (OST)

North Star (definição registrada, sem telemetria afirmada): releases comparadas com carimbo LIBERAR, REVISAR ou BLOQUEAR antes da atualização entrar no projeto, definição registrada sem telemetria coletada hoje.

Oportunidades a partir da dor real:
- assinatura válida prova quem publicou, não que o conteúdo é limpo
- código novo executando na importação passa despercebido em diff grande
- binário novo ou domínio novo entra sem ninguém olhar
- atualização automática aplica a release comprometida antes da revisão humana

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| comparação entre release candidata e anterior com regras R01 a R13 e carimbo explicado em pt-BR | adotada | ataca o conteúdo, que é onde o ataque mora |
| confiar apenas em Trusted Publishing e Sigstore | descartada como critério único | foi exatamente o que falhou no caso pyxcp 0.31.1 |
| fixar versão e nunca atualizar dependência | descartada | troca risco de supply chain por vulnerabilidade conhecida sem correção |
| sandbox que executa a release para observar comportamento | adiada como complemento | executar código suspeito exige isolamento forte e não substitui leitura do diff |

Hipótese: carimbo explicado em linguagem simples faz o mantenedor parar a atualização suspeita mesmo com assinatura verde. Teste de suposição: apresentar o cenário suspeito padrão pyxcp a 5 desenvolvedores e registrar a decisão; limiar hipotético de 5 em 5 bloqueando e citando código na importação. Sem amostra coletada.

## ESP-01 Produto: Kano (hipótese, sem amostra)

Classificação hipotética de produto, sem questionário aplicado e sem coeficiente inventado. Regra: funcionalidade Obrigatória incompleta reprova o lançamento; Indiferente e Reversa só permanecem com a justificativa registrada na tabela.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| assinatura registrada mas nunca reduzindo a pontuação | Obrigatória | é a tese do produto; reduzir recria o buraco |
| detecção de código novo executando na importação | Obrigatória | é o vetor do caso que motivou o projeto |
| demo no navegador com connect-src none na CSP | Obrigatória | analisar manifesto não pode vazar manifesto |
| regras para .pth executável, binário novo e domínio novo | Unidimensional | cobertura de vetores cresce com cada regra bem calibrada |
| relatório em Markdown e JSON baixável | Unidimensional | evidência portátil para a decisão da equipe |
| cenários sintéticos prontos na demo | Atrativa | entende o carimbo em um minuto sem montar manifesto |
| explicação em pt-BR de cada regra acionada | Atrativa | decisão rápida sem traduzir jargão |
| CLI em Python além da demo web | Indiferente | quem usa terminal valoriza, quem usa demo nem percebe; justificado por automação |
| liberação automática quando a assinatura é válida | Reversa | anula o produto inteiro; proibido por desenho |
| executar o pacote candidato para testar | Reversa | rodaria o código suspeito na máquina de quem avalia; fora do escopo |

## ESP-01 Produto: CD3 (custo de atraso dividido pela duração)

Custo de atraso por semana em ordem de grandeza declarada como estimativa de produto (unidade relativa de 1 a 10), sem dado financeiro medido. Duração até resultado utilizável em semanas. Fila ordenada da maior para a menor razão.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas) | CD3 |
|---|---:|---:|---:|
| exportação do relatório para comentário de pull request | 7 | 1 | 7,00 |
| integração como etapa de CI com falha em BLOQUEAR | 9 | 2 | 4,50 |
| histórico de carimbos por pacote para ver tendência | 5 | 2 | 2,50 |
| regras equivalentes para ecossistema npm | 8 | 4 | 2,00 |
| detecção de typosquatting por nome parecido com pacote conhecido | 6 | 3 | 2,00 |

## ESP-01 Produto: pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas e a resposta de cada uma:

- Causa: falso BLOQUEAR repetido faz a equipe desligar a verificação. Resposta: sinal precoce: taxa de bloqueio em releases limpas conhecidas; mitigação: cenários de calibração e regra explicada; dono: mantenedor.
- Causa: ataque usa vetor fora das regras R01 a R13 e passa com LIBERAR. Resposta: mitigação: carimbo LIBERAR nunca promete segurança absoluta; decisão: nova regra entra na mesma passada ao conhecer vetor; dono: mantenedor.
- Causa: manifesto colado na demo contém dado interno e vaza por outra via. Resposta: mitigação: CSP sem conexão e processamento local declarados; dono: mantenedor.
- Causa: mantenedor confunde REVISAR com LIBERAR e atualiza mesmo assim. Resposta: mitigação: carimbo visual distinto e ação recomendada explícita; dono: mantenedor.
- Causa: release anterior já comprometida vira base limpa da comparação. Resposta: sinal precoce: alertar quando a base tem sinais próprios; dono: mantenedor.
