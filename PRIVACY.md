# Privacidade — Importação Vigiada — assinatura válida não prova release limpa

- **Telemetria de terceiros: nenhuma.** Sem analytics, pixel ou fonte
  externa rastreável na demonstração.
- **Dado local fica local.** O que a interface guarda no navegador
  (localStorage/IndexedDB, quando usa) serve só ao funcionamento no
  próprio dispositivo, com expiração e caminho de apagar/exportar na
  própria interface quando há dado do usuário.
- **Minimização:** só o campo necessário à tarefa; nada de CPF, senha
  ou dado sensível em log, URL ou armazenamento em claro.
- **Base legal e finalidade:** execução da tarefa pedida pelo usuário;
  nenhum compartilhamento com terceiros além do serviço que o próprio
  usuário configurar explicitamente.
- **Direitos:** apagar os dados locais do navegador encerra o
  tratamento local; dúvidas pelo canal do SECURITY.md.

## Registro de tratamento (LGPD, ESP-13)
- Finalidade: executar a tarefa pedida pelo usuário neste produto.
- Base legal: execução de contrato/legítimo interesse conforme o uso;
  dado sensível só com base legal específica declarada na interface.
- Retenção: dado local expira/apaga pelo próprio usuário; sem cópia
  em servidor além do que o serviço configurado por ele exigir.
- Direitos: acesso, correção, exportação e eliminação pelo canal do
  SECURITY.md; encarregado/DPO responde por esse canal.
- IA Aplicada: quando houver modelo/IA, a interface declara uso,
  limites e revisão humana para decisão sobre pessoa.

## Encarregado pelo tratamento (artigo 41 da LGPD, A187 em 28/12/2026)

Fluxo real deste projeto: manifestos e arquivos da release lidos como dado na máquina de quem analisa, sem execução do artefato e sem envio para fora. O papel de encarregado pelo
tratamento, para comunicação com titulares e com a ANPD sobre este
projeto, é exercido pelo mantenedor do repositório pelo canal já
existente: o e-mail victorduarterabelo@gmail.com já divulgado no SECURITY.md ou o relato privado do GitHub neste repositório. Nenhuma pessoa nova nem canal novo foi
inventado para este registro. Pedido de titular deve trazer só o
necessário para localizar o dado no aparelho ou no conjunto público,
sem anexar documento nem dado de terceiro.
