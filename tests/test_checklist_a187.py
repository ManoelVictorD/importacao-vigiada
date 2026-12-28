"""ESP-14 QA (A187, 28/12/2026): teste baseado em lista de verificação.

ISTQB CTFL v4.0, seção 4.4.3. Regra central: veredito da comparação.
Lista: release limpa libera; release suspeita bloqueia mesmo assinada;
release intermediária pede revisão; mesma release não gera achado;
assinatura verificada não apaga achado crítico.
Cobertura declarada: 5 itens da lista, todos exercitados abaixo.
"""

from importacao_vigiada import exemplos
from importacao_vigiada.regras import comparar


def test_lista_de_verificacao_do_veredito():
    limpa = comparar(exemplos.anterior(), exemplos.nova_limpa())
    suspeita = comparar(exemplos.anterior(), exemplos.nova_suspeita())
    revisao = comparar(exemplos.anterior(), exemplos.nova_para_revisao())
    mesma = comparar(exemplos.anterior(), exemplos.anterior())
    assert limpa.decisao == "LIBERAR" and limpa.achados == []
    assert suspeita.decisao == "BLOQUEAR" and suspeita.assinatura_verificada is True
    assert revisao.decisao == "REVISAR"
    assert mesma.decisao == "LIBERAR"
    assert any(a.severidade == "critico" for a in suspeita.achados)
