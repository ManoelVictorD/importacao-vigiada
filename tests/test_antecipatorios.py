"""Testes antecipatórios (A109): diferencial + proveniência."""

from importacao_vigiada import exemplos
from importacao_vigiada.regras import comparar


def test_diferencial_mesma_release_contra_si_nao_gera_bloqueio() -> None:
    anterior = exemplos.anterior()
    veredito = comparar(anterior, anterior)
    assert not any(a.severidade == "critica" for a in veredito.achados)


def test_proveniencia_release_suspeita_tem_mais_achados_que_limpa() -> None:
    anterior = exemplos.anterior()
    v_limpa = comparar(anterior, exemplos.nova_limpa())
    v_suspeita = comparar(anterior, exemplos.nova_suspeita())
    assert len(v_suspeita.achados) > len(v_limpa.achados)
