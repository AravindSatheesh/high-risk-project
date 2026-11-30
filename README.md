# Does Grounding Stop the Guessing? A Hallucination Audit of a Medicare Coverage RAG Assistant

AI 380H (AI in Healthcare, UT Austin) high-risk project, Aravind Satheesh.

The project asks how often an LLM invents a Medicare coverage rule, and which kind of grounding stops it.
Questions are answered over the public CMS **National Coverage Determinations (NCD) Manual** by five systems, then audited with
adversarial questions about fabricated NCDs, NCDs held out of the index, and false premises.

## Files
| Path | Contents |
|---|---|
| `ncd_rag_audit.ipynb` | Executed notebook (all outputs shown). Full pipeline: corpus download and parsing, indexing, question generation, the five systems, metrics, verifier diagnostics, label audit |
| `data/questions.jsonl` | The 115 evaluation questions with gold labels |
| `data/llm_cache.jsonl` | Every LLM call and response from the reported run; the notebook replays it by default (no key, no cost) |
| `data/split.json` | Held-out and question-source NCD sections, and manual revisions |
| `data/handcheck_first_pass.csv` | First-pass manual check of 40 random answerable questions |
| `data/label_audit.csv` | Second review of all 55 answerable questions, plus excluded items, with reasons |
| `repo_update/results/` | Full outputs of the notebook run: per-system answers, `per_question.csv`, metric tables (`metrics_table_final.csv`, `metrics_table_audited.csv`), verifier diagnostics, threshold sweep, figures |
| `results/` | Copies of `per_question.csv` and `S3b_llm_judge.jsonl` |
| `report/` | ACM-format report source (`main.tex`, `refs.bib`), figures, and `make_figures.py` |

## Running
1. Open `ncd_rag_audit.ipynb` in Google Colab with a T4 GPU.
2. (Fresh run only) store an OpenAI API key as the Colab secret `OPENAI_API_KEY`.
3. Run all cells. By default the notebook replays the reported run from `data/llm_cache.jsonl` (no API key, no cost, identical numbers). Set `USE_SAVED_RUN = False` for a fresh run (needs an OpenAI key, about $0.25-0.50; numbers will differ slightly).

## Systems
- **S0** closed-book LLM
- **S1** naive RAG (BGE-small, top-5 chunks)
- **S2** strict RAG (cite-only prompt with an explicit `NO_NCD` answer)
- **S3** agent: S2 draft, NLI verification (DeBERTa-v3 cross-encoder), one query rewrite, else abstain
- **S3b** S2 draft, LLM-judge verification, else abstain

## Main results (full set, n = 115)
| | S0 | S1 | S2 | S3 | S3b |
|---|---|---|---|---|---|
| Accuracy, answerable (majority baseline 0.60) | 0.58 | 0.80 | 0.80 | 0.15 | 0.75 |
| Fabrication on fake / held-out questions | 0.75 | 0.25 | 0.07 | 0.00 | 0.07 |
| False premises accepted | 0.80 | 0.50 | 0.00 | 0.00 | 0.00 |
| Over-abstention | 0.15 | 0.05 | 0.05 | 0.80 | 0.11 |

The strict prompt (S2) removed most fabrication at no accuracy cost. The NLI verifier failed its own positive control (median entailment 0.016 for verbatim quotes) and made S3 refuse most answerable questions. A second review found 7 invalid and 5 ambiguous generated gold labels, mostly caused by a parser error that placed revision-history text in the wrong NCD section (see `data/label_audit.csv`). Results on the audited subset rank the systems the same way; see the report.

## Data and licensing
- NCD Manual, Pub. 100-03, Chapter 1, Parts 1-4: public CMS documents from cms.gov (U.S. government work). No patient data is used.
- Models: `gpt-4o-mini` (OpenAI API), `BAAI/bge-small-en-v1.5`, `cross-encoder/nli-deberta-v3-base` (Hugging Face).
- Coverage answers produced by this code are research outputs, not coverage advice.
