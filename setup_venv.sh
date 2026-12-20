#!/bin/bash
# ── Setup Ambiente Virtuale Python — Analisi Trasversale ──────────────────
# macOS / Linux — eseguire con: bash setup_venv.sh

echo ""
echo "============================================================"
echo " Setup Ambiente Virtuale — Analisi Trasversale"
echo "============================================================"
echo ""

# Verifica Python 3
if ! command -v python3 &> /dev/null; then
    echo "[ERRORE] python3 non trovato. Installa Python 3.10+."
    exit 1
fi

echo "[1/4] Creazione virtual environment..."
python3 -m venv venv

echo "[2/4] Attivazione virtual environment..."
source venv/bin/activate

echo "[3/4] Upgrade pip..."
pip install --upgrade pip --quiet

echo "[4/4] Installazione dipendenze..."
pip install -r requirements.txt

echo ""
echo "============================================================"
echo " Setup completato!"
echo ""
echo " Per attivare l'ambiente nelle sessioni future:"
echo "   source venv/bin/activate"
echo ""
echo " Per disattivare:"
echo "   deactivate"
echo "============================================================"
echo ""
