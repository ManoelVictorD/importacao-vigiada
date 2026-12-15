"""Regras de detecção: compara a release nova com a anterior, estaticamente.

Princípio central (caso pyxcp 0.31.1, 09/12/2026): uma release pode sair
assinada pelo workflow legítimo do PyPI e mesmo assim executar código
malicioso na importação. Por isso a assinatura nunca reduz a pontuação —
o que decide é o que mudou no conteúdo e no caminho de publicação.

Nada aqui executa, importa ou baixa o código analisado. O código Python é
lido com ``ast.parse`` (árvore sintática) e expressões regulares sobre texto.
"""

from __future__ import annotations

import ast
import re
from urllib.parse import urlparse

from .modelos import Achado, Release, Veredito

EXTENSOES_BINARIAS = {".so", ".dll", ".dylib", ".exe", ".pyd", ".node", ".class", ".jar"}
ARQUIVOS_DE_INSTALACAO = {
    "setup.py",
    "setup.cfg",
    "pyproject.toml",
    "sitecustomize.py",
    "usercustomize.py",
}
DOMINIOS_CONHECIDOS = {
    "pypi.org",
    "files.pythonhosted.org",
    "github.com",
    "raw.githubusercontent.com",
    "objects.githubusercontent.com",
    "readthedocs.io",
    "docs.python.org",
}
PADRAO_URL = re.compile(r"https?://[^\s\"'<>)\]]+")
PADRAO_IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
PADRAO_BASE64_LONGO = re.compile(r"[A-Za-z0-9+/=]{120,}")

# Chamadas que, aparecendo em arquivo novo/alterado, merecem explicação.
CHAMADAS_PERIGOSAS = {
    "os.system": ("executa comando do sistema operacional", "critico"),
    "subprocess.Popen": ("inicia processo externo", "alto"),
    "subprocess.run": ("inicia processo externo", "alto"),
    "subprocess.call": ("inicia processo externo", "alto"),
    "eval": ("executa texto como código", "critico"),
    "exec": ("executa texto como código", "critico"),
    "compile": ("compila texto em código executável", "medio"),
    "__import__": ("importa módulo por nome montado em tempo de execução", "medio"),
    "importlib.import_module": ("importa módulo por nome montado em tempo de execução", "medio"),
    "socket.socket": ("abre conexão de rede crua", "alto"),
    "socket.create_connection": ("abre conexão de rede crua", "alto"),
    "urllib.request.urlopen": ("baixa conteúdo da rede", "alto"),
    "requests.post": ("envia dados para a rede", "alto"),
    "requests.get": ("baixa conteúdo da rede", "medio"),
    "httpx.post": ("envia dados para a rede", "alto"),
    "base64.b64decode": ("decodifica conteúdo escondido em base64", "medio"),
    "codecs.decode": ("decodifica conteúdo escondido", "medio"),
    "marshal.loads": ("desserializa código Python embutido", "critico"),
    "pickle.loads": ("desserializa objeto que pode executar código", "critico"),
    "os.environ": ("lê variáveis de ambiente (onde moram segredos de CI)", "medio"),
    "ctypes.CDLL": ("carrega biblioteca nativa arbitrária", "alto"),
}

CAMINHOS_SENSIVEIS = (".ssh", ".aws", ".gnupg", ".netrc", "id_rsa", "credentials")


def _extensao(caminho: str) -> str:
    nome = caminho.rsplit("/", 1)[-1]
    return "." + nome.rsplit(".", 1)[-1].lower() if "." in nome else ""


def _nome(caminho: str) -> str:
    return caminho.rsplit("/", 1)[-1]


def dominios_do_texto(texto: str) -> set[str]:
    dominios: set[str] = set()
    for url in PADRAO_URL.findall(texto):
        host = urlparse(url.rstrip(".,;")).hostname
        if host:
            dominios.add(host.lower())
    return dominios


def _chamadas_no_codigo(texto: str) -> set[str]:
    """Nomes de chamadas presentes no código, via AST (sem executar nada)."""
    try:
        arvore = ast.parse(texto)
    except (SyntaxError, ValueError):
        return set()
    nomes: set[str] = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Call):
            partes: list[str] = []
            atual: ast.expr = no.func
            while isinstance(atual, ast.Attribute):
                partes.append(atual.attr)
                atual = atual.value
            if isinstance(atual, ast.Name):
                partes.append(atual.id)
                nomes.add(".".join(reversed(partes)))
        elif isinstance(no, ast.Attribute):
            # os.environ aparece como atributo, não como chamada.
            if isinstance(no.value, ast.Name) and no.value.id == "os" and no.attr == "environ":
                nomes.add("os.environ")
    return nomes


def _chamadas_no_topo(texto: str) -> set[str]:
    """Chamadas executadas já na importação (nível superior do módulo)."""
    try:
        arvore = ast.parse(texto)
    except (SyntaxError, ValueError):
        return set()
    nomes: set[str] = set()
    for no in arvore.body:
        if isinstance(no, (ast.Expr, ast.Assign, ast.AnnAssign)):
            for sub in ast.walk(no):
                if isinstance(sub, ast.Call):
                    partes: list[str] = []
                    atual: ast.expr = sub.func
                    while isinstance(atual, ast.Attribute):
                        partes.append(atual.attr)
                        atual = atual.value
                    if isinstance(atual, ast.Name):
                        partes.append(atual.id)
                        nomes.add(".".join(reversed(partes)))
    return nomes


def _achado(regra, severidade, titulo, mudou, importa, fazer, arquivo=""):
    return Achado(regra, severidade, titulo, mudou, importa, fazer, arquivo)


def comparar(anterior: Release, nova: Release) -> Veredito:
    """Compara duas releases e devolve o veredito com achados explicados."""
    novos = sorted(nova.caminhos() - anterior.caminhos())
    removidos = sorted(anterior.caminhos() - nova.caminhos())
    alterados = sorted(
        c
        for c in nova.caminhos() & anterior.caminhos()
        if nova.arquivos[c].sha256 != anterior.arquivos[c].sha256
    )
    veredito = Veredito(
        pacote=nova.pacote,
        versao_anterior=anterior.versao,
        versao_nova=nova.versao,
        arquivos_novos=novos,
        arquivos_alterados=alterados,
        arquivos_removidos=removidos,
        assinatura_presente=bool(nova.assinatura.get("presente")),
        assinatura_verificada=bool(nova.assinatura.get("verificada")),
    )
    achados: list[Achado] = []
    tocados = novos + alterados

    _regra_mesma_versao(anterior, nova, tocados, achados)
    _regra_integridade(nova, achados)
    for caminho in tocados:
        arquivo = nova.arquivos[caminho]
        eh_novo = caminho in novos
        _regra_pth(caminho, arquivo, eh_novo, achados)
        _regra_binario(caminho, arquivo, eh_novo, achados)
        _regra_instalacao(caminho, arquivo, eh_novo, achados)
        if _extensao(caminho) == ".py":
            _regra_codigo(caminho, arquivo, anterior, eh_novo, achados)
        _regra_ofuscacao(caminho, arquivo, anterior, achados)
        _regra_caminhos_sensiveis(caminho, arquivo, anterior, achados)
    _regra_dominios(anterior, nova, tocados, achados)
    _regra_workflow(anterior, nova, achados)
    _regra_metadados(anterior, nova, achados)
    _regra_volume(novos, removidos, anterior, achados)

    ordem = {"critico": 0, "alto": 1, "medio": 2, "baixo": 3}
    veredito.achados = sorted(achados, key=lambda a: (ordem[a.severidade], a.regra, a.arquivo))
    return veredito


def _regra_mesma_versao(anterior, nova, tocados, achados):
    if anterior.versao == nova.versao and tocados:
        achados.append(
            _achado(
                "R12",
                "critico",
                "Mesma versão, conteúdo diferente",
                f"A versão {nova.versao} já existia e o conteúdo mudou em "
                f"{len(tocados)} arquivo(s).",
                "Reupload da mesma versão troca o código sem mudar o número que "
                "todo mundo confere; quem já instalou e quem instala agora rodam "
                "códigos diferentes com o mesmo nome.",
                "Bloqueie, fixe o hash conhecido e cobre explicação do mantenedor.",
            )
        )


def _regra_integridade(nova, achados):
    for caminho, arquivo in sorted(nova.arquivos.items()):
        if arquivo.sha256_declarado and arquivo.sha256_declarado.lower() != arquivo.sha256:
            achados.append(
                _achado(
                    "R12",
                    "critico",
                    "Hash declarado não confere com o conteúdo",
                    f"O sha256 declarado de {caminho} difere do sha256 calculado.",
                    "Ou o artefato foi adulterado no caminho, ou o manifesto mente; "
                    "nos dois casos o conteúdo não é o que foi anunciado.",
                    "Bloqueie e baixe de novo por canal oficial conferindo o hash.",
                    caminho,
                )
            )


def _regra_pth(caminho, arquivo, eh_novo, achados):
    if _extensao(caminho) != ".pth":
        return
    linhas_executaveis = [
        linha.strip()
        for linha in arquivo.texto.splitlines()
        if linha.strip().startswith(("import ", "import\t"))
    ]
    if linhas_executaveis:
        achados.append(
            _achado(
                "R01",
                "critico",
                "Arquivo .pth executando código na inicialização",
                f"{'Novo arquivo' if eh_novo else 'Arquivo alterado'} {caminho} com "
                f"linha de import executável: {linhas_executaveis[0][:80]}",
                "Arquivos .pth com linha 'import' rodam em toda inicialização do "
                "Python, antes de qualquer código seu — é o esconderijo clássico "
                "de pacote malicioso.",
                "Bloqueie a atualização e não instale; se já instalou, remova o "
                ".pth e audite a máquina.",
                caminho,
            )
        )
    elif eh_novo:
        achados.append(
            _achado(
                "R01",
                "medio",
                "Novo arquivo .pth",
                f"Novo arquivo {caminho} (só caminhos, sem import).",
                ".pth novo muda o caminho de importação do Python; pode ser "
                "legítimo, mas é incomum e merece olho humano.",
                "Confira se o caminho apontado é o esperado do pacote.",
                caminho,
            )
        )


def _regra_binario(caminho, arquivo, eh_novo, achados):
    if _extensao(caminho) in EXTENSOES_BINARIAS or arquivo.eh_binario:
        if eh_novo:
            achados.append(
                _achado(
                    "R03",
                    "alto",
                    "Binário novo na release",
                    f"Novo arquivo binário {caminho} ({arquivo.tamanho} bytes).",
                    "Binário não se lê em diff: código nativo novo pode fazer "
                    "qualquer coisa sem aparecer na revisão de código-fonte.",
                    "Exija a fonte e a receita de build reproduzível, ou bloqueie.",
                    caminho,
                )
            )
        else:
            achados.append(
                _achado(
                    "R03",
                    "medio",
                    "Binário alterado",
                    f"Binário {caminho} mudou de conteúdo.",
                    "Mudança em binário sem mudança correspondente na fonte é "
                    "sinal de build adulterado.",
                    "Compare com build reproduzível a partir da fonte pública.",
                    caminho,
                )
            )


def _regra_instalacao(caminho, arquivo, eh_novo, achados):
    nome = _nome(caminho)
    if nome in ("sitecustomize.py", "usercustomize.py"):
        achados.append(
            _achado(
                "R08",
                "critico",
                "Módulo de inicialização automática do Python",
                f"{'Novo' if eh_novo else 'Alterado'}: {caminho}.",
                "sitecustomize/usercustomize rodam sozinhos em toda inicialização "
                "do interpretador; pacote comum não tem por que trazer um.",
                "Bloqueie a atualização.",
                caminho,
            )
        )
        return
    if nome in ARQUIVOS_DE_INSTALACAO and eh_novo:
        achados.append(
            _achado(
                "R07",
                "alto",
                "Novo arquivo de instalação/build",
                f"Novo {caminho}.",
                "Código de build roda na instalação, com os privilégios de quem "
                "instala, antes de qualquer import.",
                "Leia o arquivo inteiro antes de aprovar.",
                caminho,
            )
        )
    if nome == "pyproject.toml":
        texto = arquivo.texto
        if "console_scripts" in texto or "[project.scripts]" in texto:
            achados.append(
                _achado(
                    "R07",
                    "medio",
                    "Entry point de comando declarado",
                    f"{caminho} declara comando de terminal (console_scripts).",
                    "Comando novo no PATH pode sombrear ferramenta conhecida.",
                    "Confira o nome do comando e para onde ele aponta.",
                    caminho,
                )
            )


def _regra_codigo(caminho, arquivo, anterior, eh_novo, achados):
    texto = arquivo.texto
    texto_anterior = anterior.arquivos[caminho].texto if caminho in anterior.arquivos else ""
    chamadas = _chamadas_no_codigo(texto)
    chamadas_antes = _chamadas_no_codigo(texto_anterior)
    for chamada in sorted(chamadas - chamadas_antes):
        if chamada in CHAMADAS_PERIGOSAS:
            descricao, severidade = CHAMADAS_PERIGOSAS[chamada]
            achados.append(
                _achado(
                    "R10",
                    severidade,
                    f"Chamada nova que {descricao}",
                    f"{caminho} passou a chamar {chamada}().",
                    "Capacidade nova de executar/baixar/enviar é exatamente o que "
                    "uma release comprometida precisa — e o que uma release comum "
                    "raramente ganha sem anúncio.",
                    "Pergunte no changelog/issue por que essa capacidade entrou; "
                    "sem resposta clara, bloqueie.",
                    caminho,
                )
            )
    if _nome(caminho) == "__init__.py":
        topo = _chamadas_no_topo(texto)
        topo_antes = _chamadas_no_topo(texto_anterior)
        perigosas = sorted(c for c in topo - topo_antes if c in CHAMADAS_PERIGOSAS)
        for chamada in perigosas:
            achados.append(
                _achado(
                    "R02",
                    "critico",
                    "Código novo executando já na importação",
                    f"O __init__.py passou a chamar {chamada}() no nível do módulo ({caminho}).",
                    "Quem faz 'import pacote' executa isso na hora, sem chamar "
                    "função nenhuma — foi assim no caso pyxcp 0.31.1 (09/12/2026), "
                    "com assinatura válida do workflow legítimo.",
                    "Bloqueie a atualização. Import não pode ter efeito colateral "
                    "de rede/processo/segredo.",
                    caminho,
                )
            )
        outras = sorted(c for c in topo - topo_antes if c not in CHAMADAS_PERIGOSAS and "." in c)
        if outras and not perigosas:
            achados.append(
                _achado(
                    "R02",
                    "medio",
                    "Nova chamada na importação",
                    f"O __init__.py passou a chamar {', '.join(outras[:3])}() ao importar.",
                    "Efeito colateral novo na importação merece explicação, mesmo "
                    "parecendo inofensivo.",
                    "Confira o que a chamada faz antes de aprovar.",
                    caminho,
                )
            )


def _regra_ofuscacao(caminho, arquivo, anterior, achados):
    if _extensao(caminho) not in (".py", ".pth", ".toml", ".cfg"):
        return
    texto = arquivo.texto
    antes = anterior.arquivos[caminho].texto if caminho in anterior.arquivos else ""
    if PADRAO_BASE64_LONGO.search(texto) and not PADRAO_BASE64_LONGO.search(antes):
        achados.append(
            _achado(
                "R09",
                "alto",
                "Bloco longo em base64 novo no código",
                f"{caminho} ganhou um bloco base64 de 120+ caracteres.",
                "Payload escondido em base64 não aparece em revisão de diff e "
                "costuma ser decodificado e executado em tempo de execução.",
                "Decodifique o bloco fora de produção e leia o conteúdo; sem explicação, bloqueie.",
                caminho,
            )
        )
    if "chr(" in texto and texto.count("chr(") >= 8 and antes.count("chr(") < 8:
        achados.append(
            _achado(
                "R09",
                "medio",
                "Texto montado com chr() em sequência",
                f"{caminho} monta texto com muitos chr() seguidos.",
                "É técnica de ofuscação para esconder nomes (URL, comando) de busca textual.",
                "Reconstrua o texto e confira o que ele diz.",
                caminho,
            )
        )


def _regra_caminhos_sensiveis(caminho, arquivo, anterior, achados):
    if _extensao(caminho) != ".py":
        return
    texto = arquivo.texto
    antes = anterior.arquivos[caminho].texto if caminho in anterior.arquivos else ""
    for sensivel in CAMINHOS_SENSIVEIS:
        if sensivel in texto and sensivel not in antes:
            achados.append(
                _achado(
                    "R11",
                    "alto",
                    "Código novo tocando caminho de credencial",
                    f"{caminho} passou a mencionar '{sensivel}'.",
                    "Biblioteca comum não lê chave SSH nem credencial de nuvem; "
                    "quem lê, geralmente quer exfiltrar.",
                    "Bloqueie até o mantenedor explicar com código aberto e teste.",
                    caminho,
                )
            )
            break


def _regra_dominios(anterior, nova, tocados, achados):
    dominios_antes: set[str] = set()
    for arquivo in anterior.arquivos.values():
        dominios_antes |= dominios_do_texto(arquivo.texto)
    for caminho in tocados:
        arquivo = nova.arquivos[caminho]
        for dominio in sorted(dominios_do_texto(arquivo.texto) - dominios_antes):
            if dominio in DOMINIOS_CONHECIDOS:
                continue
            severidade = "alto"
            if dominio.endswith((".example", ".invalid", ".test")):
                severidade = "medio"
            achados.append(
                _achado(
                    "R04",
                    severidade,
                    "Domínio novo aparecendo no código",
                    f"{caminho} passou a citar o domínio {dominio}, que não "
                    "existia na release anterior.",
                    "Domínio novo é o destino típico de exfiltração e de download "
                    "de segunda etapa; pacote maduro quase nunca ganha domínio novo "
                    "sem anúncio.",
                    "Confira de quem é o domínio e por que ele entrou; sem "
                    "explicação pública, bloqueie.",
                    caminho,
                )
            )
        antes = anterior.arquivos[caminho].texto if caminho in anterior.arquivos else ""
        ips_novos = set(PADRAO_IP.findall(arquivo.texto)) - set(PADRAO_IP.findall(antes))
        ips_novos = {ip for ip in ips_novos if not ip.startswith(("127.", "0.", "255."))}
        for ip in sorted(ips_novos):
            achados.append(
                _achado(
                    "R04",
                    "critico",
                    "Endereço IP literal novo no código",
                    f"{caminho} passou a citar o IP {ip}.",
                    "IP literal foge de DNS, de bloqueio por domínio e de revisão; "
                    "é marca de canal de comando e controle.",
                    "Bloqueie a atualização.",
                    caminho,
                )
            )


def _regra_workflow(anterior, nova, achados):
    wf, wf_antes = nova.workflow, anterior.workflow
    if not wf:
        return
    if (
        wf.get("publicador")
        and wf_antes.get("publicador")
        and wf["publicador"] != wf_antes["publicador"]
    ):
        achados.append(
            _achado(
                "R05",
                "alto",
                "Quem publicou mudou",
                f"Publicador anterior: {wf_antes['publicador']}; novo: {wf['publicador']}.",
                "Troca de publicador pode ser conta comprometida ou transferência "
                "silenciosa do pacote.",
                "Confirme a troca em canal oficial do projeto antes de atualizar.",
            )
        )
    if (
        wf.get("repositorio")
        and wf_antes.get("repositorio")
        and wf["repositorio"] != wf_antes["repositorio"]
    ):
        achados.append(
            _achado(
                "R05",
                "alto",
                "Repositório de origem mudou",
                f"Origem anterior: {wf_antes['repositorio']}; nova: {wf['repositorio']}.",
                "Release vindo de outro repositório quebra a cadeia de confiança "
                "que a assinatura deveria provar.",
                "Bloqueie até a mudança ser anunciada pelo projeto.",
            )
        )
    ref = str(wf.get("ref", ""))
    if ref and not re.fullmatch(r"[0-9a-f]{40}", ref):
        achados.append(
            _achado(
                "R05",
                "medio",
                "Workflow publicado a partir de referência mutável",
                f"A referência do workflow é '{ref}' (tag/branch), não um SHA completo.",
                "Tag e branch podem ser movidas; o código publicado pode não ser "
                "o código revisado.",
                "Peça publicação a partir de SHA/tag protegida com revisão.",
            )
        )
    if wf.get("gatilho") == "pull_request_target":
        achados.append(
            _achado(
                "R05",
                "alto",
                "Workflow acionado por pull_request_target",
                "O gatilho de publicação é pull_request_target.",
                "Esse gatilho roda com segredos do repositório sobre código de "
                "fork — caminho conhecido de roubo de token de publicação.",
                "Bloqueie e cobre a troca do gatilho.",
            )
        )
    permissoes = str(wf.get("permissoes", ""))
    if permissoes in ("write-all", "write_all"):
        achados.append(
            _achado(
                "R05",
                "alto",
                "Workflow com permissão total (write-all)",
                "O workflow de publicação declara permissões write-all.",
                "Token amplo transforma qualquer comprometimento do workflow em "
                "comprometimento do repositório e da release.",
                "Exija permissões mínimas por job.",
            )
        )
    sem_revisor = wf.get("revisor") in (None, "", False)
    ambiente = wf.get("ambiente_protegido")
    if sem_revisor and ambiente is False:
        achados.append(
            _achado(
                "R05",
                "alto",
                "Publicação sem revisor e sem ambiente protegido",
                "A release saiu do workflow sem revisor humano e sem ambiente "
                "protegido de publicação.",
                "Foi o desenho do caso pyxcp: workflow legítimo, assinatura "
                "válida e ninguém olhando o conteúdo que subiu.",
                "Trate a release como não revisada: compare o conteúdo (é o que "
                "esta ferramenta faz) e só libere com aprovação humana.",
            )
        )
    elif sem_revisor:
        achados.append(
            _achado(
                "R05",
                "medio",
                "Publicação sem revisor registrado",
                "Não há revisor humano registrado para esta release.",
                "Sem segundo par de olhos, conta comprometida publica sozinha.",
                "Confira se o projeto usa ambiente protegido com aprovação.",
            )
        )


def _regra_metadados(anterior, nova, achados):
    meta, meta_antes = nova.metadados, anterior.metadados
    for campo, rotulo in (
        ("autor", "Autor"),
        ("mantenedor", "Mantenedor"),
        ("homepage", "Homepage"),
    ):
        if meta.get(campo) and meta_antes.get(campo) and meta[campo] != meta_antes[campo]:
            achados.append(
                _achado(
                    "R13",
                    "medio",
                    f"{rotulo} do pacote mudou",
                    f"{rotulo} anterior: {meta_antes[campo]}; novo: {meta[campo]}.",
                    "Mudança de identidade do pacote pode indicar transferência "
                    "silenciosa — o prelúdio clássico de pacote malicioso.",
                    "Confirme a mudança em anúncio oficial.",
                )
            )
    deps = set(meta.get("dependencias") or [])
    deps_antes = set(meta_antes.get("dependencias") or [])
    for dep in sorted(deps - deps_antes):
        if "://" in dep or dep.startswith(("git+", "http")):
            achados.append(
                _achado(
                    "R13",
                    "critico",
                    "Dependência nova por URL direta",
                    f"Nova dependência fora do índice oficial: {dep}",
                    "URL direta pula o índice, a assinatura e a quarentena do "
                    "registro; o conteúdo pode mudar a qualquer hora.",
                    "Bloqueie a atualização.",
                )
            )
        else:
            achados.append(
                _achado(
                    "R13",
                    "alto",
                    "Dependência nova",
                    f"A release passou a depender de '{dep}'.",
                    "Dependência nova é código novo rodando com os seus privilégios, "
                    "com o histórico e o dono dela.",
                    "Avalie a dependência com esta mesma ferramenta antes de aprovar.",
                )
            )


def _regra_volume(novos, removidos, anterior, achados):
    total_antes = max(len(anterior.arquivos), 1)
    if len(novos) > max(10, total_antes // 2):
        achados.append(
            _achado(
                "R12",
                "medio",
                "Volume incomum de arquivos novos",
                f"{len(novos)} arquivos novos (a release anterior tinha "
                f"{len(anterior.arquivos)} arquivos).",
                "Explosão de arquivos novos esconde o arquivo perigoso no meio do ruído.",
                "Revise a lista de arquivos novos um a um.",
            )
        )
    ocultos = [c for c in novos if _nome(c).startswith(".") and _nome(c) not in (".gitkeep",)]
    for caminho in ocultos:
        achados.append(
            _achado(
                "R08",
                "medio",
                "Arquivo oculto novo",
                f"Novo arquivo oculto {caminho}.",
                "Arquivo que não aparece em listagem comum é onde se esconde "
                "configuração e payload.",
                "Abra e leia o arquivo antes de aprovar.",
                caminho,
            )
        )


CATALOGO_REGRAS = [
    ("R01", "Arquivo .pth executável", "critico"),
    ("R02", "Código novo executando na importação (__init__.py)", "critico"),
    ("R03", "Binário novo ou alterado", "alto"),
    ("R04", "Domínio ou IP novo no código", "alto/critico"),
    (
        "R05",
        "Workflow de publicação sem revisor/proteção, ref mutável, publicador ou origem trocados",
        "medio/alto",
    ),
    ("R07", "Arquivo de instalação/build ou entry point novo", "alto/medio"),
    ("R08", "sitecustomize/usercustomize ou arquivo oculto novo", "critico/medio"),
    ("R09", "Ofuscação: base64 longo, chr() em sequência", "alto/medio"),
    ("R10", "Chamada nova perigosa (processo, rede, eval/exec, desserialização)", "medio/critico"),
    ("R11", "Código tocando caminho de credencial", "alto"),
    (
        "R12",
        "Mesma versão com conteúdo diferente, hash divergente, volume incomum",
        "critico/medio",
    ),
    ("R13", "Identidade do pacote ou dependência nova (URL direta é crítico)", "medio/critico"),
]
