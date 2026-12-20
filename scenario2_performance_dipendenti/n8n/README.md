# Workflow n8n — Slopegraph S2 — Performance Dipendenti Q1 vs Q4

**Trigger:** Schedule — 15 dicembre ore 08:00 (fine anno)
**Nodi:** 6 · **Complessità:** ⚡⚡⚡ Avanzato

---

## Cosa fa

Il 15 dicembre recupera automaticamente i punteggi di performance da un sistema HR via API REST, li scrive su Excel per archivio/revisione manuale, calcola il delta Q1→Q4 con classificazione automatica (Miglioramento Significativo / Miglioramento / Stabile / Peggioramento), filtra i casi con variazione maggiore di 10 punti e notifica l'HR Manager con un report HTML.

---

## Schema del flusso

```
Schedule Trigger (15 dic)
        │
  HTTP Request → API HR system
        │
  Microsoft Excel — Scrivi dati grezzi
        │
  Code — Calcola Δ e classifica
        │
  Filter — |Δ| > 10 punti
        │
  Gmail — Report HR Manager
```

---

## Nodi utilizzati

| Nodo | Tipo n8n | Funzione |
|---|---|---|
| Trigger fine anno | Schedule Trigger | Esecuzione il 15 dicembre |
| Fetch dati HR via API | HTTP Request | GET al sistema HR (Personio, BambooHR, Workday, etc.) |
| Scrivi dati su Excel | Microsoft Excel 365 | Append righe nel tab Dati HR |
| Calcola delta e classifica | Code (JS) | Q4-Q1, IF switch per categoria |
| Filtra casi significativi | Filter | Passa solo i dipendenti con variazione >10pt |
| Gmail HR Manager | Gmail | Report HTML con lista casi rilevanti |

---

## Prerequisiti

- n8n installato
- Credenziali **Microsoft 365 OAuth** per Excel
- **API del sistema HR** con endpoint che restituisce `q1_score` e `q4_score` per dipendente
- Credenziali **Gmail OAuth**
- File `slopegraph_performance_dipendenti.xlsx` su OneDrive

---

## Configurazione prima dell'uso

1. Importa `workflow_sc2_performance_dipendenti.json` in n8n
2. Nodo **Fetch dati HR via API**: sostituisci `YOUR_HR_SYSTEM_API` con l'URL del tuo sistema HR; aggiungi il token di autenticazione nelle credenziali Header Auth; verifica i nomi dei campi JSON (`q1_score`, `q4_score`, `employee_name`, etc.) e aggiorna il nodo Code di conseguenza
3. Nodo **Scrivi dati su Excel**: sostituisci `YOUR_WORKBOOK_ID`
4. Nodo **Gmail**: sostituisci `hr@YOUR_COMPANY.com`
5. Personalizza la soglia nel nodo Filter (attualmente 10 pt) secondo le tue policy HR

---

## Valori da sostituire nel JSON

| Placeholder | Cosa inserire |
|---|---|
| `YOUR_HR_SYSTEM_API` | URL base API sistema HR (es. `https://api.personio.de/v1`) |
| `YOUR_WORKBOOK_ID` | ID del file Excel su OneDrive |
| `hr@YOUR_COMPANY.com` | Email HR Manager destinatario |

---

## Concetti chiave appresi

- **Filter node** per isolare i casi rilevanti prima di notificare
- Scrittura su Excel come step intermedio di archivio/revisione
- `Math.abs()` in JavaScript per filtrare su valore assoluto del delta
- Pattern: API system → Excel backup → analysis → conditional notify

---

## Guida completa

[→ Apri la guida HTML dettagliata](guida_n8n_performance_dipendenti.html)
