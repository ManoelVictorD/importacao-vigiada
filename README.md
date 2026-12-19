# Importação Vigiada — assinatura válida não prova release limpa

> Compare a release nova de um pacote com a anterior e receba o carimbo —
> **LIBERAR, REVISAR ou BLOQUEAR** — explicado em pt-BR, antes de a
> atualização entrar no seu projeto.

**Demo ao vivo:** https://manoelvictord.github.io/importacao-vigiada/
(roda inteira no navegador; a CSP da página impõe `connect-src 'none'`)

## Captura de tela

![Captura de tela da interface do projeto](tests/visual-baselines/desktop.png)

## A dor

Em 09/12/2026, o **pyxcp 0.31.1** saiu no PyPI **assinado pelo workflow
legítimo** do projeto — e executava código malicioso já na importação.
Quem conferiu a assinatura viu tudo verde. Quem comparou o conteúdo com a
release anterior veria o código novo rodando no `import`, sem revisor e sem
ambiente protegido de publicação.

Assinatura (Trusted Publishing, Sigstore) prova **quem** publicou. Não prova
que o **conteúdo** é limpo, nem que alguém olhou o que subiu. A Importação
Vigiada fecha esse buraco: ela compara a release candidata com a anterior —
arquivos, código, domínios, binários e o caminho de publicação — e bloqueia
a atualização explicando o porquê, em linguagem simples.

## O que ela compara

- **Código executando na importação** — chamada nova no nível do
  `__init__.py` (rede, processo, `eval`/`exec`) é crítico (R02).
- **Arquivo `.pth` executável** e `sitecustomize`/`usercustomize` — rodam
  sozinhos na inicialização do Python (R01, R08).
- **Binário novo ou alterado** — não se lê em diff (R03).
- **Domínio ou IP novo** no código — destino típico de exfiltração (R04).
- **Workflow de publicação** — sem revisor e sem ambiente protegido,
  referência mutável (tag/branch em vez de SHA), publicador ou repositório
  trocados, `pull_request_target`, `write-all` (R05).
- **Build e entry points novos**, ofuscação (base64 longo, `chr()` em
  sequência), chamada perigosa nova, leitura de caminho de credencial
  (`~/.ssh`, `.aws`), mesma versão com conteúdo diferente, hash divergente,
  dependência nova — e dependência por URL direta é crítico (R07–R13).

A assinatura é registrada no relatório, mas **nunca reduz a pontuação**:
release assinada e verificada com código novo na importação continua
bloqueada. É exatamente o caso que motivou o projeto.

## Como usar

### No navegador (sem instalar nada)

Abra a demo, escolha um cenário sintético (suspeita no padrão pyxcp, para
revisão, limpa) ou cole os manifestos JSON das duas releases e compare.
Baixe o relatório em Markdown ou JSON.

### No terminal (Python 3.12+)

```bash
pip install .            # ou: uv sync --extra dev
importacao-vigiada demo --cenario suspeita
importacao-vigiada comparar examples/anterior.json examples/nova-suspeita.json
importacao-vigiada comparar anterior.json nova.json --falhar-se-bloquear   # portão de CI: sai 2 se bloquear
importacao-vigiada comparar ./release-anterior ./release-nova --formato md -o relatorio.md
importacao-vigiada regras
```

Entradas aceitas: manifesto JSON (formato abaixo), diretório local,
`.zip`/`.whl` e `.tar.gz` — tudo lido **localmente, em memória, sem extrair
para o disco e sem executar nada** do artefato analisado.

### Formato do manifesto

```json
{
  "pacote": "biblioteca-exemplo",
  "versao": "1.4.1",
  "workflow": {
    "repositorio": "exemplo/biblioteca-exemplo",
    "ref": "<sha completo de 40 hex>",
    "gatilho": "push",
    "permissoes": "contents: read, id-token: write",
    "revisor": "mantenedora-exemplo",
    "ambiente_protegido": true,
    "publicador": "workflow-publicacao"
  },
  "assinatura": { "presente": true, "verificada": true },
  "metadados": { "autor": "Equipe Exemplo", "dependencias": [] },
  "arquivos": [
    { "caminho": "biblioteca_exemplo/__init__.py", "conteudo": "..." }
  ]
}
```

Os exemplos em `examples/` são **sintéticos e inertes** (domínio
`.invalid`, comandos fictícios): reproduzem o padrão do caso real sem
conter pacote malicioso de verdade.

## Limites honestos

- **Ela não baixa nem instala pacote.** Você traz o artefato/manifesto; ela
  analisa estaticamente. Baixar release suspeita para "testar" é o erro que
  ela existe para evitar.
- **Regra não é prova de limpeza.** LIBERAR significa "nenhuma mudança de
  risco conhecida nesta comparação", não "seguro para sempre". Continue
  comparando cada release e guarde o relatório.
- **Ela não substitui** assinatura, quarentena do registro, cooldown de
  dependência nem revisão humana — ela é o portão que junta esses sinais e
  explica a decisão.

## Privacidade e segurança

- Zero dependências de runtime (só biblioteca padrão do Python).
- Zero import de rede no núcleo e zero API de rede na demo — provado por
  teste automatizado e por job de CI; CSP da demo com `connect-src 'none'`.
- Código analisado nunca é executado, importado ou extraído para o disco:
  leitura em memória com limites de tamanho/quantidade e rejeição de
  caminho que escape do pacote (`..`, absoluto, link simbólico).
- Matriz de testes por camada: [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md).
  Arquitetura: [docs/architecture.md](docs/architecture.md).
  Ameaças: [THREAT-MODEL.md](THREAT-MODEL.md) ·
  Incidente: [INCIDENT-RESPONSE.md](INCIDENT-RESPONSE.md) ·
  Relato: [SECURITY.md](SECURITY.md).

<!-- canário A49: URL de detecção plantada; nunca acessar -->
Canário de detecção (A49): https://canarytokens.com/CANARIO_A49_URL

## Próximos passos / Roadmap

- Coletor de manifesto a partir dos metadados públicos do PyPI (PEP 740
  attestations) sem baixar o artefato.
- Regras para ecossistema npm (scripts de instalação, binários `.node`).
- Modo de observação contínua: comparar automaticamente cada release nova
  dos pacotes fixados e abrir issue com o relatório quando bloquear.

## Licença

MIT — ver [LICENSE](LICENSE).
