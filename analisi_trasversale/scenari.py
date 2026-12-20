"""I dieci scenari: lettura dei dati, calcoli e tabella per lo slopegraph.

Ogni funzione restituisce uno ``Scenario``. I dati stanno in ``dati/*.csv``:
quelli degli scenari 1-7 vengono dai workbook Excel (vedi
``tools/estrai_dati_da_excel.py``), quelli degli scenari 8-10 sono sintetici
(vedi ``sintetici.py``). Tutti i dati sono inventati a scopo dimostrativo.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

DATI = Path(__file__).resolve().parents[1] / "dati"


@dataclass
class Scenario:
    codice: str                 # nome del file in uscita, es. "s01_vendite_campagna"
    titolo: str
    sottotitolo: str
    etichetta_sx: str
    etichetta_dx: str
    dati: pd.DataFrame          # colonne: voce, sx, dx, gruppo
    legenda: dict[str, str]
    decimali: int = 0
    suffisso: str = ""
    indicatori: dict[str, str] = field(default_factory=dict)   # numeri di sintesi, già formattati
    nota: str = ""              # che cosa è calcolato e che cosa è solo d'esempio


def _leggi(nome: str) -> pd.DataFrame:
    return pd.read_csv(DATI / nome)


def _pct(valore: float, decimali: int = 1) -> str:
    return f"{valore:+.{decimali}f} %".replace(".", ",")


def _euro(valore: float) -> str:
    return f"{valore:,.0f} €".replace(",", ".")


# --- 1. Vendite prima e dopo una campagna -------------------------------------

def vendite_campagna(soglia_ok: float = 10.0) -> Scenario:
    righe = _leggi("s01_vendite.csv")
    righe["fatturato"] = righe["unita"] * righe["prezzo_medio"]
    tabella = righe.pivot(index="categoria", columns="periodo", values="fatturato")
    tabella = tabella.rename(columns={"Pre-Campagna": "sx", "Post-Campagna": "dx"})
    tabella["crescita"] = (tabella["dx"] / tabella["sx"] - 1) * 100
    tabella["gruppo"] = np.select(
        [tabella["crescita"] >= soglia_ok, tabella["crescita"] < 0], ["positivo", "negativo"], "neutro")
    tabella = tabella.reset_index().rename(columns={"categoria": "voce"})
    totale_pre, totale_post = tabella["sx"].sum(), tabella["dx"].sum()
    return Scenario(
        codice="s01_vendite_campagna",
        titolo="Vendite prima e dopo la campagna",
        sottotitolo="Fatturato per categoria, febbraio e aprile 2025 (dati inventati)",
        etichetta_sx="Prima della campagna", etichetta_dx="Dopo la campagna",
        dati=tabella[["voce", "sx", "dx", "gruppo"]],
        legenda={"positivo": f"crescita di almeno il {soglia_ok:.0f} %", "neutro": "crescita inferiore",
                 "negativo": "calo"},
        suffisso=" €",
        indicatori={
            "Fatturato prima": _euro(totale_pre), "Fatturato dopo": _euro(totale_post),
            "Variazione": _pct((totale_post / totale_pre - 1) * 100),
            "Categorie in calo": str(int((tabella["crescita"] < 0).sum())),
        },
        nota="Fatturato = unità vendute × prezzo medio. Soglia di crescita dal foglio Configurazione.",
    )


# --- 2. Punteggi dei dipendenti, primo e quarto trimestre ---------------------

def performance_dipendenti(soglia: float = 5.0) -> Scenario:
    tabella = _leggi("s02_performance.csv").rename(columns={"dipendente": "voce", "q1": "sx", "q4": "dx"})
    tabella["delta"] = tabella["dx"] - tabella["sx"]
    tabella["gruppo"] = np.select(
        [tabella["delta"] > soglia, tabella["delta"] < -soglia], ["positivo", "negativo"], "neutro")
    per_reparto = tabella.groupby("reparto")["delta"].mean()
    return Scenario(
        codice="s02_performance_dipendenti",
        titolo="Valutazioni dei dipendenti: inizio e fine anno",
        sottotitolo="Punteggio su 100 nel primo e nel quarto trimestre (nomi e dati inventati)",
        etichetta_sx="1° trimestre", etichetta_dx="4° trimestre",
        dati=tabella[["voce", "sx", "dx", "gruppo"]],
        legenda={"positivo": f"miglioramento oltre {soglia:.0f} punti", "neutro": "stabile",
                 "negativo": f"peggioramento oltre {soglia:.0f} punti"},
        indicatori={
            "Miglioramenti significativi": str(int((tabella["gruppo"] == "positivo").sum())),
            "Peggioramenti": str(int((tabella["gruppo"] == "negativo").sum())),
            "Reparto con la crescita media più alta": f"{per_reparto.idxmax()} ({per_reparto.max():+.1f})".replace(".", ","),
        },
        nota="Classi definite dalla differenza tra i due punteggi, con soglia di 5 punti.",
    )


# --- 3. Costi unitari in due stabilimenti -------------------------------------

def costi_produzione(soglia_allerta: float = 15.0) -> Scenario:
    tabella = _leggi("s03_costi.csv").rename(columns={"linea": "voce", "costo_a": "sx", "costo_b": "dx"})
    tabella["varianza"] = (tabella["dx"] / tabella["sx"] - 1) * 100
    tabella["gruppo"] = np.select(
        [tabella["varianza"] >= soglia_allerta, tabella["varianza"] < 0], ["negativo", "positivo"], "neutro")
    medio_a = np.average(tabella["sx"], weights=tabella["volume_a"])
    medio_b = np.average(tabella["dx"], weights=tabella["volume_b"])
    return Scenario(
        codice="s03_costi_produzione",
        titolo="Costo unitario per linea: due stabilimenti a confronto",
        sottotitolo="Euro per unità prodotta, anno 2024 (dati inventati)",
        etichetta_sx="Stabilimento A", etichetta_dx="Stabilimento B",
        dati=tabella[["voce", "sx", "dx", "gruppo"]],
        legenda={"negativo": f"B costa almeno il {soglia_allerta:.0f} % in più", "neutro": "B costa poco di più",
                 "positivo": "B costa meno"},
        decimali=1, suffisso=" €",
        indicatori={
            "Costo medio ponderato A": f"{medio_a:.2f} €".replace(".", ","),
            "Costo medio ponderato B": f"{medio_b:.2f} €".replace(".", ","),
            "Linee oltre la soglia": str(int((tabella["gruppo"] == "negativo").sum())),
            "Linee dove B costa meno": str(int((tabella["gruppo"] == "positivo").sum())),
        },
        nota="Il costo medio è ponderato sui volumi di ciascuno stabilimento.",
    )


# --- 4. Tasso di conversione da computer e da telefono ------------------------

def conversione_ecommerce(soglia_bps: float = 150.0) -> Scenario:
    tabella = _leggi("s04_conversione.csv")
    tabella["sx"] = tabella["transazioni_desktop"] / tabella["sessioni_desktop"] * 100
    tabella["dx"] = tabella["transazioni_mobile"] / tabella["sessioni_mobile"] * 100
    tabella["divario_bps"] = (tabella["sx"] - tabella["dx"]) * 100
    tabella["gruppo"] = np.select(
        [tabella["divario_bps"] >= soglia_bps, tabella["divario_bps"] < 0], ["negativo", "positivo"], "neutro")
    cr_desktop = tabella["transazioni_desktop"].sum() / tabella["sessioni_desktop"].sum() * 100
    cr_mobile = tabella["transazioni_mobile"].sum() / tabella["sessioni_mobile"].sum() * 100
    return Scenario(
        codice="s04_conversione_ecommerce",
        titolo="Tasso di conversione: computer e telefono",
        sottotitolo="Transazioni ogni 100 sessioni, per categoria, una settimana (dati inventati)",
        etichetta_sx="Computer", etichetta_dx="Telefono",
        dati=tabella.rename(columns={"categoria": "voce"})[["voce", "sx", "dx", "gruppo"]],
        legenda={"negativo": f"telefono sotto di almeno {soglia_bps:.0f} punti base", "neutro": "divario contenuto",
                 "positivo": "telefono meglio del computer"},
        decimali=2, suffisso=" %",
        indicatori={
            "Conversione da computer": f"{cr_desktop:.2f} %".replace(".", ","),
            "Conversione da telefono": f"{cr_mobile:.2f} %".replace(".", ","),
            "Divario complessivo": f"{(cr_desktop - cr_mobile) * 100:.0f} punti base",
            "Categorie con divario oltre la soglia": str(int((tabella["gruppo"] == "negativo").sum())),
        },
        nota="Conversione = transazioni / sessioni. 100 punti base = 1 punto percentuale.",
    )


# --- 5. Emissioni: anno di riferimento e anno corrente ------------------------

def emissioni_co2() -> Scenario:
    tabella = _leggi("s05_emissioni.csv").rename(
        columns={"divisione": "voce", "anno_base": "sx", "anno_corrente": "dx"})
    tabella["riduzione"] = (1 - tabella["dx"] / tabella["sx"]) * 100
    tabella["gruppo"] = np.select(
        [tabella["riduzione"] >= tabella["target_pct"], tabella["riduzione"] < 0], ["positivo", "negativo"], "neutro")
    totale = (1 - tabella["dx"].sum() / tabella["sx"].sum()) * 100
    return Scenario(
        codice="s05_emissioni_co2",
        titolo="Emissioni per divisione: 2019 e 2024",
        sottotitolo="Tonnellate di CO2 equivalente, ambiti 1 e 2 (dati inventati)",
        etichetta_sx="2019 (riferimento)", etichetta_dx="2024",
        dati=tabella[["voce", "sx", "dx", "gruppo"]],
        legenda={"positivo": "obiettivo di riduzione raggiunto", "neutro": "riduzione sotto l'obiettivo",
                 "negativo": "emissioni aumentate"},
        suffisso=" t",
        indicatori={
            "Riduzione complessiva": f"{totale:.1f} %".replace(".", ","),
            "Divisioni che raggiungono l'obiettivo": f"{int((tabella['gruppo'] == 'positivo').sum())} su {len(tabella)}",
            "Divisioni con emissioni in aumento": str(int((tabella["gruppo"] == "negativo").sum())),
        },
        nota="Ogni divisione ha un proprio obiettivo di riduzione, letto dal foglio dei dati.",
    )


# --- 6. Ribilanciamento di un portafoglio -------------------------------------

def _rischio(pesi: np.ndarray, volatilita: np.ndarray, correlazione: float) -> float:
    """Volatilità annua del portafoglio con la stessa correlazione tra tutte le coppie."""
    matrice = np.full((len(pesi), len(pesi)), correlazione)
    np.fill_diagonal(matrice, 1.0)
    covarianza = matrice * np.outer(volatilita, volatilita)
    return float(np.sqrt(pesi @ covarianza @ pesi))


def portafoglio(soglia: float = 0.05, correlazione: float = 0.43, confidenza: float = 0.95) -> Scenario:
    tabella = _leggi("s06_portafoglio.csv").merge(_leggi("s06_volatilita.csv"), on="asset")
    tabella["valore"] = tabella["quantita"] * tabella["prezzo"]
    totale = tabella["valore"].sum()
    tabella["peso"] = tabella["valore"] / totale
    tabella["scarto"] = tabella["peso"] - tabella["peso_target"]
    tabella["gruppo"] = np.select(
        [tabella["scarto"] < -soglia, tabella["scarto"] > soglia], ["positivo", "negativo"], "neutro")
    z = NormalDist().inv_cdf(confidenza)
    vol = tabella["volatilita_annua"].to_numpy()
    rischio_prima = _rischio(tabella["peso"].to_numpy(), vol, correlazione)
    rischio_dopo = _rischio(tabella["peso_target"].to_numpy(), vol, correlazione)
    var = lambda sigma: z * sigma / np.sqrt(252) * 100   # perdita di un giorno, % del portafoglio
    grafico = tabella.assign(voce=tabella["asset"], sx=tabella["peso"] * 100, dx=tabella["peso_target"] * 100)
    return Scenario(
        codice="s06_portafoglio",
        titolo="Portafoglio: pesi attuali e pesi dopo il ribilanciamento",
        sottotitolo="Quota di ogni strumento sul valore totale (quantità e prezzi inventati)",
        etichetta_sx="Peso attuale", etichetta_dx="Peso obiettivo",
        dati=grafico[["voce", "sx", "dx", "gruppo"]],
        legenda={"positivo": "da comprare", "negativo": "da vendere",
                 "neutro": f"entro la soglia di {soglia * 100:.0f} punti"},
        decimali=1, suffisso=" %",
        indicatori={
            "Valore del portafoglio": _euro(totale),
            "Strumenti fuori soglia": str(int((tabella["gruppo"] != "neutro").sum())),
            "Concentrazione (indice di Herfindahl)": f"{(tabella['peso'] ** 2).sum():.3f} → {(tabella['peso_target'] ** 2).sum():.3f}".replace(".", ","),
            "Perdita massima attesa in un giorno (95 %)": f"{var(rischio_prima):.2f} % → {var(rischio_dopo):.2f} %".replace(".", ","),
        },
        nota=("Pesi e scarti sono calcolati da quantità e prezzi. Il rischio usa volatilità ipotizzate "
              "(dati/s06_volatilita.csv) e una correlazione uguale per tutte le coppie: è una stima "
              "parametrica d'esempio, non una previsione."),
    )


# --- 7. Manutenzione: vita residua prima e dopo l'intervento ------------------

def manutenzione() -> Scenario:
    vita = _leggi("s07_vita_residua.csv").rename(columns={"macchina": "voce", "rul_prima": "sx", "rul_dopo": "dx"})
    vita["gruppo"] = np.select([vita["sx"] <= 10, vita["dx"] - vita["sx"] >= 10], ["evidenza", "positivo"], "neutro")
    letture = _leggi("s07_telemetria.csv")
    medie = letture.groupby("macchina")[["temperatura", "vibrazioni", "pressione"]].mean()
    # scostamento robusto dal resto del parco macchine: (valore - mediana) / MAD
    mediana = medie.median()
    mad = (medie - mediana).abs().median().replace(0, 1.0)
    indice = ((medie - mediana) / mad).clip(lower=0).mean(axis=1)
    peggiore = indice.idxmax()
    concordanza = indice.rank().corr(-vita.set_index("voce")["sx"].rank())
    return Scenario(
        codice="s07_manutenzione",
        titolo="Vita residua dei macchinari prima e dopo la manutenzione",
        sottotitolo="Giorni stimati al prossimo guasto (valori d'esempio del workbook)",
        etichetta_sx="Prima dell'intervento", etichetta_dx="Dopo l'intervento",
        dati=vita[["voce", "sx", "dx", "gruppo"]],
        legenda={"evidenza": "era critico (10 giorni o meno)", "positivo": "guadagno di almeno 10 giorni",
                 "neutro": "guadagno minore"},
        suffisso=" g",
        indicatori={
            "Macchinari critici prima dell'intervento": str(int((vita["sx"] <= 10).sum())),
            "Guadagno medio di vita residua": f"{(vita['dx'] - vita['sx']).mean():.1f} giorni".replace(".", ","),
            "Macchina più anomala dalla telemetria": f"{peggiore} (indice {indice.max():.1f})".replace(".", ","),
            "Concordanza tra indice e vita residua": f"{concordanza:.2f}".replace(".", ","),
        },
        nota=("La vita residua è un dato d'esempio scritto nel workbook, non l'esito di un modello. "
              "Dalla telemetria (48 letture) si calcola solo un indice di anomalia rispetto al resto del parco "
              "macchine: troppo poche letture per addestrare un modello predittivo."),
    )


# --- 8. Tono delle notizie su sei società -------------------------------------

PAROLE_POSITIVE = {"crescita", "alza", "premia", "record", "supera", "promuovono", "solide", "aumento", "dividendo"}
PAROLE_NEGATIVE = {"calo", "pressione", "taglia", "debole", "indagine", "timori", "perde", "rischio", "bocciano",
                   "debito", "sciopero", "ferma"}


def punteggio_titolo(titolo: str) -> float:
    """Tono di un titolo tra -1 e +1: parole positive meno negative, sul totale trovato."""
    parole = {p.strip(".,:;!?'\"").lower() for p in titolo.split()}
    positive, negative = len(parole & PAROLE_POSITIVE), len(parole & PAROLE_NEGATIVE)
    return 0.0 if positive + negative == 0 else (positive - negative) / (positive + negative)


def sentiment_mercato(soglia: float = 15.0) -> Scenario:
    notizie = _leggi("s08_notizie.csv")
    notizie["tono"] = notizie["titolo"].map(punteggio_titolo) * 100
    tabella = notizie.pivot_table(index="societa", columns="settimana", values="tono", aggfunc="mean")
    tabella = tabella.rename(columns={"Settimana 1": "sx", "Settimana 2": "dx"}).reset_index()
    tabella["delta"] = tabella["dx"] - tabella["sx"]
    tabella["gruppo"] = np.select(
        [tabella["delta"] >= soglia, tabella["delta"] <= -soglia], ["positivo", "negativo"], "neutro")
    return Scenario(
        codice="s08_sentiment_mercato",
        titolo="Tono delle notizie: due settimane a confronto",
        sottotitolo="Indice da -100 a +100 su 20 titoli a settimana per società (società e titoli inventati)",
        etichetta_sx="Settimana 1", etichetta_dx="Settimana 2",
        dati=tabella.rename(columns={"societa": "voce"})[["voce", "sx", "dx", "gruppo"]],
        legenda={"positivo": f"tono migliorato di almeno {soglia:.0f} punti", "neutro": "tono stabile",
                 "negativo": f"tono peggiorato di almeno {soglia:.0f} punti"},
        indicatori={
            "Titoli analizzati": str(len(notizie)),
            "Società con tono in miglioramento": str(int((tabella["gruppo"] == "positivo").sum())),
            "Società con tono in peggioramento": str(int((tabella["gruppo"] == "negativo").sum())),
        },
        nota=("Il tono è contato con un dizionario di poche parole positive e negative: è un metodo "
              "trasparente e limitato, non un modello linguistico. Titoli generati con seme fisso."),
    )


# --- 9. Consumo di energia con una regola appresa -----------------------------

RIDUZIONI = (0, 1, 2, 3)        # gradi di allentamento della temperatura impostata
RISPARMIO_PER_GRADO = 0.07      # quota di consumo risparmiata per ogni grado
ORE_OCCUPATE = range(8, 18)


def _consumo(base: float, gradi: int, disturbo: float) -> float:
    return base * (1 - RISPARMIO_PER_GRADO * gradi) * (1 + disturbo)


def consumo_energetico(seme: int = 9, giorni_apprendimento: int = 60, giorni_prova: int = 7,
                       esplorazione: float = 0.15) -> Scenario:
    zone = _leggi("s09_zone.csv")
    caso = np.random.default_rng(seme)
    righe = []
    for zona in zone.itertuples():
        # una stima del costo per ogni coppia (occupata o vuota, gradi di allentamento)
        stima = np.zeros((2, len(RIDUZIONI)))
        prove = np.zeros_like(stima)
        for _ in range(giorni_apprendimento):
            for ora in range(24):
                occupata = int(ora in ORE_OCCUPATE)
                base = zona.kwh_occupata if occupata else zona.kwh_vuota
                if caso.random() < esplorazione:
                    scelta = int(caso.integers(len(RIDUZIONI)))
                else:
                    scelta = int(np.argmin(np.where(prove[occupata] == 0, -np.inf, stima[occupata])))
                gradi = RIDUZIONI[scelta]
                disagio = zona.peso_comfort * gradi ** 2 if occupata else 0.0
                costo = _consumo(base, gradi, caso.normal(0, 0.05)) + disagio
                prove[occupata, scelta] += 1
                stima[occupata, scelta] += (costo - stima[occupata, scelta]) / prove[occupata, scelta]
        regola = stima.argmin(axis=1)          # allentamento scelto: [zona vuota, zona occupata]
        fisso = appreso = 0.0
        for _ in range(giorni_prova):
            for ora in range(24):
                occupata = int(ora in ORE_OCCUPATE)
                base = zona.kwh_occupata if occupata else zona.kwh_vuota
                disturbo = caso.normal(0, 0.05)   # stesso disturbo per le due regole
                fisso += _consumo(base, 0, disturbo)
                appreso += _consumo(base, RIDUZIONI[regola[occupata]], disturbo)
        righe.append({"voce": zona.zona, "sx": fisso, "dx": appreso,
                      "gradi_vuota": RIDUZIONI[regola[0]], "gradi_occupata": RIDUZIONI[regola[1]]})
    tabella = pd.DataFrame(righe)
    tabella["risparmio"] = (1 - tabella["dx"] / tabella["sx"]) * 100
    tabella["gruppo"] = np.where(tabella["risparmio"] >= 10, "positivo", "neutro")
    totale = (1 - tabella["dx"].sum() / tabella["sx"].sum()) * 100
    return Scenario(
        codice="s09_consumo_energetico",
        titolo="Consumo settimanale per zona: regola fissa e regola appresa",
        sottotitolo="kWh in una settimana di prova, edificio simulato con sei zone (dati inventati)",
        etichetta_sx="Temperatura fissa", etichetta_dx="Regola appresa",
        dati=tabella[["voce", "sx", "dx", "gruppo"]],
        legenda={"positivo": "risparmio di almeno il 10 %", "neutro": "risparmio minore"},
        suffisso=" kWh",
        indicatori={
            "Risparmio complessivo": f"{totale:.1f} %".replace(".", ","),
            "Zone con risparmio di almeno il 10 %": f"{int((tabella['gruppo'] == 'positivo').sum())} su {len(tabella)}",
            "Allentamento medio a zona vuota": f"{tabella['gradi_vuota'].mean():.1f} gradi".replace(".", ","),
            "Allentamento medio a zona occupata": f"{tabella['gradi_occupata'].mean():.1f} gradi".replace(".", ","),
        },
        nota=("La regola è appresa per tentativi (scelta casuale nel 15 % dei casi, altrimenti la migliore "
              "stimata), premiando il consumo basso e penalizzando il disagio nelle ore occupate. "
              "L'edificio è una simulazione: il risparmio del 7 % per grado è un'ipotesi del modello."),
    )


# --- 10. Punteggio ESG per unità aziendale ------------------------------------

# (indicatore, pilastro, peso nel pilastro, True se un valore alto è migliore)
INDICATORI_ESG = [
    ("emissioni_intensita", "Ambiente", 0.6, False),
    ("energia_rinnovabile_pct", "Ambiente", 0.4, True),
    ("infortuni_per_100", "Sociale", 0.4, False),
    ("ore_formazione", "Sociale", 0.3, True),
    ("donne_responsabili_pct", "Sociale", 0.3, True),
    ("politiche_adottate_pct", "Governo", 1.0, True),
]
PESI_PILASTRI = {"Ambiente": 0.4, "Sociale": 0.3, "Governo": 0.3}


def punteggio_esg() -> Scenario:
    righe = _leggi("s10_esg.csv")
    punteggio = pd.Series(0.0, index=righe.index)
    for colonna, pilastro, peso, alto_meglio in INDICATORI_ESG:
        minimo, massimo = righe[colonna].min(), righe[colonna].max()
        scala = (righe[colonna] - minimo) / (massimo - minimo)      # 0-1 su tutte le unità e i due anni
        punteggio += (scala if alto_meglio else 1 - scala) * peso * PESI_PILASTRI[pilastro] * 100
    righe["punteggio"] = punteggio
    tabella = righe.pivot(index="unita", columns="anno", values="punteggio")
    tabella = tabella.rename(columns={2023: "sx", 2024: "dx"}).reset_index()
    tabella["delta"] = tabella["dx"] - tabella["sx"]
    tabella["gruppo"] = np.select([tabella["delta"] >= 5, tabella["delta"] < 0], ["positivo", "negativo"], "neutro")
    migliore = tabella.loc[tabella["delta"].idxmax()]
    return Scenario(
        codice="s10_punteggio_esg",
        titolo="Punteggio di sostenibilità per unità aziendale",
        sottotitolo="Indice da 0 a 100 su sei indicatori, 2023 e 2024 (dati inventati)",
        etichetta_sx="2023", etichetta_dx="2024",
        dati=tabella.rename(columns={"unita": "voce"})[["voce", "sx", "dx", "gruppo"]],
        legenda={"positivo": "miglioramento di almeno 5 punti", "neutro": "miglioramento minore",
                 "negativo": "peggioramento"},
        decimali=1,
        indicatori={
            "Punteggio medio": f"{tabella['sx'].mean():.1f} → {tabella['dx'].mean():.1f}".replace(".", ","),
            "Unità in peggioramento": str(int((tabella["gruppo"] == "negativo").sum())),
            "Miglioramento più ampio": f"{migliore['unita']} ({migliore['delta']:+.1f})".replace(".", ","),
        },
        nota=("Ogni indicatore è riportato su una scala 0-1 tra il minimo e il massimo osservati, poi pesato: "
              "Ambiente 40 %, Sociale 30 %, Governo 30 %. Pesi e indicatori sono una scelta dimostrativa, "
              "non uno standard di rendicontazione."),
    )


SCENARI = [vendite_campagna, performance_dipendenti, costi_produzione, conversione_ecommerce, emissioni_co2,
           portafoglio, manutenzione, sentiment_mercato, consumo_energetico, punteggio_esg]
