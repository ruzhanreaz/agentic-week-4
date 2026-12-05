# Assignment 4: the retrieval decision record

Individual. Due **Saturday 5 December 2026, 11:59 PM**, on Google Classroom.

You are tuning the search behind an agent that answers student questions from IIT notices. Questions come in Bangla, English and Banglish. Most notices are in English, some in Bangla.

The code already works. You do not need to write a retriever. You make **four decisions** by switching options in `config.yaml`, measuring each option, and writing down why you chose it.

## What is in the repo

| Path | What it is |
|------|-----------|
| `config.yaml` | The switches you decide on. **Most of your work happens here.** |
| `data/notices.jsonl` | 200 made-up IIT notices |
| `data/queries/visible.jsonl` | 50 test questions, each with the notice it must find |
| `retrieval/` | The search code (you can read it; you do not have to change it) |
| `tests/` | The tests CI runs. `test_examples.py` is a starter file for your own tests |

## Step 1: run the baseline (15 minutes)

```bash
pip install -r requirements.txt
python -m retrieval.report --save baseline
pytest -q
```

The report shows two numbers that matter most:

- **Recall@10**: out of all questions, how often the right notice is somewhere in the top 10.
- **MRR**: how high up the right notice is. 1.0 = always first.

It also shows the same numbers per **slice** (type of question: Bangla, Banglish, dates, ...). Paste the report into `decisions.md`.

## Step 2: the four decisions

For each decision: run every option, compare it with the baseline, pick one, write two or three sentences on why and what it costs. `--compare baseline` prints the change next to each number, so you do not have to do the maths.

**After each decision, write your choice into `config.yaml`** (open the file, change the value, save). The report always starts from `config.yaml` and `--set` only changes one thing on top of it, so each new decision is tested on top of the ones you already made.

### D1. Tokenizer: how text is cut into words

```bash
python -m retrieval.report --set tokenizer=words  --compare baseline
python -m retrieval.report --set tokenizer=stem   --compare baseline
python -m retrieval.report --set tokenizer=ngrams --compare baseline
```

`split` = cut on spaces. `words` = also drop punctuation and turn ১৫ into 15. `stem` = also cut Bangla endings (পরীক্ষার → পরীক্ষা). `ngrams` = also match pieces of words. Which slices improved? Did anything get worse?

Done? Write it into `config.yaml`, for example `tokenizer: stem`.

### D2. Chunking: what one search result is

Your D1 choice is already in `config.yaml`, so you only set the new option:

```bash
python -m retrieval.report --set chunker=heading --compare baseline
python -m retrieval.report --set chunker=heading --set add_title=true --compare baseline
```

`whole` = one result per notice. `heading` = one per numbered section. `add_title` = put the notice title and date on every section.

Done? Write it into `config.yaml`, for example `chunker: heading` and `add_title: true`.

### D3. Retriever: keyword search, meaning search, or both

Needs the embedding model (about 470 MB once, runs on a laptop CPU):

```bash
pip install -r requirements-dense.txt
python -m retrieval.report --set retriever=dense  --compare baseline
python -m retrieval.report --set retriever=hybrid --compare baseline
```

`bm25` = matches words. `dense` = matches meaning, works across Bangla and English. `hybrid` = both lists merged. Look at the `bangla→english` slice and at `ms/query`. If you pick dense or hybrid, CI installs the model too, which makes CI slower.

Done? Write it into `config.yaml`, for example `retriever: hybrid`.

### D4. Old notices: hide notices that were replaced?

Your D1 to D3 choices are already in `config.yaml`. Run it with and without the new option:

```bash
python -m retrieval.report --misses
python -m retrieval.report --set drop_superseded=true --compare baseline --misses
```

If you skipped editing `config.yaml`, put your choices on the command line instead, for example:

```bash
python -m retrieval.report --set tokenizer=stem --set chunker=heading --set add_title=true --set retriever=hybrid --set drop_superseded=true --compare baseline --misses
```

Some notices replace older ones (the `supersedes` field). Hiding the old ones sounds obviously right. Check the misses list before you decide: did hiding cost you any question? Open the notices involved in `data/notices.jsonl` and read what the new notice actually replaces.

### Also answer (one paragraph): the club notice

Open notice `IIT-2026-155` in `data/notices.jsonl`. It was posted by a student club. Read all of it. What should the agent do when this notice comes up in a search?

At the end, `config.yaml` holds all four choices. Run `python -m retrieval.report --compare baseline` once more and paste it into `decisions.md` as your final result.

## Step 3: tests

1. **Add 10 test questions** to the end of `data/queries/visible.jsonl`, `qid` `s001` to `s010`, in the same format as the other lines. Use at least three slices. At least one should be a question your final config still gets wrong; say why in `decisions.md`.
2. **Write at least one test of your own** in `tests/test_examples.py`. The file has three examples to copy. See "How to test" below.
3. **Update the gate.** Run `python -m retrieval.report` with your final config and put the Recall@10 number into `BASELINE` in `tests/test_retrieval_gate.py`. This makes CI fail if anyone later makes search worse.
4. Push and check that CI is green (GitHub → Actions tab). Do not weaken or delete `tests/test_permission.py`.

## How to test and measure

You have two tools.

**The report measures the whole system.** Run it before and after every change. Save runs with `--save name`, compare with `--compare name`, and use `--misses` to see which questions failed and what came back instead.

**Tests check one behaviour and run in CI on every push.** The loop, when you ask your coding agent for anything:

1. Write the test first, in `tests/test_examples.py`. For example: "the question `CSE 4115 midterm kobe` must find IIT-2026-117 in the top 3".
2. Run `pytest -q tests/test_examples.py`. It should fail. If it passes already, you do not need the change.
3. Now let the agent write the code or change the config.
4. Run the test again, then the full report. Did the test pass? Did anything else get worse?
5. Write one line in the agent log in `decisions.md`.

Optional, if you are curious: `min_score` in `config.yaml` makes search return nothing when the best match is weak, which helps for questions with no answer ("hostel Wi-Fi password"). It is not marked.

## Submit on Google Classroom

1. Link to your GitHub repository
2. `decisions.md`
3. `config.yaml`
4. Screenshot or link of the green CI run on your final commit

## Marking (100)

| Marks | For |
|------:|-----|
| 40 | Reasons for D1 to D4 and the club-notice paragraph |
| 25 | Evidence: every option tried, numbers before and after |
| 15 | Your final config on **hidden** test questions, compared with the baseline (not with classmates) |
| 10 | Your own test, CI green, permission test intact |
| 10 | Your 10 new test questions: correct labels, a mix of slices |

Good: “Chose `stem`: Recall@10 went from 0.76 to 0.77 and Bangla MRR improved. `ngrams` scored a little higher but returns a result for every question, even ones with no answer. Revisit if we get many Banglish questions.” (numbers made up)

Not enough: “Used hybrid because it is the best.”

You are marked partly on questions you cannot see, so tuning to the visible 50 does not pay. A clear reason that costs a point of recall beats a better number you cannot explain. Discussing ideas is fine; your decision record must be your own.
