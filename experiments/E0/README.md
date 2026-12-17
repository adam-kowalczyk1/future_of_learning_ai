# E0: odtworzenie
```
cd experiments/E0
PY=../../.venv/bin/python      # Python 3.14, mujoco 4.1.0, torch 2.11.0, numpy 2.2.6, pytest
$PY -m pytest -q tests
$PY ode.py && $PY validate_env.py
$PY run.py pilot && $PY analyze.py pilot && $PY redteam.py pilot
$PY run.py final && $PY analyze.py raw && $PY redteam.py raw   # wymaga pustego raw/decisions.csv i zgodnego FROZEN.sha256
```
`env.py` środowisko i dane widoczne dla modelu, `models.py` polityki, `run.py` zbieranie danych, nauka, interwencje, `analyze.py` zamrożona analiza, `redteam.py` próby obalenia. Surowe dane: `raw/*.csv`. Jeden rdzeń, kilka minut.
