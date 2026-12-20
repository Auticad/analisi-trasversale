# Stato del progetto e cose da fare

Aggiornato il 20/12/2026. Sostituisce il vecchio elenco del 06/06/2026, che dava per esistenti script mai scritti.

## Fatto

- [x] Script Python per tutti gli scenari: un solo pacchetto (`analisi_trasversale/`) al posto di sette script copiati dalle guide HTML.
- [x] Comando unico che genera i 10 grafici in PNG e SVG, con titolo e sottotitolo: `python -m analisi_trasversale`.
- [x] Dati di partenza in CSV (`dati/`), estratti dai workbook con `tools/estrai_dati_da_excel.py`.
- [x] Scenari 8, 9 e 10 con dati sintetici riproducibili (tono delle notizie, consumo energetico, punteggio ESG).
- [x] 26 test automatici e controllo a ogni push (`.github/workflows/ci.yml`).
- [x] Galleria per GitHub Pages in `docs/`.
- [x] Misure DAX raccolte in `dax/`, un file per scenario.
- [x] Campo `id` negli 8 workflow n8n, necessario per l'importazione da riga di comando.
- [x] Dipendenze ridotte a pandas, numpy e matplotlib (tolti seaborn, plotly, python-dotenv e requests, mai usati).
- [x] README con la tabella «che cosa è provato e che cosa no», licenza MIT, `.gitignore`.

## Da fare, in ordine di utilità

1. [ ] **Aprire in Excel i sette workbook e salvarli**, così le formule hanno valori; controllare che non compaiano errori (`#VALUE!`, `#NAME?`). I nomi dei fogli contengono emoji: se danno problemi, rinominarli.
2. [ ] **Scenario 6: correggere il workbook.** Il foglio «Slopegraph (dati)» ha pesi scritti a mano che non corrispondono al foglio «Portafoglio Corrente» (per esempio AAPL 28,4 % contro 10,6 % calcolato). Sostituirli con formule.
3. [ ] **Provare l'importazione dei workflow n8n** nel laboratorio `C:\dev\n8n-lab` e annotare l'esito nel README.
4. [ ] **Provare le misure DAX** di almeno uno scenario in Power BI (consigliato il 4: tre misure, una tabella).
5. [ ] Decidere se pubblicare `grafico_ragnatela/Grafico a ragnatela.pdf`: oggi è escluso dal repository perché la provenienza non è verificata.

## Scartato, con il motivo

- **Un file `.pbix` per ogni scenario, insieme di dati Push e token di Power BI**: richiedono un'app registrata su Azure e non sono verificabili da chi legge il repository.
- **Credenziali Google, Microsoft 365, GA4, Alpha Vantage e sistema di manutenzione**: i workflow restano modelli; farli girare davvero significa configurare otto servizi per dati inventati.
- **Isolation Forest, LSTM e «gemello digitale» nello scenario 7**: con 48 letture sarebbero nomi senza sostanza. C'è un indice di anomalia dichiarato per quello che è.
- **Notebook Jupyter riassuntivo**: la galleria in `docs/` fa lo stesso lavoro e si rigenera da sola.
- **Dati reali al posto di quelli simulati**: possibile in futuro con insiemi di dati pubblici; per ora i dati inventati sono dichiarati ovunque.
