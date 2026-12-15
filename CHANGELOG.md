# Changelog — Importação Vigiada

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
versionamento [SemVer](https://semver.org/lang/pt-BR/).

## [1.0.0] — 2026-12-15

### Adicionado

- Comparação estática local entre release anterior e nova (manifesto JSON,
  diretório, `.zip`/`.whl`, `.tar.gz` em memória, sem executar nada).
- Regras R01–R13: `.pth` executável, código na importação, binário novo,
  domínio/IP novo, workflow sem revisor/proteção e ref mutável, build e
  entry points, ofuscação, chamada perigosa, caminho de credencial, mesma
  versão com conteúdo diferente, hash divergente e dependência nova
  (URL direta é crítico). Assinatura nunca reduz a pontuação.
- Veredito LIBERAR/REVISAR/BLOQUEAR explicado em pt-BR (o que mudou, por
  que importa, o que fazer), relatórios em texto, Markdown, JSON e HTML.
- CLI com portão de CI (`--falhar-se-bloquear` sai com código 2), cenários
  sintéticos inertes no padrão do caso pyxcp 0.31.1 (09/12/2026) e demo no
  GitHub Pages 100% local (CSP `connect-src 'none'`).
