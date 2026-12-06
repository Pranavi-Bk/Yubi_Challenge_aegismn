# AegisMM — Adaptive Adversarial Market-Making Agent

AegisMM is a simulation-first market-making research prototype for Yubi Problem Statement 3. It combines inventory-aware reservation pricing, EWMA volatility adaptation, order-flow toxicity sensing and quote constraints, with a browser dashboard.

## Launch the web dashboard (Windows PowerShell)

From the extracted `aegismm` project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`. If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Optional command-line simulator

```powershell
python src/simulator.py
```

## Dashboard

- Configurable baseline and adversarial simulation runs.
- P&L, Sharpe-like statistic, drawdown, fill count, fill rate and inventory metrics.
- Equity-curve comparison and regime comparison table.
- Indicative quote laboratory for a user-specified market snapshot.

## Important limitations

This is a synthetic simulator, not a live trading system and not integrated with Yubi's private tournament protocol. P&L and Sharpe-like statistics are not live-market evidence or guarantees of profitability. Before tournament submission, implement and test the exact Yubi input/output contract, order lifecycle, cancellation semantics, queue priority and partial-fill behavior. The Sharpe-like statistic is per simulation step, not annualized.

Dependencies are pinned in `requirements.txt`.
