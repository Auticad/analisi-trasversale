"""Genera tutti gli slopegraph e la pagina di galleria.

Uso:  python -m analisi_trasversale            # tutti gli scenari
      python -m analisi_trasversale s04 s09    # solo quelli indicati
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

from . import __version__
from .scenari import SCENARI, Scenario
from .slopegraph import disegna

RADICE = Path(__file__).resolve().parents[1]
IMMAGINI = RADICE / "docs" / "img"

PAGINA = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Analisi trasversale: dieci confronti prima e dopo</title>
<meta name="description" content="Dieci scenari di analisi con slopegraph, generati in Python da dati inventati.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono&display=swap" rel="stylesheet">
<style>
  body {{ background: #fff; color: #222; font-family: "IBM Plex Sans", system-ui, sans-serif; line-height: 1.55;
         max-width: 860px; margin: 0 auto; padding: 24px 18px 48px; }}
  h1 {{ font-size: 1.7rem; margin-bottom: 4px; }}
  h2 {{ color: #b8860b; border-bottom: 2px solid #e6a817; padding-bottom: 4px; margin-top: 44px; font-size: 1.2rem; }}
  p.intro {{ color: #555; }}
  figure {{ margin: 14px 0 6px; }}
  img {{ width: 100%; height: auto; border: 1px solid #eee; }}
  table {{ border-collapse: collapse; width: 100%; margin: 10px 0; font-size: .94rem; }}
  th, td {{ text-align: left; padding: 5px 8px; border-bottom: 1px solid #eee; vertical-align: top; }}
  th {{ width: 55%; font-weight: 400; color: #555; }}
  td {{ font-family: "IBM Plex Mono", monospace; }}
  .nota {{ background: #fff8e1; border-left: 3px solid #e6a817; padding: 8px 12px; font-size: .92rem; }}
  nav a {{ margin-right: 10px; white-space: nowrap; }}
  a {{ color: #1565c0; }}
  footer {{ margin-top: 48px; color: #666; font-size: .9rem; }}
  @media print {{ section {{ break-inside: avoid; }} }}
</style>
</head>
<body>
<h1>Analisi trasversale</h1>
<p class="intro">Dieci confronti «prima e dopo» resi con uno slopegraph: la pendenza di ogni linea mostra direzione
e intensità del cambiamento. Grafici e numeri sono generati da <code>python -m analisi_trasversale</code>
a partire dai file in <code>dati/</code>. <strong>Tutti i dati sono inventati.</strong></p>
<nav>{indice}</nav>
{sezioni}
<footer>Versione {versione} · <a href="https://github.com/Auticad/analisi-trasversale">codice su GitHub</a> ·
Pietro Cammise · licenza MIT</footer>
</body>
</html>
"""

SEZIONE = """<section id="{codice}">
<h2>{numero}. {titolo}</h2>
<p>{sottotitolo}</p>
<figure><a href="img/{codice}.svg"><img src="img/{codice}.png" alt="{alt}" width="1290" height="{altezza}" loading="lazy"></a></figure>
<table>{righe}</table>
<p class="nota">{nota}</p>
</section>"""


def _sezione(numero: int, scenario: Scenario, altezza: int) -> str:
    righe = "".join(f"<tr><th>{html.escape(k)}</th><td>{html.escape(v)}</td></tr>"
                    for k, v in scenario.indicatori.items())
    alt = f"Slopegraph: {scenario.titolo}. A sinistra {scenario.etichetta_sx}, a destra {scenario.etichetta_dx}."
    return SEZIONE.format(codice=scenario.codice, numero=numero, titolo=html.escape(scenario.titolo),
                          sottotitolo=html.escape(scenario.sottotitolo), alt=html.escape(alt), altezza=altezza,
                          righe=righe, nota=html.escape(scenario.nota))


def main(argomenti: list[str]) -> int:
    scelti = [a.lower() for a in argomenti]
    sezioni, indice = [], []
    for numero, costruisci in enumerate(SCENARI, start=1):
        scenario = costruisci()
        if scelti and not any(scenario.codice.startswith(s) for s in scelti):
            continue
        figura = disegna(scenario.dati, titolo=scenario.titolo, sottotitolo=scenario.sottotitolo,
                         etichetta_sx=scenario.etichetta_sx, etichetta_dx=scenario.etichetta_dx,
                         legenda=scenario.legenda, decimali=scenario.decimali, suffisso=scenario.suffisso,
                         percorso=IMMAGINI / scenario.codice)
        altezza = round(figura.get_figheight() * 150)
        sezioni.append(_sezione(numero, scenario, altezza))
        indice.append(f'<a href="#{scenario.codice}">{numero}. {html.escape(scenario.etichetta_sx)} → '
                      f'{html.escape(scenario.etichetta_dx)}</a>')
        print(f"{scenario.codice:28s} {len(scenario.dati):2d} voci  -> docs/img/{scenario.codice}.png, .svg")
    if not scelti:   # la galleria si riscrive solo quando si generano tutti gli scenari
        pagina = PAGINA.format(indice="\n".join(indice), sezioni="\n".join(sezioni), versione=__version__)
        (RADICE / "docs" / "index.html").write_text(pagina, encoding="utf-8", newline="\n")
        print("docs/index.html")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
