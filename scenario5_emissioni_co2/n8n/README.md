# Workflow n8n — Slopegraph S5 — Emissioni CO2 Anno Base vs Anno Corrente

**Trigger:** Webhook HTTP POST — attivato dal sistema di gestione ambientale (ESG tool)
**Nodi:** 7 · **Complessità:** ⚡⚡⚡⚡ Esperto

---

## Cosa fa

Riceve un webhook dal sistema ESG quando vengono inseriti nuovi dati di emissione, recupera i dati completi tramite API, normalizza le emissioni e calcola la riduzione percentuale vs anno base 2019, verifica il raggiungimento del target -20%, invia il tutto in push al dataset Power BI e notifica via Gmail con due rami distinti: conferma se il target è raggiunto, alert se non è raggiunto.

---

## Schema del flusso

```
Webhook — Nuovo dato CO2 (POST)
        │
  HTTP Request → API ESG (GET dati completi)
        │
  Code — Normalizza e calcola Δ vs base
        │
  HTTP Request → Power BI Push
        │
  If — target_met === true
  ┌────┴────┐
  │         │
Gmail    Gmail
✅ OK    ❌ Alert
```

---

## Nodi utilizzati

| Nodo | Tipo n8n | Funzione |
|---|---|---|
| Webhook nuovo dato CO2 | Webhook | Riceve POST dal sistema ESG |
| Fetch dati completi API ESG | HTTP Request | GET dati emissioni completi per divisione |
| Normalizza emissioni e calcola delta | Code (JS) | Riduzione % vs 2019, verifica target -20% |
| Push a Power BI Dataset | HTTP Request | POST aggiornamento dashboard Power BI |
| If target raggiunto | If | Branch condizionale su `target_met` boolean |
| Gmail conferma target | Gmail | Notifica positiva al team ESG |
| Gmail alert target mancato | Gmail | Alert con gap e richiesta piano azione |

---

## Prerequisiti

- n8n installato con URL pubblico raggiungibile (per ricevere il webhook)
- Sistema ESG configurato per inviare POST all'URL del webhook n8n
- API del sistema ESG che espone dati per divisione con campi `division_name`, `base_year_emissions`, `current_emissions`
- **Power BI Push Dataset** configurato
- Token Azure AD per Power BI
- Credenziali **Gmail OAuth**

---

## Configurazione prima dell'uso

1. Importa `workflow_sc5_emissioni_co2.json` in n8n
2. Nodo **Webhook**: attiva il workflow → copia l'URL generato da n8n → configuralo nel tuo sistema ESG come endpoint di notifica
3. Nodo **Fetch API ESG**: sostituisci `YOUR_ESG_SYSTEM_API` con l'URL reale; adatta i nomi dei campi nel nodo Code ai campi reali dell'API
4. Nodo **Power BI**: sostituisci `YOUR_DATASET_ID` e configura il token Bearer
5. Nodi **Gmail**: sostituisci `esg@YOUR_COMPANY.com`
6. Modifica la costante `TARGET = 0.20` nel nodo Code se il target è diverso dal 20%

---

## Valori da sostituire nel JSON

| Placeholder | Cosa inserire |
|---|---|
| `YOUR_WEBHOOK_ID` | Generato automaticamente da n8n all'attivazione |
| `YOUR_ESG_SYSTEM_API` | URL base API sistema di gestione ambientale |
| `YOUR_DATASET_ID` | ID Push Dataset Power BI |
| `esg@YOUR_COMPANY.com` | Email team ESG/Sostenibilità |

---

## Concetti chiave appresi

- **Webhook trigger** event-driven vs polling schedule
- **If node** con branch doppio (true/false) per notifiche differenziate
- Pattern target verification: calcolo → check → notifica contestuale
- Power BI Push Dataset per aggiornamento real-time dashboard
- Costanti hardcoded nel Code node: estrarre in Variabili n8n per ambienti diversi

---

## Guida completa

[→ Apri la guida HTML dettagliata](guida_n8n_emissioni_co2.html)
