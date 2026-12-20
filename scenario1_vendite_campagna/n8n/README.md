# Workflow n8n — Slopegraph S1 — Vendite Pre/Post Campagna

**Trigger:** Schedule — 1° di ogni mese ore 07:00
**Nodi:** 5 · **Complessità:** ⚡⚡ Intermedio

---

## Cosa fa

Legge i dati di vendita da un file Excel su OneDrive, li aggrega per categoria e periodo (Pre vs Post campagna), calcola la variazione percentuale tramite un nodo Code JavaScript, invia i risultati a un Push Dataset Power BI e notifica via Gmail il completamento del processo.

---

## Schema del flusso

```
Schedule Trigger (1° mese)
        │
  Leggi Excel 365 (OneDrive)
        │
  Code — Aggrega vendite per categoria
        │
  HTTP Request → Push Power BI
        │
  Gmail — Notifica completamento
```

---

## Nodi utilizzati

| Nodo | Tipo n8n | Funzione |
|---|---|---|
| Trigger mensile | Schedule Trigger | Esecuzione il 1° di ogni mese ore 07:00 |
| Leggi Excel 365 OneDrive | Microsoft Excel 365 | Lettura dati grezzi dal workbook su OneDrive |
| Aggrega vendite per categoria | Code (JS) | SUMIF in JavaScript per categoria×periodo |
| Push a Power BI | HTTP Request | POST al Push Dataset API |
| Gmail notifica completamento | Gmail | Email di conferma al responsabile marketing |

---

## Prerequisiti

- n8n installato (locale o cloud)
- Credenziali **Microsoft 365 OAuth** per Excel
- Credenziali **Gmail OAuth**
- File `slopegraph_vendite_campagna.xlsx` caricato su OneDrive
- **Power BI Push Dataset** configurato con le colonne: `categoria, pre, post, delta_pct, class`

---

## Configurazione prima dell'uso

1. Importa `workflow_sc1_vendite_campagna.json` in n8n
2. Nodo **Leggi Excel 365 OneDrive**: sostituisci `YOUR_WORKBOOK_ID` con l'ID del file su OneDrive (trovalo nell'URL quando apri il file in Excel Online)
3. Nodo **Push a Power BI**: sostituisci `YOUR_DATASET_ID` con l'ID del tuo Push Dataset e configura il token Bearer
4. Nodo **Gmail**: sostituisci `YOUR_EMAIL` con l'indirizzo destinatario
5. Configura le credenziali Microsoft 365 e Gmail in n8n Settings → Credentials
6. Testa manualmente prima di attivare lo schedule

---

## Valori da sostituire nel JSON

| Placeholder | Cosa inserire |
|---|---|
| `YOUR_WORKBOOK_ID` | ID del file Excel su OneDrive (dall'URL Excel Online) |
| `YOUR_DATASET_ID` | ID del Push Dataset Power BI |
| `YOUR_EMAIL` | Indirizzo email destinatario del report |

---

## Concetti chiave appresi

- Lettura dati da Excel 365 via n8n (alternativa a IMAP/webhook)
- Aggregazione dati in JavaScript dentro Code node (SUMIF logic)
- Pattern sequenziale: extract → transform → load → notify
- Power BI Push Dataset come destinazione diretta senza gateway

---

## Guida completa

[→ Apri la guida HTML dettagliata](guida_n8n_vendite_campagna.html)
