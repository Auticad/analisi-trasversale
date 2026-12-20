@echo off
REM ── Setup Ambiente Virtuale Python — Analisi Trasversale ──────────────────
REM Eseguire con doppio click oppure da terminale: setup_venv.bat

echo.
echo ============================================================
echo  Setup Ambiente Virtuale — Analisi Trasversale
echo ============================================================
echo.

REM Verifica Python installato
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRORE] Python non trovato. Installa Python 3.10+ da python.org
    pause
    exit /b 1
)

echo [1/4] Creazione virtual environment...
python -m venv venv
if errorlevel 1 (
    echo [ERRORE] Impossibile creare il virtual environment.
    pause
    exit /b 1
)

echo [2/4] Attivazione virtual environment...
call venv\Scripts\activate.bat

echo [3/4] Upgrade pip...
python -m pip install --upgrade pip --quiet

echo [4/4] Installazione dipendenze da requirements.txt...
pip install -r requirements.txt

echo.
echo ============================================================
echo  Setup completato!
echo.
echo  Per attivare l'ambiente nelle sessioni future:
echo    venv\Scripts\activate
echo.
echo  Per eseguire uno script Python:
echo    python scenario1_vendite_campagna\slopegraph.py
echo ============================================================
echo.
pause
