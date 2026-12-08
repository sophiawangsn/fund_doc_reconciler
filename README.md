# fund-doc-reconciler

An LLM pipeline that reads LP documents (capital call notices, capital account statements),
extracts the key fields, and reconciles every field against the fund ledger, with an evaluation
suite that measures how many errors it catches.

> Status: in progress (Step 0 of 9). All data in this repo is synthetic.

## Why

Fund administrators check investor documents by hand, usually by spot-checking a sample.
This project checks every document, flags each wrong field with the expected and actual values,
and proves its accuracy with evals against a known answer key.

## How it works

1. Generate a synthetic fund and its ledger (source of truth)
2. Render investor PDFs and inject known errors (answer key)
3. Extract fields from each PDF with an LLM (structured outputs)
4. Reconcile extracted fields against the ledger in Python
5. Score the system with evals: extraction accuracy, error precision and recall, cost, latency

See [docs/design.md](docs/design.md) for the design doc.

## Results

Coming after Step 5 (baseline) and Step 7 (iteration).

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # then add your ANTHROPIC_API_KEY
pytest
```

## Project structure

```
docs/                       design doc and notes
src/fund_doc_reconciler/    application code
tests/                      unit tests
data/                       generated data (not committed)
```
