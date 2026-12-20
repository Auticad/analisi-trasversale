"""Disegno di uno slopegraph (grafico a pendenza) con matplotlib.

Uno slopegraph confronta due stati della stessa voce: a sinistra il valore di
partenza, a destra quello di arrivo. La pendenza mostra direzione e intensità.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # nessuna finestra: serve solo il file

import matplotlib.pyplot as plt
import pandas as pd

# identificativi fissi nei file SVG: rigenerare non cambia i file se i dati non cambiano
plt.rcParams["svg.hashsalt"] = "analisi-trasversale"

# Colori distinguibili anche con daltonismo (tavolozza Okabe-Ito).
# Il colore segue il significato del gruppo, non la posizione della riga.
COLORI = {
    "positivo": "#0072B2",   # blu
    "negativo": "#D55E00",   # vermiglio
    "neutro": "#8A8A8A",     # grigio
    "evidenza": "#009E73",   # verde bluastro
}
INCHIOSTRO = "#222222"
INCHIOSTRO_TENUE = "#666666"


def formatta(valore: float, decimali: int = 0, suffisso: str = "") -> str:
    """Numero in formato italiano: punto per le migliaia, virgola per i decimali."""
    testo = f"{valore:,.{decimali}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    return f"{testo}{suffisso}"


def _distanzia(posizioni: list[float], minimo: float) -> list[float]:
    """Sposta le etichette quel tanto che basta perché non si sovrappongano.

    Le etichette troppo vicine formano un gruppo, distribuito a passo ``minimo``
    attorno alla media delle posizioni vere; quelle isolate restano dove sono.
    """
    ordine = sorted(range(len(posizioni)), key=lambda i: posizioni[i])
    gruppi: list[list[int]] = []
    for indice in ordine:
        gruppi.append([indice])
        while len(gruppi) > 1:
            sotto, sopra = gruppi[-2], gruppi[-1]
            centro_sotto = sum(posizioni[i] for i in sotto) / len(sotto)
            centro_sopra = sum(posizioni[i] for i in sopra) / len(sopra)
            cima_sotto = centro_sotto + (len(sotto) - 1) * minimo / 2
            base_sopra = centro_sopra - (len(sopra) - 1) * minimo / 2
            if base_sopra - cima_sotto >= minimo:
                break
            gruppi[-2:] = [sotto + sopra]
    nuove = list(posizioni)
    for gruppo in gruppi:
        centro = sum(posizioni[i] for i in gruppo) / len(gruppo)
        for passo, indice in enumerate(gruppo):
            nuove[indice] = centro + (passo - (len(gruppo) - 1) / 2) * minimo
    return nuove


def disegna(
    dati: pd.DataFrame,
    *,
    titolo: str,
    sottotitolo: str,
    etichetta_sx: str,
    etichetta_dx: str,
    legenda: dict[str, str],
    decimali: int = 0,
    suffisso: str = "",
    percorso: Path | None = None,
) -> plt.Figure:
    """Disegna lo slopegraph e, se richiesto, lo salva in PNG e SVG.

    ``dati`` ha le colonne ``voce``, ``sx``, ``dx`` e ``gruppo``; ``gruppo`` è una
    chiave di ``COLORI``. ``legenda`` associa a ogni gruppo il testo da mostrare.
    """
    mancanti = {"voce", "sx", "dx", "gruppo"} - set(dati.columns)
    if mancanti:
        raise ValueError(f"colonne mancanti: {sorted(mancanti)}")

    altezza = max(5.5, 0.52 * len(dati) + 2.6)
    figura, assi = plt.subplots(figsize=(8.6, altezza))

    valori = pd.concat([dati["sx"], dati["dx"]])
    ampiezza = float(valori.max() - valori.min()) or 1.0
    minimo = ampiezza * 0.045
    y_sx = _distanzia(dati["sx"].tolist(), minimo)
    y_dx = _distanzia(dati["dx"].tolist(), minimo)

    for (_, riga), ys, yd in zip(dati.iterrows(), y_sx, y_dx):
        colore = COLORI[riga["gruppo"]]
        assi.plot([0, 1], [riga["sx"], riga["dx"]], color=colore, linewidth=2,
                  marker="o", markersize=6, markeredgecolor="white", markeredgewidth=1.2,
                  solid_capstyle="round", zorder=3)
        # un trattino sottile collega il punto all'etichetta quando questa è stata spostata
        for x_punto, x_testo, y_vero, y_testo in ((0, -0.07, riga["sx"], ys), (1, 1.07, riga["dx"], yd)):
            if abs(y_testo - y_vero) > minimo * 0.25:
                assi.plot([x_punto + (x_testo - x_punto) * 0.25, x_testo * 0.985 + x_punto * 0.015],
                          [y_vero, y_testo], color="#B5B5B5", linewidth=0.7, zorder=2)
        assi.text(-0.08, ys, f"{riga['voce']}  {formatta(riga['sx'], decimali, suffisso)}",
                  ha="right", va="center", fontsize=9.5, color=INCHIOSTRO)
        assi.text(1.08, yd, f"{formatta(riga['dx'], decimali, suffisso)}  {riga['voce']}",
                  ha="left", va="center", fontsize=9.5, color=INCHIOSTRO)

    for x, testo in ((0, etichetta_sx), (1, etichetta_dx)):
        assi.axvline(x, color="#DDDDDD", linewidth=1, zorder=1)
        assi.text(x, 1.02, testo, transform=assi.get_xaxis_transform(), ha="center",
                  va="bottom", fontsize=10.5, fontweight="bold", color=INCHIOSTRO)

    presenti = [g for g in legenda if g in set(dati["gruppo"])]
    maniglie = [plt.Line2D([0], [0], color=COLORI[g], linewidth=2, marker="o", markersize=6,
                           markeredgecolor="white", label=legenda[g]) for g in presenti]
    if len(maniglie) > 1:
        assi.legend(handles=maniglie, loc="upper center", bbox_to_anchor=(0.5, -0.03),
                    ncol=len(maniglie), frameon=False, fontsize=9, labelcolor=INCHIOSTRO)

    assi.set_xlim(-0.95, 1.95)
    margine = ampiezza * 0.08
    assi.set_ylim(min(min(y_sx), min(y_dx)) - margine, max(max(y_sx), max(y_dx)) + margine)
    assi.axis("off")

    figura.text(0.04, 0.965, titolo, fontsize=14, fontweight="bold", color=INCHIOSTRO, va="top")
    figura.text(0.04, 0.925, sottotitolo, fontsize=9.5, color=INCHIOSTRO_TENUE, va="top")
    figura.subplots_adjust(left=0.04, right=0.96, top=0.84, bottom=0.09)

    if percorso is not None:
        percorso.parent.mkdir(parents=True, exist_ok=True)
        figura.savefig(percorso.with_suffix(".png"), dpi=150, facecolor="white")
        figura.savefig(percorso.with_suffix(".svg"), facecolor="white", metadata={"Date": None})
        plt.close(figura)
    return figura
