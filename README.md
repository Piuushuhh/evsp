# CoolOps

Waste less energy. Stay cool. Save more.

CoolOps provides occupancy-aware energy intelligence and unusual-consumption analysis using official I-BLEND historical campus data. Alerts are investigation leads. Savings estimates are observational, not verified causal effects. See [hardening findings](docs/HARDENING_VERIFICATION.md).

## Start on Windows

From a fresh Command Prompt in the project root, run `start-dev.cmd`. It opens separate backend and frontend windows using this project's Python environment and installed Node packages. Open http://127.0.0.1:5173. Stop by pressing Ctrl+C in both windows and closing them. This works with a Restricted PowerShell policy.

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
cd frontend
npm.cmd install
cd ..
.\.venv\Scripts\python.exe scripts/audit_dataset.py
.\.venv\Scripts\python.exe scripts/preprocess_dataset.py
.\.venv\Scripts\python.exe scripts/train_model.py
.\.venv\Scripts\python.exe scripts/generate_alerts.py
.\start-dev.ps1
```

The source ZIPs belong in `data/raw/iblend/` and are never overwritten. The frontend runs at http://127.0.0.1:5173 and API at http://127.0.0.1:8001/docs.

If PowerShell's execution policy is `Restricted`, it will block `start-dev.ps1`. Use two terminal windows without changing the policy:

```powershell
# Terminal 1, project root
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001
# Terminal 2, frontend directory
npm.cmd run dev
```

## Sources

- [I-BLEND dataset](https://i-blend.github.io/), including its bundled energy and occupancy READMEs.
- [CEA CO₂ Baseline Database v21.0, Appendix C Table B](https://cea.nic.in/api/cdm-report-version/view-pdf/hi/78#page=27): weighted average including renewables and cross-border transfers, FY 2023–24, 0.727 tCO₂/MWh (= 0.727 kgCO₂/kWh). Used for indicative impact only.
"# evsp" 
"# evsp"  git init git add .  git commit -m " commit" git branch -M main git remote add origin https://github.com/Piuushuhh/evsp.git git push -u origin main
