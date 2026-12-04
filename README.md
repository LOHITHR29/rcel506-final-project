# GitHub Issue Triage Assistant: final handover

**Lohith Regalla (lr103), RCEL 506 final project**

- **Live app:** https://scikit-learn-issue-triage-lr103.streamlit.app/
- **Notebook in Colab:** [open](https://colab.research.google.com/github/LOHITHR29/rcel506-final-project/blob/main/issue_triage_full_pipeline_lr103.ipynb)
- **Slides:** [PowerPoint](presentation/final_presentation_lr103.pptx) · [PDF](presentation/final_presentation_lr103.pdf) · [timed speaker notes](presentation/speaker_notes.md)
- **OWLET evaluation (one page):** [PDF](owlet/OWLET_evaluation_lr103.pdf)
- **Live audit and Q&A guide:** [rehearsal/live_audit_and_qa_guide.md](rehearsal/live_audit_and_qa_guide.md)

## The problem

When someone opens an issue on scikit-learn, a maintainer has to decide where it goes. Two of the most common routes are **Bug** (something is broken) and **Feature Request** (new behavior). This app reads the issue's title and description and suggests one of the two. A maintainer accepts or changes the suggestion. Nothing is written back to GitHub.

**Intended user:** scikit-learn maintainers doing first-pass triage on new issues.

## Results (chronological holdout, reproduced 3 December 2026)

The model trains on the oldest 677 eligible issues (to 17 February 2026) and is tested on the newest 170 (from 18 February 2026: 119 Bug, 51 Feature Request).

| Same 170 issues | Always suggest Bug (majority of training labels) | TF-IDF + logistic regression |
| --- | ---: | ---: |
| Correct suggestions | 119 | 150 |
| Accuracy | 0.7000 | 0.8824 |
| Macro F1 | 0.4118 | 0.8702 |
| Feature requests found | 0 of 51 | 49 of 51 |
| Bugs kept as Bug | 119 of 119 | 101 of 119 |

- The model finds **49 feature requests** the baseline misses and sends **18 real bugs** to the feature-request queue: a net gain of 31 correct first suggestions.
- Paired comparison on the same issues: exact McNemar p = 0.0002; 95% paired bootstrap range for the accuracy gain 9.4 to 27.6 points. This describes this test period, not future performance.
- When the model says Bug it was right 101 of 103 times. When it says Feature Request it was right 49 of 67 times, so a person should check every Feature Request suggestion.
- Title-only sensitivity check (same split and settings): macro F1 0.8177; feature requests sent to the bug queue rise from 2 to 10.
- Leakage checks: no label words left after cleaning; no exact or near-duplicate issues across the split (highest similarity 0.69).
- Model settings were declared before the test. A training-only check (inner time split of the 677 training issues) is in the notebook; the test set was not used for tuning.

No reviewer time or cost savings were measured, and none are claimed.

## Scope and data

The data is every public scikit-learn issue created each month from January 2024 through October 2026 (`is:issue`, so no pull requests). For each month the number fetched was checked against GitHub's reported count. Labels are a snapshot from 31 October 2026. Email addresses in issue text were redacted.

Labels follow the repository's [label guide](https://github.com/scikit-learn/scikit-learn/wiki/labels): **Bug** maps to Bug; **Enhancement** or **New Feature** map to Feature Request.

| Step | Issues |
| --- | ---: |
| Collected | 1,757 |
| Neither target label (documentation, CI, triage, RFC, unlabeled and others) | 907 |
| Both target labels (ambiguous) | 3 |
| Eligible | 847 (568 Bug, 279 Feature Request) |

### What changed after the midterm

The Week 7 midterm used 908 closed issues fetched as 500 per label. Because each label had its own cap, Bug pages reached back only to October 2023 while Enhancement reached back to 2013, and the newest 20% held 177 Bug and 5 Enhancement. No model was trained on it. The final project replaced that sample with the month-by-month cohort above. The old file is kept in `data/scikit_learn_issues_bug_enhancement_sample.csv` only so the notebook can show the problem (section "What changed after the midterm").

## Operational limits

- **Half of new issues are out of scope.** 907 of 1,757 collected issues have neither label. The model would still give them Bug or Feature Request, so they need a manual route.
- **18 of 119 bugs were suggested as Feature Request.** A misrouted bug can wait on the slower feature process. That delay was not measured.
- **Scores are not calibrated.** The percentages in the app are model outputs, not reliability estimates.
- **Labels are a snapshot,** not the label at the time the issue was opened.
- **One repository and one time window.** Results do not transfer to other projects without a new test.

**Recommendation:** a four-week, human-reviewed pilot, not automatic labeling. Alternate new issues between with and without the suggestion; measure seconds to first label, how often maintainers change the suggestion, and how long bugs suggested as Feature Request wait for a first response. Stop if reviewer time does not fall or misrouted bugs wait longer.

## Repository contents

| Path | What it is |
| --- | --- |
| `issue_triage_full_pipeline_lr103.ipynb` | Executed notebook: data checks, midterm comparison, evaluation, paired test, leakage checks, settings check, errors, live-audit switch |
| `triage.py` | Text cleaning, chronological split, baseline, model, prediction (used by the notebook and the app) |
| `app.py` | Streamlit app (same code as the deployment) |
| `train.py` | Prints and saves `evaluation.json` |
| `collect_issues.py` | Re-collects the data from GitHub (needs the GitHub CLI) |
| `test_triage.py` | Tests for cleaning, label mapping, split counts and predictions |
| `make_notebook.py`, `execute_notebook.py` | Rebuild and execute the notebook |
| `data/` | Labeled cohort, raw cohort, collection audit, retired midterm sample |
| `presentation/` | Slides (PPTX and PDF), timed speaker notes, figure and deck scripts |
| `owlet/` | One-page OWLET evaluation, metrics script, week manifest, turn coding, aggregate counts |
| `rehearsal/` | Four-minute live audit and Q&A guide |
| `requirements*.txt` | `requirements.txt` (app), `requirements-notebook.txt` (notebook and tests), `requirements-docs.txt` (slides and PDF), `requirements-lock.txt` (exact environment used) |

## Reproduce

Tested with Python 3.12 on macOS from a clean clone.

```bash
git clone https://github.com/LOHITHR29/rcel506-final-project.git
cd rcel506-final-project
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-notebook.txt
.venv/bin/python -m pytest -q          # 3 tests
.venv/bin/python train.py              # prints the evaluation; accuracy 0.8824, macro F1 0.8702
.venv/bin/python execute_notebook.py   # reruns every notebook cell and saves the outputs
.venv/bin/streamlit run app.py         # local copy of the app
```

For the exact package versions used, install `requirements-lock.txt` instead. To rebuild the figures, slides and OWLET PDF: install `requirements-docs.txt`, then run `python presentation/make_figures.py` and `python presentation/build_deck.py`. The OWLET script needs the private exports (see `owlet/README.md`).

In Colab, the notebook's first cell downloads the CSV and audit file from this repository if they are not present and checks the CSV's SHA-256.

To re-collect the data (results may differ because labels change): `python collect_issues.py --start 2024-01 --end 2026-10 --refresh`.

## App deployment

The public app is deployed on Streamlit Community Cloud from the earlier repository [`github-issue-triage-assistant-rcel506`](https://github.com/LOHITHR29/github-issue-triage-assistant-rcel506). `app.py`, `triage.py`, `requirements.txt` and the data files here are identical to that deployment, so this repository can also be deployed directly (main file `app.py`). On 3 December 2026 the public URL was opened in a fresh browser session: a sparse-matrix crash report returned **Bug (60.9%)** and a sample-weight request returned **Feature Request (76.0%)**, the same scores the notebook gives for the same text.

## How AI was used

- **OWLET** (course assistant) was used in weekly sessions for planning and code drafts. Its errors and my corrections are evaluated in `owlet/OWLET_evaluation_lr103.pdf`.
- In Week 11 I used ChatGPT to help write my OWLET turns, and in Week 13 Claude relayed my direction; both sessions say so.
- **Claude (Anthropic)** helped with the final handover: it re-ran and checked the notebook in Colab and locally, tested the live app, added the paired test, leakage, settings-check and live-audit cells, wrote the figure, slide and OWLET scripts, drafted the slides, notes, guide and this README, and checked every number against the code output. Earlier work, including data collection and the first version of the app, is in the earlier repository's commit history.
