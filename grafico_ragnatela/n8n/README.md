# Workflow n8n — Grafico Ragnatela (Radar KPI Mensile)

**Trigger:** Schedule — 1° di ogni mese ore 08:00  
**Nodi:** 7 · **Complessità:** ⚡⚡⚡ Avanzato

---

## Cosa fa

Ogni inizio mese recupera automaticamente i KPI aziendali da un'API, li normalizza su scala 0-10 per il grafico radar, li salva in Google Sheets (storico) e li invia in push al dataset Power BI per aggiornare la dashboard. Conclude con un report email con i valori del mese.

---

## Schema del flusso

```
Schedule Trigger (1° mese)
        │
  Set Metadata (periodo)
        │
  HTTP Request → Fetch KPI API
        │
  Code — Normalizza KPI (0-10)
        │
  ┌─────┴─────┐
  │           │
Google      HTTP Request
Sheets      → Power BI Push
  │           │
  └─────┬─────┘
        │
  Gmail — Invia Report
```

---

## Nodi utilizzati

| Nodo | Tipo | Funzione |
|---|---|---|
| Trigger mensile | Schedule Trigger | Esegue il 1° di ogni mese alle 08:00 |
| Set Metadata | Set | Formatta il periodo (es. "Giugno 2025") |
| Fetch KPI da API | HTTP Request | GET alla tua API sorgente dati |
| Normalizza KPI (0-10) | Code (JS) | Mappa e normalizza i valori grezzi |
| Salva in Google Sheets | Google Sheets | Append riga nel log storico |
| Push a Power BI Dataset | HTTP Request | POST al Push Dataset Power BI |
| Invia Report via Gmail | Gmail | Email mensile con riepilogo valori |

---

## Prerequisiti

- n8n installato (locale o cloud)
- Credenziali **Google OAuth** (per Sheets e Gmail)
- API sorgente KPI con endpoint GET che restituisce i 6 valori
- **Power BI Push Dataset** configurato (vedi istruzioni sotto)
- Token Bearer Power BI (ottenibile con Azure AD app registration)

---

## Configurazione prima dell'uso

1. Importa `workflow_grafico_ragnatela.json` in n8n
2. Nodo **Fetch KPI da API**: sostituisci `YOUR_API_ENDPOINT/kpi` con il tuo endpoint reale; aggiusta il mapping nel nodo **Normalizza KPI** in base ai nomi dei campi JSON restituiti dalla tua API
3. Nodo **Salva in Google Sheets**: sostituisci `YOUR_SPREADSHEET_ID` con l'ID del tuo foglio; crea il tab `KPI_Storici` con colonne: `Periodo, Qualità Prodotto, Efficienza Ops, Soddisfazione Cliente, Performance Finanziaria, Innovazione, Sostenibilità`
4. Nodo **Push a Power BI**: sostituisci `YOUR_DATASET_ID` e `YOUR_POWERBI_TOKEN` (vedi sezione Power BI)
5. Nodo **Gmail**: sostituisci `YOUR_EMAIL@example.com` e `YOUR_POWERBI_REPORT_URL`
6. Testa con **Execute Workflow** manuale prima di attivare lo schedule

---

## Configurare Power BI Push Dataset

1. In Power BI, crea un nuovo dataset in streaming: **Workspace → + Nuovo → Dataset in streaming**
2. Abilita l'analisi storica dei dati
3. Definisci le colonne con gli stessi nomi usati nel nodo Code
4. Copia l'URL API Push — è il valore da inserire in `YOUR_DATASET_ID`
5. Per il token Bearer, registra un'app in Azure AD con permesso `Dataset.ReadWrite.All` e genera un token con client credentials flow

---

## Concetti chiave appresi

- **Schedule Trigger** con cron expression personalizzata
- **Normalizzazione dati** in JavaScript dentro n8n Code node
- **Parallel branch** che scrive su due destinazioni contemporaneamente
- **Power BI Push Dataset** via REST API

---

## Guida completa

[→ Apri la guida HTML dettagliata](guida_n8n_grafico_ragnatela.html)
