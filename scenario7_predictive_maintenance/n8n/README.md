# Workflow n8n — Scenario 7 — IoT Predictive Maintenance & Digital Twin

**Trigger:** Webhook — event-driven (dati telemetrici IoT in tempo reale)  
**Nodi:** 8 · **Complessità:** ⚡⚡⚡ Avanzato

---

## Cosa fa

1. Riceve payload JSON da sensori IoT (temperatura, vibrazioni, pressione) tramite Webhook
2. Esegue feature engineering in Python (medie mobili, deviazioni standard)
3. Esegue uno script Python con Isolation Forest per stimare failure probability e RUL
4. Legge le soglie di allarme da un file Excel su OneDrive
5. Se la probabilità supera la soglia critica o il RUL è sotto soglia: genera un ordine di lavoro nel CMMS e invia un'email di alert al team manutenzione
6. Aggiorna sempre il Push Dataset di Power BI per il monitoraggio in tempo reale

---

## Schema del flusso

```
Webhook (payload IoT)
        │
  Code (Python) → Feature Engineering
        │
  Execute Command → ML Failure Prediction (Isolation Forest)
        │
  Microsoft Excel 365 → leggi soglie manutenzione
        │
  IF → failure_prob > soglia OR rul_days < threshold?
  ├─ YES → HTTP Request (CMMS work order) + Gmail (alert)
  │         + HTTP Request (Power BI)
  └─ NO  → HTTP Request (Power BI aggiornamento stato)
```

---

## Nodi utilizzati

| Nodo | Tipo n8n | Funzione |
|---|---|---|
| Ricezione telemetria | Webhook | Riceve dati JSON da sensori IoT |
| Feature Engineering | Code (Python) | Rolling avg temperatura, std vibrazioni |
| Previsione ML | Execute Command | Script Python: failure prob + RUL |
| Leggi regole Excel | Microsoft Excel 365 | Soglie per tipo macchinario |
| Valuta rischio | IF | failure_prob > critico OR rul < threshold |
| Genera ordine lavoro | HTTP Request | POST al CMMS API |
| Alert manutenzione | Gmail | Email con urgenza e dettagli guasto |
| Push Power BI | HTTP Request | Aggiornamento Digital Twin dataset |

---

## Prerequisiti

- n8n 1.x installato su Docker (raccomandato per accesso a `Execute Command`)
- Sensori IoT configurati per inviare POST JSON all'URL del Webhook n8n
- Credenziali **Microsoft 365 OAuth** per Excel su OneDrive
- Credenziali **Gmail OAuth**
- Accesso alle API del CMMS aziendale (es. SAP PM, Maximo, UpKeep)
- Python 3.10+ con scikit-learn, pandas, joblib installati
- **Power BI Push Dataset** con colonne: `machine_id, failure_prob, rul_days, status, timestamp`

---

## Configurazione prima dell'uso

1. Importa `workflow_sc7_predictive_maintenance.json` in n8n
2. Nodo **Ricezione telemetria**: copia l'URL Webhook generato da n8n — configura i sensori IoT per inviarvi i dati
3. Nodo **Leggi regole Excel**: sostituisci `YOUR_WORKBOOK_ID` con l'ID del file su OneDrive
4. Nodo **Genera ordine lavoro**: sostituisci `YOUR_CMMS_API_URL` e `YOUR_CMMS_API_KEY`
5. Nodo **Alert manutenzione**: sostituisci `YOUR_MAINTENANCE_EMAIL`
6. Nodo **Push Power BI**: sostituisci `YOUR_DATASET_ID` e configura il Bearer Token
7. Nodo **Previsione ML**: verifica che il percorso Python e lo script siano accessibili

---

## Formato payload IoT atteso

```json
{
  "machine_id": "CNC-01",
  "machine_type": "CNC_Lathe",
  "timestamp": "2026-06-06T14:30:00Z",
  "temperatura": 74.3,
  "vibrazioni": 1.47,
  "pressione": 6.8,
  "rumorosita": 68.2,
  "ore_funzionamento": 1243
}
```

---

## Valori da sostituire nel JSON

| Placeholder | Cosa inserire |
|---|---|
| `YOUR_WEBHOOK_ID` | ID del Webhook generato da n8n |
| `YOUR_WORKBOOK_ID` | ID del file Excel su OneDrive |
| `YOUR_CMMS_API_URL` | URL base dell'API del CMMS |
| `YOUR_CMMS_API_KEY` | API key del CMMS |
| `YOUR_MAINTENANCE_EMAIL` | Email del responsabile manutenzione |
| `YOUR_DATASET_ID` | ID del Push Dataset Power BI |

---

## Concetti chiave

- **Event-driven vs polling**: il Webhook risponde in tempo reale al dato anomalo, senza round-trip periodici
- **Stateless ML**: ogni chiamata al modello è indipendente — gestire lo stato delle feature rolling tra chiamate successive con un DB o file cache
- **Graceful degradation**: se il CMMS API non risponde, n8n riprova automaticamente (configura retry nel nodo HTTP Request)

---

## Guida completa

[→ Apri la guida HTML dettagliata](guida_n8n_predictive_maintenance.html)
