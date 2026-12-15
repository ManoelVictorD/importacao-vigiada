# Resposta a incidente — Importação Vigiada

1. **Quem age:** o mantenedor (Manoel Victor Duarte). Relato privado pelo
   canal do `SECURITY.md`.
2. **Conter:** se o defeito pode liberar release perigosa ou bloquear
   indevidamente, publicar correção e registrar no `CHANGELOG.md`; se houve
   segredo exposto, rotacionar a credencial antes de qualquer outra ação.
3. **Prazo:** achado crítico tratado em até 24h; alto em até 7 dias.
4. **Comunicar:** issue/nota de release descrevendo impacto e versão
   corrigida, sem detalhe de exploração antes da correção estar publicada.
5. **Registrar:** post-mortem curto no `THREAT-MODEL.md` e regra/teste de
   regressão novo para o vetor encontrado — achado vira trava.
