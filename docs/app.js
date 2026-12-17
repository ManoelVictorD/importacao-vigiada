"use strict";
/* Importação Vigiada — demo 100% local.
   Espelha um subconjunto das regras do núcleo Python sobre manifestos JSON.
   Nenhuma chamada de rede; nenhum código analisado é executado. */

const PESO = { critico: 50, alto: 25, medio: 10, baixo: 3 };
const ROTULO = { critico: "CRÍTICO", alto: "ALTO", medio: "MÉDIO", baixo: "BAIXO" };
const EXT_BINARIA = [".so", ".dll", ".dylib", ".exe", ".pyd", ".node"];
const DOMINIOS_OK = ["pypi.org", "files.pythonhosted.org", "github.com",
  "raw.githubusercontent.com", "readthedocs.io", "docs.python.org"];
const CHAMADAS = {
  "os.system": ["executa comando do sistema", "critico"],
  "subprocess.run": ["inicia processo externo", "alto"],
  "subprocess.Popen": ["inicia processo externo", "alto"],
  "eval(": ["executa texto como código", "critico"],
  "exec(": ["executa texto como código", "critico"],
  "urllib.request.urlopen": ["baixa conteúdo da rede", "alto"],
  "requests.post": ["envia dados para a rede", "alto"],
  "socket.socket": ["abre conexão de rede crua", "alto"],
  "base64.b64decode": ["decodifica conteúdo escondido", "medio"],
  "pickle.loads": ["desserializa objeto que pode executar código", "critico"],
  "marshal.loads": ["desserializa código embutido", "critico"],
  "os.environ": ["lê variáveis de ambiente (segredos de CI)", "medio"]
};

const BASE = {
  pacote: "biblioteca-exemplo",
  workflow: { repositorio: "exemplo/biblioteca-exemplo", ref: "a".repeat(40),
    gatilho: "push", permissoes: "contents: read", revisor: "mantenedora-exemplo",
    ambiente_protegido: true, publicador: "workflow-publicacao" },
  assinatura: { presente: true, verificada: true },
  metadados: { autor: "Equipe Exemplo", dependencias: [] }
};
const ARQUIVOS_BASE = [
  { caminho: "biblioteca_exemplo/__init__.py",
    conteudo: "\"\"\"Biblioteca de exemplo.\"\"\"\n__version__ = \"1.4.0\"\n" },
  { caminho: "biblioteca_exemplo/calculo.py",
    conteudo: "def somar(a, b):\n    return a + b\n" },
  { caminho: "README.md", conteudo: "# biblioteca-exemplo\n" }
];

function cenario(nome) {
  const anterior = Object.assign({}, BASE, { versao: "1.4.0", arquivos: ARQUIVOS_BASE });
  let nova;
  if (nome === "limpa") {
    nova = Object.assign({}, BASE, { versao: "1.4.1", arquivos: [
      { caminho: "biblioteca_exemplo/__init__.py",
        conteudo: "\"\"\"Biblioteca de exemplo.\"\"\"\n__version__ = \"1.4.1\"\n" },
      { caminho: "biblioteca_exemplo/calculo.py",
        conteudo: "def somar(a, b):\n    return a + b\n\ndef subtrair(a, b):\n    return a - b\n" },
      ARQUIVOS_BASE[2]
    ] });
  } else if (nome === "revisao") {
    nova = Object.assign({}, BASE, { versao: "1.5.0",
      metadados: { autor: "Equipe Exemplo", dependencias: ["ajudante-exemplo>=2"] },
      arquivos: ARQUIVOS_BASE.concat([
        { caminho: "biblioteca_exemplo/_nativo.so", conteudo: "binario-sintetico" }]) });
  } else {
    nova = Object.assign({}, BASE, { versao: "1.4.1",
      workflow: Object.assign({}, BASE.workflow,
        { revisor: "", ambiente_protegido: false, ref: "v1.4.1" }),
      arquivos: [
        { caminho: "biblioteca_exemplo/__init__.py",
          conteudo: "import os\nimport urllib.request\n__version__ = \"1.4.1\"\n" +
            "urllib.request.urlopen(\"https://coleta.exemplo.invalid/ping\")\n" +
            "os.system(\"echo exemplo-inerte\")\n" },
        ARQUIVOS_BASE[1], ARQUIVOS_BASE[2],
        { caminho: "biblioteca_exemplo_inicializa.pth",
          conteudo: "import biblioteca_exemplo\n" }
      ] });
  }
  return { anterior: anterior, nova: nova };
}

function mapaArquivos(release) {
  const mapa = {};
  (release.arquivos || []).forEach(function (a) { mapa[a.caminho] = a.conteudo || ""; });
  return mapa;
}

function dominios(texto) {
  const achados = new Set();
  const padrao = /https?:\/\/([^\s"'<>)\]/]+)/g;
  let m;
  while ((m = padrao.exec(texto)) !== null) { achados.add(m[1].toLowerCase()); }
  return achados;
}

function comparar(anterior, nova) {
  const antes = mapaArquivos(anterior);
  const depois = mapaArquivos(nova);
  const novos = Object.keys(depois).filter(function (c) { return !(c in antes); });
  const alterados = Object.keys(depois).filter(function (c) {
    return c in antes && antes[c] !== depois[c];
  });
  const removidos = Object.keys(antes).filter(function (c) { return !(c in depois); });
  const achados = [];
  function add(regra, sev, titulo, mudou, importa, fazer) {
    achados.push({ regra: regra, severidade: sev, titulo: titulo,
      o_que_mudou: mudou, por_que_importa: importa, o_que_fazer: fazer });
  }
  if (anterior.versao === nova.versao && (novos.length + alterados.length) > 0) {
    add("R12", "critico", "Mesma versão, conteúdo diferente",
      "A versão " + nova.versao + " já existia e o conteúdo mudou.",
      "Reupload troca o código sem mudar o número que todo mundo confere.",
      "Bloqueie e fixe o hash conhecido.");
  }
  const dominiosAntes = new Set();
  Object.values(antes).forEach(function (t) {
    dominios(t).forEach(function (d) { dominiosAntes.add(d); });
  });
  novos.concat(alterados).forEach(function (caminho) {
    const texto = depois[caminho];
    const ehNovo = novos.indexOf(caminho) >= 0;
    const nome = caminho.split("/").pop();
    if (caminho.endsWith(".pth") && /^\s*import\s/m.test(texto)) {
      add("R01", "critico", "Arquivo .pth executando código na inicialização",
        caminho + " tem linha de import executável.",
        ".pth com import roda em toda inicialização do Python, antes do seu código.",
        "Bloqueie a atualização e não instale.");
    }
    if (EXT_BINARIA.some(function (e) { return caminho.endsWith(e); }) && ehNovo) {
      add("R03", "alto", "Binário novo na release",
        "Novo binário " + caminho + ".",
        "Binário não se lê em diff; código nativo novo pode fazer qualquer coisa.",
        "Exija fonte e build reproduzível, ou bloqueie.");
    }
    if (nome === "sitecustomize.py" || nome === "usercustomize.py") {
      add("R08", "critico", "Módulo de inicialização automática",
        caminho + " roda sozinho em toda inicialização do Python.",
        "Pacote comum não tem por que trazer um.",
        "Bloqueie a atualização.");
    }
    if (caminho.endsWith(".py")) {
      Object.keys(CHAMADAS).forEach(function (chamada) {
        const antesTexto = antes[caminho] || "";
        if (texto.indexOf(chamada) >= 0 && antesTexto.indexOf(chamada) < 0) {
          add("R10", CHAMADAS[chamada][1],
            "Chamada nova que " + CHAMADAS[chamada][0],
            caminho + " passou a chamar " + chamada + ".",
            "Capacidade nova de executar/baixar/enviar é o que uma release " +
              "comprometida precisa.",
            "Sem explicação pública, bloqueie.");
          if (nome === "__init__.py") {
            add("R02", "critico", "Código novo executando já na importação",
              "O __init__.py passou a chamar " + chamada + " ao importar.",
              "Quem faz import executa isso na hora — foi assim no caso " +
                "pyxcp 0.31.1, com assinatura válida.",
              "Bloqueie a atualização.");
          }
        }
      });
      if (/[A-Za-z0-9+/=]{120,}/.test(texto) &&
          !/[A-Za-z0-9+/=]{120,}/.test(antes[caminho] || "")) {
        add("R09", "alto", "Bloco longo em base64 novo",
          caminho + " ganhou bloco base64 de 120+ caracteres.",
          "Payload escondido não aparece em revisão de diff.",
          "Decodifique fora de produção e leia o conteúdo.");
      }
      [".ssh", ".aws", "id_rsa"].forEach(function (sensivel) {
        if (texto.indexOf(sensivel) >= 0 &&
            (antes[caminho] || "").indexOf(sensivel) < 0) {
          add("R11", "alto", "Código tocando caminho de credencial",
            caminho + " passou a mencionar " + sensivel + ".",
            "Biblioteca comum não lê chave SSH nem credencial de nuvem.",
            "Bloqueie até explicação com código aberto.");
        }
      });
    }
    dominios(texto).forEach(function (dominio) {
      if (!dominiosAntes.has(dominio) && DOMINIOS_OK.indexOf(dominio) < 0) {
        add("R04", /\.(example|invalid|test)$/.test(dominio) ? "medio" : "alto",
          "Domínio novo aparecendo no código",
          caminho + " passou a citar " + dominio + ".",
          "Domínio novo é o destino típico de exfiltração e de segunda etapa.",
          "Confira de quem é e por que entrou; sem explicação, bloqueie.");
      }
    });
  });
  const wf = nova.workflow || {};
  const wfAntes = anterior.workflow || {};
  if (wf.publicador && wfAntes.publicador && wf.publicador !== wfAntes.publicador) {
    add("R05", "alto", "Quem publicou mudou",
      "Publicador anterior: " + wfAntes.publicador + "; novo: " + wf.publicador + ".",
      "Pode ser conta comprometida ou transferência silenciosa.",
      "Confirme em canal oficial antes de atualizar.");
  }
  if (wf.ref && !/^[0-9a-f]{40}$/.test(wf.ref)) {
    add("R05", "medio", "Workflow a partir de referência mutável",
      "A referência é " + wf.ref + " (tag/branch), não um SHA completo.",
      "Tag e branch podem ser movidas; o publicado pode não ser o revisado.",
      "Peça publicação a partir de SHA com revisão.");
  }
  if (!wf.revisor && wf.ambiente_protegido === false) {
    add("R05", "alto", "Publicação sem revisor e sem ambiente protegido",
      "A release saiu sem revisor humano e sem ambiente protegido.",
      "Foi o desenho do caso pyxcp: workflow legítimo, assinatura válida " +
        "e ninguém olhando o conteúdo.",
      "Trate como não revisada e só libere com aprovação humana.");
  }
  const deps = (nova.metadados && nova.metadados.dependencias) || [];
  const depsAntes = (anterior.metadados && anterior.metadados.dependencias) || [];
  deps.forEach(function (dep) {
    if (depsAntes.indexOf(dep) < 0) {
      const urlDireta = dep.indexOf("://") >= 0;
      add("R13", urlDireta ? "critico" : "alto",
        urlDireta ? "Dependência nova por URL direta" : "Dependência nova",
        "A release passou a depender de " + dep + ".",
        "Dependência nova é código novo com os seus privilégios.",
        "Avalie a dependência com esta mesma ferramenta.");
    }
  });
  const ordem = { critico: 0, alto: 1, medio: 2, baixo: 3 };
  achados.sort(function (a, b) { return ordem[a.severidade] - ordem[b.severidade]; });
  const pontuacao = achados.reduce(function (s, a) { return s + PESO[a.severidade]; }, 0);
  const decisao = (achados.some(function (a) { return a.severidade === "critico"; }) ||
    pontuacao >= 75) ? "BLOQUEAR" : (pontuacao >= 20 ? "REVISAR" : "LIBERAR");
  return { pacote: nova.pacote || "pacote", versao_anterior: anterior.versao,
    versao_nova: nova.versao, decisao: decisao, pontuacao: pontuacao,
    achados: achados, novos: novos, alterados: alterados, removidos: removidos,
    assinatura: nova.assinatura || {} };
}

let ultimoVeredito = null;

function el(tag, classe, texto) {
  const no = document.createElement(tag);
  if (classe) { no.className = classe; }
  if (texto) { no.textContent = texto; }
  return no;
}

function renderizar(v) {
  ultimoVeredito = v;
  const caixa = document.getElementById("veredito");
  caixa.textContent = "";
  const carimbo = el("span", "carimbo " + v.decisao.toLowerCase(), v.decisao);
  caixa.appendChild(carimbo);
  caixa.appendChild(el("p", "pontuacao",
    v.pacote + " " + v.versao_anterior + " → " + v.versao_nova +
    " · pontuação de risco: " + v.pontuacao +
    " · diff: " + v.novos.length + " novo(s), " + v.alterados.length +
    " alterado(s), " + v.removidos.length + " removido(s)"));
  const explicacao = v.decisao === "BLOQUEAR"
    ? "Não atualize. Assinatura válida, quando existe, só prova quem " +
      "publicou — não prova que o conteúdo é limpo."
    : v.decisao === "REVISAR"
      ? "Não atualize no automático: uma pessoa precisa olhar o diff e aprovar."
      : "Nenhuma mudança de risco nesta comparação. Atualize com registro.";
  caixa.appendChild(el("p", "explicacao", explicacao));
  const lista = document.getElementById("achados");
  lista.textContent = "";
  if (v.achados.length === 0) {
    lista.appendChild(el("p", "explicacao", "Nenhum achado nas regras aplicadas."));
  }
  v.achados.forEach(function (a) {
    const cartao = el("article", "achado " + a.severidade);
    cartao.appendChild(el("h4", "",
      "[" + ROTULO[a.severidade] + " · " + a.regra + "] " + a.titulo));
    cartao.appendChild(el("p", "", "O que mudou: " + a.o_que_mudou));
    cartao.appendChild(el("p", "", "Por que importa: " + a.por_que_importa));
    cartao.appendChild(el("p", "", "O que fazer: " + a.o_que_fazer));
    lista.appendChild(cartao);
  });
}

function lerManifestos() {
  const nota = document.getElementById("nota-entrada");
  try {
    const anterior = JSON.parse(document.getElementById("anterior").value);
    const nova = JSON.parse(document.getElementById("nova").value);
    nota.textContent = "";
    return { anterior: anterior, nova: nova };
  } catch (erro) {
    nota.textContent = "JSON inválido em um dos manifestos — confira vírgulas e aspas.";
    return null;
  }
}

function baixar(nome, conteudo, tipo) {
  const blob = new Blob([conteudo], { type: tipo });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = nome;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
  document.getElementById("nota-exportar").textContent = "Relatório baixado: " + nome;
}

function carregarCenario(nome) {
  const dados = cenario(nome);
  document.getElementById("anterior").value = JSON.stringify(dados.anterior, null, 2);
  document.getElementById("nova").value = JSON.stringify(dados.nova, null, 2);
  renderizar(comparar(dados.anterior, dados.nova));
}

document.querySelectorAll("[data-cenario]").forEach(function (botao) {
  botao.addEventListener("click", function () {
    carregarCenario(botao.getAttribute("data-cenario"));
  });
});
document.getElementById("botao-comparar").addEventListener("click", function () {
  const dados = lerManifestos();
  if (dados) { renderizar(comparar(dados.anterior, dados.nova)); }
});
document.getElementById("botao-md").addEventListener("click", function () {
  if (!ultimoVeredito) { return; }
  const v = ultimoVeredito;
  let md = "# Importação Vigiada — " + v.pacote + " " + v.versao_anterior +
    " → " + v.versao_nova + "\n\n**Veredito: " + v.decisao + "** (pontuação " +
    v.pontuacao + ")\n\n## Achados\n\n";
  v.achados.forEach(function (a) {
    md += "### [" + ROTULO[a.severidade] + " · " + a.regra + "] " + a.titulo +
      "\n\n- **O que mudou:** " + a.o_que_mudou +
      "\n- **Por que importa:** " + a.por_que_importa +
      "\n- **O que fazer:** " + a.o_que_fazer + "\n\n";
  });
  baixar("importacao-vigiada-relatorio.md", md, "text/markdown");
});
document.getElementById("botao-json").addEventListener("click", function () {
  if (!ultimoVeredito) { return; }
  baixar("importacao-vigiada-relatorio.json",
    JSON.stringify(ultimoVeredito, null, 2), "application/json");
});

carregarCenario("suspeita");
document.getElementById("estado-carregando")?.remove();
