# Scenario 8: Tono delle notizie su sei società, due settimane a confronto

Scenario aggiunto a partire dalle idee del documento «Scenari di analisi trasversale avanzata: finanza e IoT».
Qui c'è solo la parte verificabile: dati sintetici, calcolo in Python e slopegraph. Non ci sono workbook Excel né workflow n8n.

| | |
|---|---|
| Dati | `dati/s08_notizie.csv` (240 titoli generati con seme fisso) |
| Calcolo | funzione `sentiment_mercato` in `analisi_trasversale/scenari.py` |
| Grafico | `docs/img/s08_sentiment_mercato.png` e `.svg` |
| Misure DAX | `dax/s08_sentiment_mercato.dax` (non provate in Power BI) |

![Slopegraph dello scenario 8](../docs/img/s08_sentiment_mercato.png)

Per rigenerarlo: `python -m analisi_trasversale s08`. Limiti e ipotesi sono scritti nella nota sotto il grafico, nella [galleria](../docs/index.html) e nel README principale.
