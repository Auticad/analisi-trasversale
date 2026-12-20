# Workflow n8n — Slopegraph S3 — Costi Produzione Stabilimento A vs B

**Trigger:** Email IMAP — triggered all'arrivo di email con allegato CSV
**Nodi:** 5 · **Complessità:** ⚡⚡⚡ Avanzato

---

## Cosa fa

Monitora una casella email IMAP in attesa di email con allegati CSV dei report costi. All'arrivo, estrae l'allegato, lo parsifica come CSV, raggruppa i dati per linea di prodotto e stabilimento, calcola il differenziale percentuale e il segnale (🔴/🟢/⚪), scrive i risultati in Excel e invia un alert via Gmail se la varianza supera la soglia del 15%.

---

## Schema del flusso

```
Email IMAP — polling (allegato CSV)
        │
  Extract From File — parse CSV
        │
  Code — raggruppa e calcola varianza
        │
  Microsoft Excel — Salva consolidato
        │
  Gmail — Alert varianza critica
```

---

## Nodi utilizzati

| Nodo | Tipo n8n | Funzione |
|---|---|---|
| Email IMAP con report CSV | Email Read IMAP | Polling casella email, attende allegato CSV |
| Estrai allegati CSV | Extract From File | Parsing CSV con delimiter `;` |
| Calcola costo unitario e varianza | Code (JS) | Group by linea+stabilimento, calcola Δ% |
| Salva Excel consolidato | Microsoft Excel 365 | Append dati elaborati nel workbook |
| Gmail alert varianza critica | Gmail | Email alert se segnale = 🔴 |

---

## Prerequisiti

- n8n installato
- Credenziali **IMAP** per la casella email che riceve i report (host, porta, user, password)
- Credenziali **Microsoft 365 OAuth** per Excel
- Credenziali **Gmail OAuth**
- I CSV degli stabilimenti devono avere colonne: `Linea_Prodotto`, `Stabilimento`, `Costo_Unitario`

---

## Configurazione prima dell'uso

1. Importa `workflow_sc3_costi_produzione.json` in n8n
2. Nodo **Email IMAP**: configura le credenziali IMAP della casella email dedicata; considera di aggiungere un filtro sul subject (`filterType: 'from'` o filtro su soggetto 'Report Costi')
3. Nodo **Estrai CSV**: verifica il delimiter (default `;`); se i file usano la virgola come separatore, cambia a `,`
4. Nodo **Code**: adatta i nomi dei campi (`r.Linea_Prodotto`, `r.Stabilimento`, `r.Costo_Unitario`) ai nomi reali del CSV
5. Nodo **Excel**: sostituisci `YOUR_WORKBOOK_ID`
6. Nodo **Gmail**: sostituisci `ops@YOUR_COMPANY.com`

---

## Valori da sostituire nel JSON

| Placeholder | Cosa inserire |
|---|---|
| `YOUR_WORKBOOK_ID` | ID del file Excel consolidato su OneDrive |
| `ops@YOUR_COMPANY.com` | Email Operations Manager per gli alert |

---

## Concetti chiave appresi

- **Email IMAP Trigger** come alternativa al webhook per input da sistemi legacy
- **Extract From File** per parsing CSV binario ricevuto come allegato
- Pattern event-driven: l'arrivo dell'email è il trigger, non un timer
- Gestione differenziale: solo alert condizionale, nessuna notifica per dati normali

---

## Guida completa

[→ Apri la guida HTML dettagliata](guida_n8n_costi_produzione.html)
