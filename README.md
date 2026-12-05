# Assignment 4: The Retrieval Decision Record

**Due:** Saturday 5 December 2026, 11:59 PM · Individual · Submit on Google Classroom

You will tune the search behind an agent that answers student questions from IIT notices, in Bangla, English and Banglish. The code already works. You make **four decisions** by switching options in `config.yaml`, measure each option, and explain your choice. Step-by-step commands are in [ASSIGNMENT.md](ASSIGNMENT.md); your write-up goes in [decisions.md](decisions.md). Class 4 slides: [PDF](slides/class04-retrieval-as-a-tested-subsystem.pdf) · [PPTX](slides/class04-retrieval-as-a-tested-subsystem.pptx).

**Work with your coding agent.** You decide, the agent does the typing. Give it one step at a time ("run the D1 commands and fill the D1 table in decisions.md"), read what it ran and what came back, then make the choice yourself. The reasons in `decisions.md` must be yours.

## Steps

| # | Step | Effort |
|---|------|--------|
| 1 | Setup and baseline | Easy, about 15 min |
| 2 | D1 tokenizer, D2 chunking | Easy: run the commands, compare numbers |
| 3 | D3 retriever | Medium: one large download (about 470 MB), slower runs |
| 4 | D4 old notices | Medium: read the misses and the notices involved |
| 5 | Club notice paragraph | Easy: read one notice, think, write |
| 6 | 10 new test questions | Medium: you must check each label by hand |
| 7 | One test of your own | Easy: copy an example in `tests/test_examples.py` |
| 8 | Write up `decisions.md`, push, green CI | Medium: this is where most marks are |

### 1. Setup

1. On this page click **Use this template → Create a new repository**. Make it **public**, under your own GitHub account. Use "Use this template", not Fork: GitHub turns off Actions on forks and your CI will not run.
2. Clone your repository and run:

   ```bash
   pip install -r requirements.txt
   python -m retrieval.report --save baseline
   pytest -q
   ```

3. Paste the baseline report into `decisions.md` before you change anything.

### 2 to 4. The four decisions

Exact commands for each are in [ASSIGNMENT.md](ASSIGNMENT.md).

- **D1.** Tokenizer
- **D2.** Chunking
- **D3.** Retriever (BM25, dense or hybrid)
- **D4.** Old notices (hide replaced notices or not)

After each decision, write your choice into `config.yaml`.

### 5 to 8. The rest

5. Write one paragraph on the club notice **IIT-2026-155**.
6. Add **10 new test questions** (`s001` to `s010`) to `data/queries/visible.jsonl`.
7. Write **at least one test of your own** in `tests/test_examples.py`.
8. Put your final Recall@10 into `BASELINE` in `tests/test_retrieval_gate.py`, push, and check that CI is green (Actions tab).

## What to submit on Google Classroom

1. Link to your GitHub repository
2. `decisions.md`
3. `config.yaml`
4. Screenshot or link of the **green CI run** on your final commit

## Rules

- Your coding agent may write code only **after** you have written the test or measurement that will check it. Log what it wrote and what you checked in `decisions.md`.
- Do not weaken or delete `tests/test_permission.py`.
- Part of your mark comes from **hidden test questions**, so tuning to the visible 50 does not pay. A clear reason beats a higher number you cannot explain.
- Discussing ideas with classmates is fine. Your decision record must be your own.

## Marks (100)

| Marks | For |
|------:|-----|
| 40 | Reasons for D1 to D4 and the club-notice paragraph |
| 25 | Evidence: every option tried, numbers before and after |
| 15 | Your final config on hidden test questions, compared with the baseline (not with classmates) |
| 10 | Your own test, CI green, permission test intact |
| 10 | Your 10 new test questions: correct labels, a mix of question types |

*The class slides said D1 to D6. The assignment now has four decisions; this README and ASSIGNMENT.md are what count.*

## Quick reference

```bash
python -m retrieval.report                                   # metrics for config.yaml
python -m retrieval.report --set tokenizer=stem --compare baseline
python -m retrieval.report --misses                          # which questions failed
pip install -r requirements-dense.txt                        # needed for dense and hybrid
pytest -q                                                    # what CI runs
```
