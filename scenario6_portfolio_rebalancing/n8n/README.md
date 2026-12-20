# Workflow n8n — Scenario 6 — Portfolio Rebalancing & Risk AI

**Trigger:** Schedule — ogni lunedì ore 09:00 UTC  
**Nodi:** 8 · **Complessità:** ⚡⚡⚡ Avanzato

---

## Cosa fa

1. Si attiva ogni lunedì mattina via Cron
2. Scarica i prezzi correnti degli asset del portafoglio da Alpha Vantage
3. Calcola i pesi attuali e li confronta con i target letti da un file Excel su OneDrive
4. Esegue uno script Python che calcola VaR, deviazioni e raccomandazioni di ribilanciamento
5. Se almeno un asset supera la soglia di deviazione, invia un'email di alert al gestore
6. Aggiorna sempre il Push Dataset di Power BI con i nuovi pesi e metriche di rischio

---

## Schema del flusso

```
Schedule Trigger (lunedì 09:00)
        │
  HTTP Request → Alpha Vantage (prezzi correnti)
        │
  Code (Python) → calcola pesi attuali
        │
  Execute Command → script ML (VaR, raccomandazioni)
        │
  Microsoft Excel 365 → leggi TargetWeight e soglie
        │
  IF → deviazione > soglia?
  ├─ YES → Gmail (alert) + HTTP Request (Power BI)
  └─ NO  → HTTP Request (Power BI, solo aggiornamento)
```

---

## Nodi utilizzati

| Nodo | Tipo n8n | Funzione |
|---|---|---|
| Trigger settimanale | Schedule Trigger | Cron `0 9 * * 1` |
| Fetch prezzi | HTTP Request | GET Alpha Vantage TIME_SERIES_DAILY |
| Calcola pesi | Code (Python) | CurrentWeight = Value / TotalPortfolioValue |
| Analisi ML | Execute Command | Script Python: VaR, CVaR, raccomandazioni |
| Leggi parametri Excel | Microsoft Excel 365 | Foglio ⚙ Configurazione su OneDrive |
| Valuta deviazione | IF | `ABS(current - target) > threshold` |
| Push Power BI | HTTP Request | POST al Push Dataset API |
| Alert gestore | Gmail | Email con riepilogo raccomandazioni |

---

## Prerequisiti

- n8n 1.x installato (locale con Docker o n8n Cloud)
- **Alpha Vantage API Key** gratuita su [alphavantage.co](https://www.alphavantage.co/support/#api-key)
- Credenziali **Microsoft 365 OAuth** per Excel
- Credenziali **Gmail OAuth**
- File `slopegraph_portfolio_rebalancing.xlsx` caricato su OneDrive
- **Power BI Push Dataset** configurato con colonne: `asset, peso_pre, peso_post, azione, var_95, data`
- Python 3.10+ con scipy, scikit-learn, pandas installati nel percorso usato da n8n

---

## Configurazione prima dell'uso

1. Importa `workflow_sc6_portfolio_rebalancing.json` in n8n
2. Nodo **Fetch prezzi**: sostituisci `YOUR_ALPHAVANTAGE_KEY` con la tua API key
3. Nodo **Leggi parametri Excel**: sostituisci `YOUR_WORKBOOK_ID` con l'ID del file su OneDrive
4. Nodo **Push Power BI**: sostituisci `YOUR_DATASET_ID` e configura il Bearer Token
5. Nodo **Alert gestore**: sostituisci `YOUR_EMAIL` con l'indirizzo del gestore di portafoglio
6. Nodo **Analisi ML**: verifica che il percorso Python sia corretto (`/usr/bin/python3` o il tuo venv)
7. Configura le credenziali in n8n → Settings → Credentials
8. Testa manualmente → poi Activate

---

## Valori da sostituire nel JSON

| Placeholder | Cosa inserire |
|---|---|
| `YOUR_ALPHAVANTAGE_KEY` | API key Alpha Vantage |
| `YOUR_WORKBOOK_ID` | ID del file Excel su OneDrive |
| `YOUR_DATASET_ID` | ID del Push Dataset Power BI |
| `YOUR_EMAIL` | Email del gestore portafoglio |
| `YOUR_PORTFOLIO_ASSETS` | Lista degli asset (es. AAPL,MSFT,GOOGL) |

---

## Note su sicurezza finanziaria

Questo workflow genera **raccomandazioni**, non esegue ordini. L'integrazione con un broker API (Interactive Brokers, Alpaca, etc.) richiederebbe nodi aggiuntivi e una validazione umana intermedia. Non automatizzare mai l'esecuzione di ordini finanziari senza una fase di review.

---

## Guida completa

[→ Apri la guida HTML dettagliata](guida_n8n_portfolio_rebalancing.html)
