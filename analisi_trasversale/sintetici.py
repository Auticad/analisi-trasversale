"""Generatori dei dati sintetici per gli scenari 8, 9 e 10.

I dati sono inventati e riproducibili: ogni generatore usa un seme fisso, quindi
rieseguirlo produce file identici a quelli salvati in ``dati/``.

Uso:  python -m analisi_trasversale.sintetici
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATI = Path(__file__).resolve().parents[1] / "dati"

# --- Scenario 8: titoli di notizie su società inventate -----------------------

SOCIETA = ["Alfa Energia", "Beta Retail", "Gamma Tech", "Delta Banca", "Epsilon Pharma", "Zeta Auto"]

TITOLI = {
    "positivo": [
        "{s}: utili in crescita oltre le attese",
        "{s} alza le stime, il mercato premia il titolo",
        "Nuovo contratto record per {s}",
        "{s} supera gli obiettivi del trimestre",
        "Gli analisti promuovono {s}: prospettive solide",
        "{s} annuncia un dividendo in aumento",
    ],
    "negativo": [
        "{s}: ricavi in calo, titolo sotto pressione",
        "{s} taglia le stime dopo un trimestre debole",
        "Indagine sui conti di {s}, timori tra gli investitori",
        "{s} perde un cliente chiave: rischio per i margini",
        "Gli analisti bocciano {s}: debito in aumento",
        "Sciopero negli impianti di {s}, produzione ferma",
    ],
    "neutro": [
        "{s} conferma la data dell'assemblea",
        "{s}: nominato il nuovo responsabile della comunicazione",
        "{s} presenta il calendario finanziario",
        "Incontro con la stampa per {s} la prossima settimana",
    ],
}

# Probabilità di titolo positivo e negativo per società, nelle due settimane.
TONO = {
    "Alfa Energia": ((0.30, 0.40), (0.55, 0.20)),
    "Beta Retail": ((0.50, 0.20), (0.25, 0.50)),
    "Gamma Tech": ((0.45, 0.25), (0.60, 0.15)),
    "Delta Banca": ((0.35, 0.35), (0.35, 0.30)),
    "Epsilon Pharma": ((0.60, 0.15), (0.40, 0.30)),
    "Zeta Auto": ((0.20, 0.55), (0.30, 0.45)),
}


def genera_notizie(seme: int = 8, titoli_per_settimana: int = 20) -> pd.DataFrame:
    caso = np.random.default_rng(seme)
    righe = []
    for societa in SOCIETA:
        for settimana, (p_pos, p_neg) in zip(("Settimana 1", "Settimana 2"), TONO[societa]):
            toni = caso.choice(["positivo", "negativo", "neutro"], size=titoli_per_settimana,
                               p=[p_pos, p_neg, 1 - p_pos - p_neg])
            for tono in toni:
                modello = TITOLI[tono][caso.integers(len(TITOLI[tono]))]
                righe.append({"settimana": settimana, "societa": societa, "titolo": modello.format(s=societa)})
    return pd.DataFrame(righe)


# --- Scenario 9: zone di un edificio ------------------------------------------

def genera_zone() -> pd.DataFrame:
    """Consumo orario di base (kWh) e peso dato al comfort, per zona."""
    return pd.DataFrame(
        [
            ("Uffici open space", 42.0, 14.0, 6.0),
            ("Sale riunioni", 18.0, 5.0, 4.0),
            ("Laboratorio", 55.0, 30.0, 9.0),
            ("Magazzino", 24.0, 12.0, 1.0),
            ("Mensa", 30.0, 6.0, 3.0),
            ("Reception", 12.0, 4.0, 2.0),
        ],
        columns=["zona", "kwh_occupata", "kwh_vuota", "peso_comfort"],
    )


# --- Scenario 10: indicatori ESG per unità aziendale --------------------------

UNITA = ["Produzione", "Logistica", "Vendite", "Ricerca e sviluppo", "Servizi IT",
         "Amministrazione", "Assistenza clienti", "Acquisti"]


def genera_esg(seme: int = 10) -> pd.DataFrame:
    caso = np.random.default_rng(seme)
    righe = []
    for unita in UNITA:
        emissioni = caso.uniform(20, 120)       # tCO2e per milione di euro di ricavi
        rinnovabile = caso.uniform(15, 70)      # % di energia da fonti rinnovabili
        infortuni = caso.uniform(0.5, 6.0)      # infortuni per 100 dipendenti
        formazione = caso.uniform(8, 40)        # ore di formazione per dipendente
        parita = caso.uniform(20, 50)           # % di donne in ruoli di responsabilità
        politiche = caso.uniform(50, 95)        # % di politiche di governo adottate
        for anno, passo in ((2023, 0), (2024, 1)):
            righe.append({
                "unita": unita,
                "anno": anno,
                "emissioni_intensita": round(emissioni * (1 - passo * caso.uniform(-0.05, 0.20)), 1),
                "energia_rinnovabile_pct": round(min(100, rinnovabile + passo * caso.uniform(-3, 15)), 1),
                "infortuni_per_100": round(max(0, infortuni * (1 - passo * caso.uniform(-0.15, 0.30))), 2),
                "ore_formazione": round(formazione + passo * caso.uniform(-3, 8), 1),
                "donne_responsabili_pct": round(parita + passo * caso.uniform(-2, 6), 1),
                "politiche_adottate_pct": round(min(100, politiche + passo * caso.uniform(-2, 10)), 1),
            })
    return pd.DataFrame(righe)


FILE = {
    "s08_notizie.csv": genera_notizie,
    "s09_zone.csv": genera_zone,
    "s10_esg.csv": genera_esg,
}


def main() -> None:
    DATI.mkdir(exist_ok=True)
    for nome, generatore in FILE.items():
        tabella = generatore()
        tabella.to_csv(DATI / nome, index=False, lineterminator="\n")
        print(f"{nome:20s} {len(tabella):4d} righe")


if __name__ == "__main__":
    main()
