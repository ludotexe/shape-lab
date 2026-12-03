import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from definicao import calc_plano


def test_dados_faltando_retorna_erro():
    res = calc_plano({"peso_kg": 80})
    assert res["erro"] == "sem dados"
    assert "altura_cm" in res["faltando"]
    assert "idade" in res["faltando"]


def test_proteina_minima_e_elevada_com_bf_baixo():
    plano = calc_plano({"peso_kg": 80, "altura_cm": 178, "idade": 30, "sexo": "M"})
    assert plano["proteina_g"] >= 80 * 1.6
    assert plano["proteina_gkg"] == 2.0

    plano_seco = calc_plano(
        {"peso_kg": 80, "altura_cm": 178, "idade": 30, "sexo": "M", "gordura_pct": 10}
    )
    assert plano_seco["proteina_gkg"] == 2.4


def test_deficit_limitado_a_25_porcento():
    plano = calc_plano(
        {"peso_kg": 120, "altura_cm": 175, "idade": 35, "taxa_alvo_pct_sem": 1.0}
    )
    assert plano["deficit"] <= round(plano["gasto_total"] * 0.25) + 1


def test_disponibilidade_energetica_minima_30():
    plano = calc_plano(
        {
            "peso_kg": 70,
            "altura_cm": 175,
            "idade": 28,
            "gordura_pct": 10,
            "taxa_alvo_pct_sem": 1.0,
        }
    )
    assert plano["ea_kcal_kg_mm"] >= 30.0


def test_viabilidade_inviavel_em_30_dias():
    plano = calc_plano(
        {
            "peso_kg": 85,
            "altura_cm": 178,
            "idade": 30,
            "gordura_pct": 22,
            "meta_gordura_pct": 10,
            "dias": 30,
        }
    )
    assert plano["viabilidade"]["classe"] == "inviavel"
