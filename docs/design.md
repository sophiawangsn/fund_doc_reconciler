# Design Doc v0 — Fund Document Reconciler

Status: v0 (Step 0). Author: Sophia Buck. Last updated: 2026-12-08.

## 1. Problem

Every quarter, a fund administrator or fund CFO team sends investors (LPs) hundreds of documents:
capital call notices, partner capital account statements and K-1s. Each document must match the
fund's books exactly: the right LP name, the right amounts, the right ownership percentage, and be
delivered to the right LP. Sending one LP's statement to another is a confidentiality breach.

Today this is checked by hand, usually by spot-checking a sample. Errors that slip through reach
investors, damage trust and lead to reissued statements and audit findings.

## 2. Users

| User | What they need |
| --- | --- |
| Fund accountant / senior associate | Check every document in a batch, not a sample, and see exactly which fields are wrong |
| Fund controller / CFO | Confidence that nothing goes out wrong; an audit trail of what was checked; a rule set they can extend as new edge cases come up, without rewriting the system. |
| Auditor (secondary) | Evidence that 100% of investor documents were reconciled to the ledger |
| Investor (indirect stakeholder; receives the documents) | Evidence that each document matches the fund's records, and a way to trace where each number comes from and compare it quickly with their own records. |

## 3. Goal

Given a batch of LP documents (PDFs) and the fund's records, which together are the source of truth
(fund accounting records, the fund workbook, the allocation schedule, and CRM data on investors,
their contacts and assigned roles), the system:

1. Reads every document and extracts the key fields into structured data
2. Reconciles each field against the ledger with deterministic code
3. Checks each document's recipients against the investor contacts in the CRM
4. Produces an exception list: document, field, expected value, actual value, reason
5. Routes low-confidence extractions to a human-review queue instead of guessing

## 4. Scope

**In scope (v1):**
- Document types: capital call notices and partner capital account statements
- One synthetic VC fund (~50 LPs, 4 capital calls, 2 distributions)
- Text PDFs and scanned PDFs
- Recipient check: each document's recipients match the investor's contact record in the CRM
- An evaluation suite with a known answer key

**Out of scope (v1):**
- K-1s (planned extension)
- Real client data of any kind: all data is synthetic
- Sending documents to investors; the system only checks them

## 5. Key design principles

- **The LLM reads; code calculates.** The model only extracts fields from documents. All arithmetic
  and comparisons are done in Python, so results are exact and explainable.
- **Evals before optimization.** A measurable baseline comes first; every later change is judged
  by the eval numbers.
- **Never silently guess.** Uncertain extractions go to human review.

## 6. Success metrics

Initial targets; revisit after the baseline in Step 5.

| Metric | Definition | Initial target |
| --- | --- | --- |
| Error recall | Share of injected errors the system flags | ≥ 95% |
| Error precision | Share of flagged exceptions that are real errors | ≥ 90% |
| Field extraction accuracy | Share of extracted fields that exactly match the truth | ≥ 98% |
| Cost per document | LLM API cost per document | Measure, then reduce |
| Latency per document | Seconds from upload to result | Measure, then reduce |
| Wrong-recipient detection recall | Share of documents with a wrong recipient that the system flags | 100% |

## 7. Architecture (planned)

Synthetic fund + ledger → render PDFs + inject errors (answer key) → parse PDF / OCR →
LLM structured extraction → reconciliation engine (Python, against the ledger) →
exception list + web UI. An eval harness scores extraction and reconciliation against the answer key
and a hand-labeled golden set.

## 8. Tech stack (planned)

Python 3.12, Pydantic, Anthropic Python SDK, PyMuPDF, pytest, FastAPI, Postgres, Streamlit,
Docker, GitHub Actions, Langfuse.

## 9. Open questions

- Which layouts and quirks from real fund documents should the synthetic PDFs imitate?
- What tolerance counts as a match for amounts (exact to the cent, or ±$1 for rounding)?
- What confidence threshold sends an extraction to human review?
