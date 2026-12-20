# Scenario 10: Punteggio di sostenibilità di otto unità aziendali, 2023 e 2024

Scenario aggiunto a partire dalle idee del documento «Scenari di analisi trasversale avanzata: finanza e IoT».
Qui c'è solo la parte verificabile: dati sintetici, calcolo in Python e slopegraph. Non ci sono workbook Excel né workflow n8n.

| | |
|---|---|
| Dati | `dati/s10_esg.csv` (sei indicatori per unità e anno, generati con seme fisso) |
| Calcolo | funzione `punteggio_esg` in `analisi_trasversale/scenari.py` |
| Grafico | `docs/img/s10_punteggio_esg.png` e `.svg` |
| Misure DAX | `dax/s10_punteggio_esg.dax` (non provate in Power BI) |

![Slopegraph dello scenario 10](../docs/img/s10_punteggio_esg.png)

Per rigenerarlo: `python -m analisi_trasversale s10`. Limiti e ipotesi sono scritti nella nota sotto il grafico, nella [galleria](../docs/index.html) e nel README principale.
