# Segurança — Importação Vigiada

## Relatar uma vulnerabilidade

Use o **relato privado de vulnerabilidades** do GitHub neste repositório
(aba *Security* → *Report a vulnerability*) ou escreva para
victorduarterabelo@gmail.com. Não abra issue pública com detalhe de
exploração antes da correção. Resposta inicial em até 7 dias.

## O que este projeto promete

- **Nada analisado é executado.** O artefato comparado é lido como dado:
  manifesto JSON, diretório, `.zip`/`.whl` ou `.tar.gz` em memória, com
  limites de tamanho/quantidade e rejeição de caminho que escape do pacote.
  Código Python é lido com `ast.parse`, nunca importado.
- **Nada sai da máquina.** O núcleo não importa módulo de rede e a demo não
  usa API de rede (CSP `connect-src 'none'`) — provado por teste e CI.
- **Exemplos sintéticos e inertes.** Os cenários reproduzem o padrão do
  caso pyxcp 0.31.1 (09/12/2026) com domínio `.invalid` e comandos
  fictícios. Nenhum pacote malicioso real é baixado, guardado ou executado.
- **Sem segredos e sem dependências de runtime.** Só biblioteca padrão;
  dependências de desenvolvimento auditadas (pip-audit, Trivy, Socket
  Firewall, Dependabot com cooldown) e Actions fixadas por SHA com
  `actions.lock`.

## O que ele não faz

Não baixa, não instala e não executa o pacote analisado; não acessa registro
de pacotes; não tem contas, backend nem telemetria. LIBERAR significa
"nenhuma mudança de risco conhecida nesta comparação" — não é garantia de
limpeza absoluta.
