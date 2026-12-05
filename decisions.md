# Decision record

Name:
Roll:
Repository URL:

## Baseline

```
paste the output of: python -m retrieval.report --save baseline
```

## D1. Tokenizer

| Option | Recall@10 | MRR | Slices that changed |
|--------|----------:|----:|---------------------|
| split (baseline) | | | |
| words | | | |
| stem | | | |
| ngrams | | | |

**I chose:**
**Because:**
**What it costs:**

## D2. Chunking

| Option | Recall@10 | MRR | Slices that changed |
|--------|----------:|----:|---------------------|
| whole (my D1) | | | |
| heading | | | |
| heading + add_title | | | |

**I chose:**
**Because:**
**What it costs:**

## D3. Retriever

| Option | Recall@10 | MRR | ms / query | bangla→english recall |
|--------|----------:|----:|-----------:|----------------------:|
| bm25 | | | | |
| dense | | | | |
| hybrid | | | | |

**I chose:**
**Because:**
**What it costs:**

## D4. Old notices

| drop_superseded | Recall@10 | stale | Questions that changed (from --misses) |
|-----------------|----------:|------:|----------------------------------------|
| false | | | |
| true | | | |

**I chose:**
**Because:**

## The club notice (IIT-2026-155)

## My 10 new test questions

| qid | question | must find | slice | my final config finds it? |
|-----|----------|-----------|-------|---------------------------|
| s001 | | | | |

The one(s) my final config still gets wrong, and why:

## My own test

Which test I wrote in `tests/test_examples.py`, and did it fail before the change?

## Final result

```
paste the output of: python -m retrieval.report --compare baseline   (final config)
```

## Agent log

| What I asked the agent for | Test or number I checked first | What I checked after |
|----------------------------|--------------------------------|----------------------|
| | | |
