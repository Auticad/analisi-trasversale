# Analisi trasversale

> **In breve (EN):** ten "before and after" analyses rendered as slopegraphs. One Python command rebuilds every chart and the gallery page from the CSV files in `dati/`. All data is made up. Excel workbooks, DAX measures and n8n workflows are included as companion material; what has and has not been tested is stated below.

Dieci confronti «prima e dopo» resi con uno **slopegraph**: due colonne di valori unite da una linea, la cui pendenza mostra direzione e intensità del cambiamento. Ogni scenario ha i dati, il calcolo in Python e il grafico; i primi sette hanno anche un workbook Excel, le misure DAX e un workflow n8n.

**Galleria:** <https://auticad.github.io/analisi-trasversale/> · **Tutti i dati sono inventati.**

![Tasso di conversione da computer e da telefono](docs/img/s04_conversione_ecommerce.png)

## Avvio in un comando

```bash
pip install -r requirements.txt
python -m analisi_trasversale          # rigenera i 10 grafici (PNG e SVG) e docs/index.html
python -m analisi_trasversale s04 s09  # solo alcuni scenari
```

Servono Python 3.10 o successivo, pandas, numpy e matplotlib. Su Windows `setup_venv.bat` crea l'ambiente virtuale e installa le dipendenze.

## Gli scenari

| N. | Confronto | Che cosa calcola | Materiale |
|---|---|---|---|
| 1 | Vendite prima e dopo una campagna | fatturato per categoria, crescita rispetto a una soglia | Python · Excel · DAX · n8n |
| 2 | Valutazioni dei dipendenti, 1° e 4° trimestre | differenza di punteggio, classi di miglioramento | Python · Excel · DAX · n8n |
| 3 | Costo unitario in due stabilimenti | varianza per linea, costo medio ponderato sui volumi | Python · Excel · DAX · n8n |
| 4 | Conversione da computer e da telefono | transazioni su sessioni, divario in punti base | Python · Excel · DAX · n8n |
| 5 | Emissioni 2019 e 2024 | riduzione per divisione rispetto all'obiettivo di ciascuna | Python · Excel · DAX · n8n |
| 6 | Pesi di un portafoglio prima e dopo il ribilanciamento | pesi, scarti dall'obiettivo, concentrazione, stima parametrica del rischio | Python · Excel · DAX · n8n |
| 7 | Vita residua dei macchinari prima e dopo la manutenzione | indice di anomalia dalla telemetria | Python · Excel · DAX · n8n |
| 8 | Tono delle notizie in due settimane | indice da un dizionario di parole positive e negative | Python · DAX |
| 9 | Consumo con temperatura fissa e con una regola appresa | regola scelta per tentativi su un edificio simulato | Python · DAX |
| 10 | Punteggio di sostenibilità 2023 e 2024 | sei indicatori normalizzati e pesati | Python · DAX |

In più, `grafico_ragnatela/` contiene un esempio separato di grafico radar con workbook, file Power BI e workflow n8n.

## Che cosa è provato e che cosa no

| Parte | Stato |
|---|---|
| Calcoli e grafici in Python | **Provati**: 26 test automatici (`python -m pytest`), eseguiti anche a ogni push |
| Dati sintetici degli scenari 8-10 | **Riproducibili**: un test controlla che i file salvati coincidano con quelli generati dal seme |
| Workbook Excel (scenari 1-7) | **Da aprire in Excel**: sono stati generati da programma e le formule non hanno ancora valori salvati. Python legge solo i fogli con i dati inseriti a mano |
| Misure DAX (`dax/`) | **Non provate** in Power BI: sono la traccia da cui partire |
| Workflow n8n (scenari 1-7 e radar) | **Non eseguiti**: sono modelli con segnaposto `YOUR_*` e richiedono credenziali Google, Microsoft 365 e Power BI. Vedi sotto per l'importazione |
| File Power BI | Esiste solo `grafico_ragnatela/grafico_radar.pbix` |

Due avvertenze sui contenuti:

- **Scenario 6.** Nel workbook il foglio «Slopegraph (dati)» riporta pesi diversi da quelli che risultano dal foglio «Portafoglio Corrente». Il grafico e i numeri di questo repository sono ricalcolati da quantità e prezzi; il rischio usa volatilità ipotizzate ed è una stima d'esempio. Il ribilanciamento verso i pesi obiettivo, più esposti all'azionario, fa salire la perdita massima attesa: è un risultato del calcolo, non un errore.
- **Scenario 7.** La vita residua è un valore d'esempio scritto nel workbook. Con 48 letture di telemetria un modello predittivo non avrebbe senso: si calcola solo quanto ogni macchina si discosta dalle altre.

Niente di questo materiale è un consiglio di investimento né uno strumento di rendicontazione.

## Struttura

```
analisi_trasversale/     pacchetto Python
  slopegraph.py          disegno del grafico (etichette dirette, colori distinguibili con daltonismo)
  scenari.py             i dieci scenari: lettura dei dati e calcoli
  sintetici.py           generatori con seme fisso per gli scenari 8-10
  __main__.py            comando che produce immagini e galleria
dati/                    CSV di partenza (unica fonte dei calcoli)
dax/                     misure DAX, un file per scenario
docs/                    galleria per GitHub Pages (index.html e img/)
tests/                   test dei calcoli
tools/                   estrazione dei dati dai workbook Excel
scenarioN_*/             workbook, guida HTML e cartella n8n/ (scenari 1-7); scheda (scenari 8-10)
grafico_ragnatela/       esempio di grafico radar
```

Per aggiungere uno scenario: un CSV in `dati/`, una funzione in `scenari.py` che restituisce uno `Scenario`, il nome della funzione in fondo alla lista `SCENARI`.

## Workflow n8n

Ogni cartella `scenarioN_*/n8n/` ha il file JSON, un README con i segnaposto da sostituire e una guida HTML. Per importarli in un'istanza n8n in Docker:

```bash
docker cp scenario1_vendite_campagna/n8n/workflow_sc1_vendite_campagna.json n8n:/tmp/wf.json
docker exec n8n n8n import:workflow --input=/tmp/wf.json
```

I file hanno il campo `id` richiesto dall'importazione da riga di comando. Restano inattivi e senza credenziali: nessuna chiave è nel repository.

## Origine

Gli scenari 1-7 nascono da due documenti di lavoro preparati con l'aiuto dell'AI («Analisi trasversale con slopegraph: 5 scenari pratici» e «Scenari di analisi trasversale avanzata: finanza e IoT»); gli scenari 8-10 sviluppano tre idee del secondo. Il codice Python, i test e la galleria sono stati riscritti per essere eseguibili e verificabili.

## Licenza

MIT: vedi [LICENSE](LICENSE).

## Autore

Pietro Cammise — [pietro_cam@hotmail.com](mailto:pietro_cam@hotmail.com) · [GitHub](https://github.com/Auticad) · [CV](https://auticad.github.io/cv_cammise)
