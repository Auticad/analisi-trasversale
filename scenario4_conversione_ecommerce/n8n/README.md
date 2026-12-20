# Workflow n8n — Slopegraph S4 — Conversione E-commerce Desktop vs Mobile

**Trigger:** Schedule settimanale — ogni lunedì ore 07:30
**Nodi:** 5 · **Complessità:** ⚡⚡⚡ Avanzato

---

## Cosa fa

Ogni lunedì estrae le sessioni e transazioni della settimana precedente da Google Analytics 4 via API Data, calcola il tasso di conversione per categoria×dispositivo (Desktop vs Mobile), misura il gap in basis points, aggiorna il file Excel su SharePoint e invia il report settimanale via Gmail.

---

## Schema del flusso

```
Schedule Trigger (lun 07:30)
        │
  HTTP Request → GA4 Data API
        │
  Code — Calcola CR per categoria×dispositivo
        │
  Microsoft Excel — Aggiorna SharePoint
        │
  Gmail — Report settimanale
```

---

## Nodi utilizzati

| Nodo | Tipo n8n | Funzione |
|---|---|---|
| Trigger settimanale | Schedule Trigger | Ogni lunedì alle 07:30 |
| Fetch GA4 sessioni e transazioni | HTTP Request | POST a GA4 Data API (runReport) |
| Calcola tasso conversione | Code (JS) | Group by dispositivo×categoria, CR = trans/sessioni |
| Aggiorna Excel SharePoint | Microsoft Excel 365 | Append risultati settimanali |
| Gmail report settimanale | Gmail | Report HTML con dati chiave |

---

## Prerequisiti

- n8n installato
- Account **Google Analytics 4** con accesso API (Google Cloud project con GA4 Data API abilitata)
- Credenziali **Google OAuth2** configurate in n8n (scope: analytics.readonly)
- Credenziali **Microsoft 365 OAuth** per Excel su SharePoint
- Credenziali **Gmail OAuth**
- GA4 Property ID (formato numerico, es. `123456789`)

---

## Configurazione prima dell'uso

1. Importa `workflow_sc4_conversione_ecommerce.json` in n8n
2. Nodo **Fetch GA4**: sostituisci `YOUR_GA4_PROPERTY_ID` nell'URL; aggiorna il body della request per adattare le dimensioni alle tue categorie effettive GA4 (verifica che `itemCategory` corrisponda alla tua dimensione)
3. Nodo **Code**: aggiusta i nomi delle dimension values (`desktop`, `mobile`) ai valori esatti restituiti da GA4 (spesso sono `desktop`, `mobile`, `tablet`)
4. Nodo **Excel SharePoint**: sostituisci `YOUR_SHAREPOINT_WORKBOOK_ID`
5. Nodo **Gmail**: sostituisci `ecommerce@YOUR_COMPANY.com`

---

## Valori da sostituire nel JSON

| Placeholder | Cosa inserire |
|---|---|
| `YOUR_GA4_PROPERTY_ID` | ID numerico della GA4 Property (dal pannello GA4) |
| `YOUR_SHAREPOINT_WORKBOOK_ID` | ID del file Excel su SharePoint |
| `ecommerce@YOUR_COMPANY.com` | Email team e-commerce |

---

## Concetti chiave appresi

- **GA4 Data API** via HTTP Request (non esiste nodo nativo n8n per GA4)
- Calcolo metrics derivate (CR, bps) dentro Code node
- Separazione device type dal body della GA4 response
- Pattern: external API → compute → store → report

---

## Guida completa

[→ Apri la guida HTML dettagliata](guida_n8n_conversione_ecommerce.html)
