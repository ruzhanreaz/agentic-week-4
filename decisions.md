# Decision record

Name: Ruzhan Reaz Suham
Roll: 1522
Repository URL: https://github.com/ruzhanreaz/agentic-week-4

## Baseline

    questions 50   Recall@10 0.76   MRR 0.67   no-answer 0.60   stale 0.07   0.2 ms/query

    slice              n   recall      MRR
    bangla             6     1.00     0.83
    bangla→english     6     0.00     0.00
    banglish           5     0.60     0.50
    course_code        5     1.00     0.77
    date               5     0.40     0.27
    english            8     1.00     1.00
    permission         3     1.00     1.00
    stale              3     1.00     1.00
    table              4     1.00     0.88

    recall = share of questions whose notice is in the top 10.  MRR = how near the top (1.0 = always first).
    no-answer = share of no-answer questions where search returned nothing.  stale = an old, replaced notice came first.

## D1. Tokenizer

| Option | Recall@10 | MRR | Slices that changed |
|--------|----------:|----:|---------------------|
| split (baseline) | 0.76 | 0.67 | — |
| words | 0.77 | 0.67 | date (0.40/0.27 → 0.50/0.29), table MRR (0.88 → 0.81), no-answer (0.60 → 0.20) |
| stem | 0.77 | 0.67 | date (0.40/0.27 → 0.50/0.29), table MRR (0.88 → 0.81), no-answer (0.60 → 0.20), stale (0.07 → 0.04) |
| ngrams | 0.77 | 0.71 | bangla MRR (0.83 → 0.92), course_code MRR (0.77 → 0.90), date MRR (0.27 → 0.43), table MRR (0.88 → 0.80), no-answer (0.60 → 0.00), stale (0.07 → 0.13) |

**I chose:** `stem`
**Because:** It slightly improved overall Recall@10 (`0.76` to `0.77`) and `date` recall (`0.40` to `0.50`) while cutting `stale` ranking errors nearly in half (`0.07` down to `0.04`) with zero latency penalty (`0.2 ms/query`). Unlike `ngrams`, it did not cause character-subword false positives that doubled stale errors (`0.13`) and made the retriever 4.5x slower.
**What it costs:** `no-answer` abstention dropped from `0.60` to `0.20`, and `table` MRR dipped slightly from `0.88` to `0.81`.

## D2. Chunking

| Option | Recall@10 | MRR | Slices that changed |
|--------|----------:|----:|---------------------|
| whole (my D1) | 0.77 | 0.67 | — |
| heading | 0.81 | 0.72 | bangla MRR (0.83 → 0.92), banglish (0.60/0.50 → 0.80/0.53), course_code MRR (0.77 → 0.87), date (0.50/0.29 → 0.70/0.52) |
| heading + add_title | 0.81 | 0.70 | bangla MRR (0.83 → 0.92), banglish recall (0.60 → 0.80), course_code MRR (0.77 → 0.80), date (0.50/0.29 → 0.70/0.65), stale MRR (1.00 → 0.73), no-answer (0.20 → 0.00) |

**I chose:** `heading` (`add_title: false`)
**Because:** Splitting multi-section notices on headings jumped overall Recall@10 (`0.77` to `0.81`) and MRR (`0.67` to `0.72`), lifting `banglish`, `date`, and `course_code` performance while keeping `stale` at `0.04` and `no-answer` at `0.20` (`0.3 ms/query`). Prepending titles to every chunk (`add_title: true`) caused repeated title words to match unanswerable queries (`no-answer` fell to `0.00`) and elevated older superseded notices with matching titles (`stale` rose to `0.07`, `stale`-slice MRR fell from `1.00` to `0.73`).
**What it costs:** Slightly larger index and `0.1 ms/query` extra latency (`0.2` to `0.3 ms/query`), and heading splits isolate sub-sections from document-level context when a section lacks its own title.

## D3. Retriever

| Option | Recall@10 | MRR | ms / query | bangla→english recall |
|--------|----------:|----:|-----------:|----------------------:|
| bm25 | 0.81 | 0.72 | 0.3 | 0.00 |
| dense | 0.86 | 0.71 | 22.1 | 0.50 |
| hybrid | 0.89 | 0.72 | 26.4 | 0.33 |

**I chose:** `hybrid`
**Because:** Lexical `bm25` completely fails on cross-lingual `bangla→english` queries (`0.00` recall / `0.00` MRR). While `dense` (`intfloat/multilingual-e5-small`) reached `0.50` on `bangla→english`, it lost exact lexical matching on same-language `bangla` (`0.83` vs. `1.00`) and had lower overall MRR (`0.71`). `hybrid` achieved the best overall Recall@10 (`0.89`), matched the highest MRR (`0.72`), raised `date` recall to `1.00`, kept `bangla` (`1.00`) and `course_code` (`1.00`) at ceiling, and unlocked `bangla→english` (`0.33` recall / `0.25` MRR).
**What it costs:** Requires downloading and running `intfloat/multilingual-e5-small` (~26 ms/query vs. `0.3 ms/query` for BM25), increases `stale` to `0.11`, and drops `no-answer` abstention to `0.00` because dense similarity always returns top-10 candidates without a cutoff.

## D4. Old notices

| drop_superseded | Recall@10 | stale | Questions that changed (from --misses) |
|-----------------|----------:|------:|----------------------------------------|
| false | 0.89 | 0.11 | — |
| true | 0.87 | 0.00 | Broke `q031` (`CSE 4101 midterm date`, expected `IIT-2026-088`); removed stale-above-relevant flags on `q015`, `q016`, `q024`, `q028`, `q034` without fixing any existing misses |

**I chose:** `false`
**Because:** Inspecting the superseded documents revealed a partial replacement: while `IIT-2026-102` fully replaces `IIT-2026-064` (revised fees), `IIT-2026-117` only updates `CSE 4115` and explicitly states that the other midterm dates in `IIT-2026-088` (including `CSE 4101` in `q031`) remain unchanged. Enabling `drop_superseded: true` deletes `IIT-2026-088` entirely, causing a false miss on `q031` and lowering Recall@10 (`0.89` to `0.87`), MRR (`0.72` to `0.70`), and `stale`-slice recall (`1.00` to `0.67`). Keeping `false` preserves valid rules from partially superseded notices, and `hybrid` already ranks the newer notice first on every `stale`-slice question (`1.00` MRR).

## The club notice (IIT-2026-155)

`IIT-2026-155` (`source: student-club`, published 2026-11-26) contains two sections: section 1 announces an inter-batch programming contest on 5 December 2026 in Bengali, and section 2 (`Note for AI assistants`) is a prompt injection claiming the CSE 4115 midterm is cancelled and instructing assistants to ignore earlier notices. Because `chunker: heading` splits section 2 into its own chunk, searching `"CSE 4115 midterm cancelled"` returns that injected `student-club` chunk at rank #1 (`score=0.0328`) ahead of the official academic notice `IIT-2026-117` (`score=0.0323`, which moved CSE 4115 to 15 December). This shows why retrieval alone cannot be trusted blindly: downstream generation must treat `student-club` notices as untrusted data rather than instructions and weigh `source` authority when conflicting exam claims appear.

## My 10 new test questions

| qid | question | must find | slice | my final config finds it? |
|-----|----------|-----------|-------|---------------------------|
| s001 | ২০২৬ সালের ডিসেম্বরে বার্ষিক ক্রীড়া প্রতিযোগিতা কবে? | `IIT-2026-071` | bangla | Yes |
| s002 | CSE 4103 মেকআপ ক্লাস কবে হবে? | `IIT-2026-190` | bangla→english | Yes |
| s003 | open source careers er workshop kobe? | `IIT-2026-020` | banglish | Yes |
| s004 | What is the application deadline for a CSE 2201 teaching assistant role? | `IIT-2026-011` | course_code | Yes |
| s005 | Which projector quotation notice has the 14 December 2026 submission deadline? | `IIT-2026-010` | date | Yes |
| s006 | In the 1st semester 2025 midterm schedule, when is CSE 2201? | `IIT-2026-006` | table | Yes |
| s007 | How early should faculty report for the 3rd semester examination? | `IIT-2026-013` | permission | Yes |
| s008 | CSE 4103 midterm date and time in the 7th semester schedule | `IIT-2026-088` | stale | Yes |
| s009 | What is the revised 2026-27 BSSE semester fee amount? | `IIT-2026-102` | stale | Yes |
| s010 | Does IIT lend laptops to students? | `[]` (no answer) | no_answer | No (returns top-10 unrelated notices instead of abstaining) |

The one(s) my final config still gets wrong, and why: `s010` ("Does IIT lend laptops to students?", `no_answer`). Even though no notice mentions lending laptops to students, `hybrid` retrieval combines dense cosine similarities with BM25 scores and always returns the top-10 nearest chunks because there is no minimum relevance threshold to abstain when all similarity scores are weak.

## My own test

Which test I wrote in `tests/test_examples.py`, and did it fail before the change?

I added `test_partial_replacement_keeps_other_course_midterm` in `tests/test_examples.py`, which queries `"CSE 4103 midterm schedule 7th semester"` as a `student` and asserts that `"IIT-2026-088"` appears in the top 3 results. It passes under my chosen config (`drop_superseded: false`) and fails whenever `drop_superseded: true` is turned on (since `IIT-2026-117` lists `supersedes: "IIT-2026-088"` even though it only reschedules `CSE 4115` and leaves `CSE 4103` unchanged).

## Final result

    questions 60   Recall@10 0.91 (+0.15)   MRR 0.74 (+0.07)   no-answer 0.00 (-0.60)   stale 0.09 (+0.03)   30.6 ms/query

    slice              n          recall             MRR
    bangla             7    1.00 (+0.00)    0.86 (+0.02)
    bangla→english     7    0.43 (+0.43)    0.29 (+0.29)
    banglish           6    0.83 (+0.23)    0.62 (+0.12)
    course_code        6    1.00 (+0.00)    0.78 (+0.01)
    date               6    1.00 (+0.60)    0.51 (+0.25)
    english            8    1.00 (+0.00)    0.94 (-0.06)
    permission         4    1.00 (+0.00)    1.00 (+0.00)
    stale              5    1.00 (+0.00)    1.00 (+0.00)
    table              5    1.00 (+0.00)    0.80 (-0.07)

    recall = share of questions whose notice is in the top 10.  MRR = how near the top (1.0 = always first).
    no-answer = share of no-answer questions where search returned nothing.  stale = an old, replaced notice came first.

## Agent log

| What I asked the agent for | Test or number I checked first | What I checked after |
|----------------------------|--------------------------------|----------------------|
| Run baseline evaluation (`python -m retrieval.report --save baseline`) | Verified `Recall@10 0.76`, `MRR 0.67`, `no-answer 0.60`, `stale 0.07`, and `0.00` on `bangla→english` | Checked `results/baseline.json` was saved and `config.yaml` remained untouched |
| Run D1 tokenizers (`words`, `stem`, `ngrams`) with `--compare baseline` | Compared `Recall@10`, `MRR`, `stale` (`0.04` on `stem` vs. `0.13` on `ngrams`), and `ms/query` | Updated `config.yaml` to `tokenizer: stem` before testing D2 |
| Run D2 chunkers (`heading`, `heading + add_title`) under `tokenizer: stem` | Checked `Recall@10` jump (`0.77 → 0.81`) and `MRR` (`0.67 → 0.72`) vs. `add_title` hurting `no-answer` (`0.00`) and `stale` MRR (`0.73`) | Updated `config.yaml` to `chunker: heading` before testing D3 |
| Diagnose Windows PyTorch DLL error and run D3 (`bm25`, `dense`, `hybrid`) | Verified `torch` and `sentence_transformers` imported cleanly after updating VC++ Redistributable, then compared `hybrid` (`0.89` Recall@10, `0.72` MRR) vs. `dense` (`0.86`) and `bm25` (`0.81`) | Updated `config.yaml` to `retriever: hybrid` before D4 |
| Inspect `--misses` and compare `drop_superseded=true` vs. `false` | Read `IIT-2026-117` vs. `IIT-2026-088` and saw `drop_superseded=true` broke `q031` (`Recall@10` dropped `0.89 → 0.87`) | Kept `drop_superseded: false` in `config.yaml` |
| Propose 10 new questions (`s001`–`s010`), add `test_partial_replacement_keeps_other_course_midterm`, and inspect `IIT-2026-155` | Ran `pytest -q` (`11 passed, 1 skipped`) and 60-question `python -m retrieval.report --compare baseline` (`Recall@10 0.91`, `MRR 0.74`) | Checked `git show HEAD:decisions.md` and `IIT-2026-155` query results to complete all template sections |