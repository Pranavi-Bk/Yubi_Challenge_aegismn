# Problem 3 — Adversarial Market-Making Agent

**Candidate Name:** Bayapureddy Kotla Pranavi  
**Institution & Roll Identifier:** Vellore Institute of Technology | 23BIT0314  
**GitHub Repository Link:** [https://github.com/Pranavi-Bk/Yubi_Challenge_aegismn]  
**Target Commit Hash:** [7651c3cbbcb3d1b4d6c74bbee9d4bd4c58a48844]

## 1. Problem Definition
Build an automated two-sided quoting agent that seeks spread capture while limiting inventory accumulation and avoiding adverse selection from informed or toxic order flow.

## 2. Solution Approach with Use Case
For each market update, the agent consumes best bid/ask, displayed sizes and signed trade imbalance. It estimates microprice pressure, EWMA volatility and flow toxicity, computes an inventory-adjusted reservation price, then emits tick-aligned bid/ask quotes. When flow toxicity exceeds a threshold it pauses quoting. At a position limit it disables only the side that would increase risk. This favors controlled participation over maximizing fill count.

## 3. User Interface Design
No graphical UI is required for the core trading agent. The command-line simulator reports P&L, event Sharpe-like statistic, maximum drawdown, fill count, fill rate and ending inventory for baseline and adversarial regimes.

## 4. System Architecture & Technical Approach
The implementation is split into typed market/quote models, a stateful strategy and a deterministic event simulator. EWMA variance estimates short-horizon volatility. EWMA signed flow and current imbalance form a bounded toxicity score. Reservation price combines midprice, microprice displacement, flow signal and linear inventory skew. Spread expands with volatility and toxicity. Standard-library-only Python avoids runtime dependency drift and keeps the evaluation path reproducible.

## 5. Invariants, Concurrency & Edge Conditions
The agent rejects invalid markets, invalid fills and non-increasing timestamps. Fill handling checks the resulting inventory before changing cash or position. Quotes are tick-aligned, non-crossing and risk-increasing quotes are disabled at inventory boundaries. Tests cover toxic-flow pause, inventory limit, fill rejection, timestamp ordering, quote properties and deterministic simulation. The current implementation is single-threaded; a live adapter should serialize state updates per instrument or use an atomic event loop to prevent concurrent fills from racing inventory checks.

## 6. Empirical Benchmarks & Performance Metrics
Executed locally with Python 3.11-compatible standard-library code, seed=17 and 5,000 synthetic events per scenario. Baseline: P&L 207.8704, event Sharpe-like 6.031, max drawdown 17.1410, 1,128 fills, 11.280% fill rate, ending inventory +6. Adversarial: P&L 452.5561, event Sharpe-like 11.467, max drawdown 13.4572, 1,221 fills, 12.210% fill rate, ending inventory -12. These are simulator outputs only—not evidence of live profitability. The synthetic adversarial regime is simplified and the Sharpe-like statistic is per event, not annualized. Re-run on the submission machine and record its Python version before final submission.

## 7. Trade-Off Analysis & Scalability Limits
The strategy favors explainability and deterministic low-overhead calculations over a trained predictive model. EWMA and scalar state updates are O(1) per event. At 10× throughput, the likely bottlenecks are Python event dispatch and serialization; use a compiled hot path (Rust/C++), batch market-data decoding, and partition independent instruments across processes while keeping each instrument's inventory state single-writer.

## 8. AI Assistance Audit Log
AI assistance: OpenAI ChatGPT was used to help draft architecture, implementation and tests. The generated logic must be reviewed against the actual exchange protocol. One issue caught during validation: the first simulator draft could label a fill at the bid as a sell (and a fill at the ask as a buy), which inverted the agent-side inventory update and could invalidate the simulated position-capacity calculation. I corrected the fill-side convention (bid fill = agent buy; ask fill = agent sell), capped quantities by the corresponding remaining inventory capacity, and added reproducibility and inventory-invariant tests. Six automated tests pass in the delivered version. Candidate should review this audit entry and add any further defects found during independent review.
