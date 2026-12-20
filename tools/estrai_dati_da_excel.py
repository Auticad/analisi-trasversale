"""Estrae i dati di partenza dai workbook Excel e li salva in ``dati/*.csv``.

I workbook contengono formule senza valori salvati (non sono mai stati
ricalcolati da Excel), quindi qui si leggono solo i fogli con i dati inseriti a
mano. Tutti i calcoli stanno in ``analisi_trasversale/scenari.py``.

Uso:  python tools/estrai_dati_da_excel.py
"""

from pathlib import Path

import openpyxl
import pandas as pd

RADICE = Path(__file__).resolve().parents[1]
DATI = RADICE / "dati"

# (cartella, parola nel nome del foglio, riga di intestazione, colonne da tenere -> nome nuovo, file)
FOGLI = [
    ("scenario1_vendite_campagna", "Dati Grezzi", 2,
     {"Categoria": "categoria", "Periodo": "periodo", "Unità Vendute": "unita", "Prezzo Medio (€)": "prezzo_medio"},
     "s01_vendite.csv"),
    ("scenario2_performance_dipendenti", "Dati HR", 2,
     {"Nome Dipendente": "dipendente", "Reparto": "reparto", "Q1 Score": "q1", "Q4 Score": "q4"},
     "s02_performance.csv"),
    ("scenario3_costi_produzione", "Dati Costi", 2,
     {"Linea di Prodotto": "linea", "Stabilimento A (€/u)": "costo_a", "Stabilimento B (€/u)": "costo_b",
      "Volume Prod. A": "volume_a", "Volume Prod. B": "volume_b"},
     "s03_costi.csv"),
    ("scenario4_conversione_ecommerce", "Dati Sessioni", 2,
     {"Categoria": "categoria", "Desktop Sessioni": "sessioni_desktop", "Desktop Trans.": "transazioni_desktop",
      "Mobile Sessioni": "sessioni_mobile", "Mobile Trans.": "transazioni_mobile"},
     "s04_conversione.csv"),
    ("scenario5_emissioni_co2", "Dati Emissioni", 2,
     {"Divisione Aziendale": "divisione", "Anno Base (tCO2e)": "anno_base", "Anno Corrente (tCO2e)": "anno_corrente",
      "Target Riduz. (%)": "target_pct"},
     "s05_emissioni.csv"),
    ("scenario6_portfolio_rebalancing", "Portafoglio Corrente", 2,
     {"AssetID": "asset", "Nome": "nome", "Settore": "settore", "Quantità": "quantita",
      "Prezzo_Attuale (€)": "prezzo", "Peso_Target (%)": "peso_target"},
     "s06_portafoglio.csv"),
    ("scenario7_predictive_maintenance", "Telemetria", 2,
     {"MachineID": "macchina", "Timestamp": "istante", "Temperatura (°C)": "temperatura",
      "Vibrazioni (mm/s)": "vibrazioni", "Pressione (bar)": "pressione"},
     "s07_telemetria.csv"),
    ("scenario7_predictive_maintenance", "Slopegraph", 2,
     {"Macchinario": "macchina", "RUL_Prima (giorni)": "rul_prima", "RUL_Dopo (giorni)": "rul_dopo"},
     "s07_vita_residua.csv"),
]


def leggi(cartella: str, parola: str, riga_intestazione: int, colonne: dict[str, str]) -> pd.DataFrame:
    percorso = next((RADICE / cartella).glob("*.xlsx"))
    libro = openpyxl.load_workbook(percorso, data_only=True)
    foglio = next(f for f in libro.worksheets if parola in f.title)
    righe = list(foglio.iter_rows(min_row=riga_intestazione, values_only=True))
    intestazione = [str(c).strip() if c is not None else "" for c in righe[0]]
    tabella = pd.DataFrame(righe[1:], columns=intestazione)[list(colonne)].rename(columns=colonne)
    prima = tabella.columns[0]
    tabella = tabella.dropna(subset=[c for c in tabella.columns if c != prima], how="all")
    # scarta righe di nota e totali, che hanno solo la prima colonna o la parola TOTALE
    tabella = tabella[tabella[prima].notna() & (tabella[prima].astype(str).str.upper() != "TOTALE")]
    return tabella.dropna().reset_index(drop=True)


def main() -> None:
    DATI.mkdir(exist_ok=True)
    for cartella, parola, riga, colonne, nome in FOGLI:
        tabella = leggi(cartella, parola, riga, colonne)
        tabella.to_csv(DATI / nome, index=False, lineterminator="\n")
        print(f"{nome:28s} {len(tabella):3d} righe")


if __name__ == "__main__":
    main()
