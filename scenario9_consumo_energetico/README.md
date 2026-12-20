# Scenario 9: Consumo settimanale di sei zone con temperatura fissa e con una regola appresa per tentativi

Scenario aggiunto a partire dalle idee del documento «Scenari di analisi trasversale avanzata: finanza e IoT».
Qui c'è solo la parte verificabile: dati sintetici, calcolo in Python e slopegraph. Non ci sono workbook Excel né workflow n8n.

| | |
|---|---|
| Dati | `dati/s09_zone.csv` (parametri delle zone); la simulazione è nel codice, con seme fisso |
| Calcolo | funzione `consumo_energetico` in `analisi_trasversale/scenari.py` |
| Grafico | `docs/img/s09_consumo_energetico.png` e `.svg` |
| Misure DAX | `dax/s09_consumo_energetico.dax` (non provate in Power BI) |

![Slopegraph dello scenario 9](../docs/img/s09_consumo_energetico.png)

Per rigenerarlo: `python -m analisi_trasversale s09`. Limiti e ipotesi sono scritti nella nota sotto il grafico, nella [galleria](../docs/index.html) e nel README principale.
