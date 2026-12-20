"""Controlli sui calcoli degli scenari e sulla riproducibilità dei dati sintetici."""

from pathlib import Path

import pandas as pd
import pytest

from analisi_trasversale import scenari, sintetici
from analisi_trasversale.__main__ import main
from analisi_trasversale.slopegraph import COLORI, _distanzia, formatta

RADICE = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("costruisci", scenari.SCENARI, ids=lambda f: f.__name__)
def test_ogni_scenario_ha_dati_coerenti(costruisci):
    scenario = costruisci()
    assert list(scenario.dati.columns) == ["voce", "sx", "dx", "gruppo"]
    assert len(scenario.dati) >= 6
    assert scenario.dati["voce"].is_unique
    assert not scenario.dati[["sx", "dx"]].isna().any().any()
    assert set(scenario.dati["gruppo"]) <= set(COLORI)
    assert set(scenario.dati["gruppo"]) <= set(scenario.legenda)
    assert scenario.indicatori and scenario.nota


def test_vendite_il_fatturato_e_unita_per_prezzo():
    dati = scenari.vendite_campagna().dati.set_index("voce")
    assert dati.loc["Abbigliamento", "sx"] == pytest.approx(1240 * 45.5)
    assert dati.loc["Giocattoli", "gruppo"] == "negativo"       # unica categoria in calo
    assert dati.loc["Alimentari", "gruppo"] == "positivo"       # +10,2 %: appena sopra la soglia


def test_conversione_e_transazioni_su_sessioni():
    dati = scenari.conversione_ecommerce().dati.set_index("voce")
    assert dati.loc["Elettronica", "sx"] == pytest.approx(1278 / 28400 * 100)
    assert dati.loc["Abbigliamento", "gruppo"] == "neutro"      # 20 punti base di divario


def test_emissioni_ogni_divisione_ha_il_proprio_obiettivo():
    dati = scenari.emissioni_co2().dati.set_index("voce")
    assert dati.loc["Produzione & Manufacturing", "gruppo"] == "positivo"   # -24,7 % con obiettivo 20 %
    assert dati.loc["Logistica & Trasporti", "gruppo"] == "neutro"          # -21,1 % con obiettivo 25 %
    assert dati.loc["Marketing & Comunicazione", "gruppo"] == "negativo"    # emissioni aumentate


def test_portafoglio_i_pesi_sommano_a_cento():
    dati = scenari.portafoglio().dati
    assert dati["sx"].sum() == pytest.approx(100)
    assert dati["dx"].sum() == pytest.approx(100)
    assert dati.set_index("voce").loc["BRK.B", "gruppo"] == "negativo"      # 38,7 % contro 8 %: da vendere


def test_rischio_di_un_solo_strumento_e_la_sua_volatilita():
    import numpy as np
    assert scenari._rischio(np.array([1.0, 0.0]), np.array([0.2, 0.5]), 0.4) == pytest.approx(0.2)


def test_punteggio_titolo():
    assert scenari.punteggio_titolo("Alfa: utili in crescita oltre le attese") == 1.0
    assert scenari.punteggio_titolo("Alfa taglia le stime dopo un trimestre debole") == -1.0
    assert scenari.punteggio_titolo("Alfa conferma la data dell'assemblea") == 0.0


def test_la_regola_appresa_non_consuma_piu_della_regola_fissa():
    dati = scenari.consumo_energetico().dati
    assert (dati["dx"] <= dati["sx"]).all()


def test_il_consumo_energetico_e_riproducibile():
    pd.testing.assert_frame_equal(scenari.consumo_energetico().dati, scenari.consumo_energetico().dati)


def test_punteggio_esg_tra_zero_e_cento():
    dati = scenari.punteggio_esg().dati
    assert dati[["sx", "dx"]].min().min() >= 0
    assert dati[["sx", "dx"]].max().max() <= 100


def test_punteggio_esg_estremi(monkeypatch):
    # un'unità migliore su tutti gli indicatori prende 100, quella peggiore 0
    righe = []
    for unita, bravo in (("Migliore", True), ("Peggiore", False), ("Altra 1", True), ("Altra 2", False),
                         ("Altra 3", True), ("Altra 4", False)):
        for anno in (2023, 2024):
            righe.append({"unita": unita, "anno": anno,
                          "emissioni_intensita": 10 if bravo else 90, "energia_rinnovabile_pct": 80 if bravo else 20,
                          "infortuni_per_100": 1 if bravo else 5, "ore_formazione": 40 if bravo else 10,
                          "donne_responsabili_pct": 50 if bravo else 20, "politiche_adottate_pct": 95 if bravo else 50})
    monkeypatch.setattr(scenari, "_leggi", lambda nome: pd.DataFrame(righe))
    dati = scenari.punteggio_esg().dati.set_index("voce")
    assert dati.loc["Migliore", "sx"] == pytest.approx(100)
    assert dati.loc["Peggiore", "dx"] == pytest.approx(0)


@pytest.mark.parametrize("nome", sintetici.FILE)
def test_i_dati_sintetici_salvati_sono_quelli_generati(nome):
    salvati = pd.read_csv(RADICE / "dati" / nome)
    pd.testing.assert_frame_equal(salvati, sintetici.FILE[nome]())


def test_formatta_in_italiano():
    assert formatta(1234567.891, 2, " €") == "1.234.567,89 €"
    assert formatta(3.5, 1, " %") == "3,5 %"


def test_distanzia_separa_le_etichette_vicine_e_lascia_ferme_le_altre():
    nuove = _distanzia([10.0, 10.2, 50.0], minimo=2.0)
    assert nuove[1] - nuove[0] == pytest.approx(2.0)
    assert nuove[2] == 50.0
    assert (nuove[0] + nuove[1]) / 2 == pytest.approx(10.1)    # il gruppo resta centrato


def test_il_comando_genera_tutte_le_immagini(tmp_path, monkeypatch):
    import analisi_trasversale.__main__ as comando
    monkeypatch.setattr(comando, "IMMAGINI", tmp_path / "img")
    monkeypatch.setattr(comando, "RADICE", tmp_path)
    (tmp_path / "docs").mkdir()
    assert main([]) == 0
    assert len(list((tmp_path / "img").glob("*.png"))) == len(scenari.SCENARI)
    assert len(list((tmp_path / "img").glob("*.svg"))) == len(scenari.SCENARI)
    assert "Analisi trasversale" in (tmp_path / "docs" / "index.html").read_text(encoding="utf-8")
