# GitHub Issue Triage Assistant

Lohith Regalla (lr103), RCEL 506 final project

Live app: https://scikit-learn-issue-triage-lr103.streamlit.app/

| Deliverable | Link |
| --- | --- |
| Notebook | [issue_triage_full_pipeline_lr103.ipynb](issue_triage_full_pipeline_lr103.ipynb) ([open in Colab](https://colab.research.google.com/github/LOHITHR29/rcel506-final-project/blob/main/issue_triage_full_pipeline_lr103.ipynb)) |
| Slides | [PowerPoint](presentation/final_presentation_lr103.pptx), [PDF](presentation/final_presentation_lr103.pdf), [speaker notes with timings](presentation/speaker_notes.md) |
| OWLET evaluation (one page) | [OWLET_evaluation_lr103.pdf](owlet/OWLET_evaluation_lr103.pdf) |
| Live audit and Q&A guide | [live_audit_and_qa_guide.md](rehearsal/live_audit_and_qa_guide.md) |

## Executive summary

Maintainers of scikit-learn sort every new issue by hand. This project tests whether the text of an issue is enough to give them a reliable first suggestion of Bug or Feature Request. A logistic regression on word weights, trained on 677 older issues, was right on 150 of the 170 newest issues. A naive baseline that always says Bug was right on 119 (macro F1 0.87 against 0.41; exact McNemar p = 0.0002). The main cost is 18 real bugs suggested as feature requests, and none of them contained a traceback: they were wrong results described in words. The recommendation is a four-week pilot in which maintainers see the suggestion and still decide, with reviewer time measured before any wider use. The app is live at the link above.

## The problem

Every new issue on scikit-learn has to be read by a maintainer and sent somewhere. Two of the most common destinations are Bug, for something that is broken, and Feature Request, for new behavior. This app reads the title and description of an issue and suggests one of the two. A maintainer looks at the suggestion and accepts it or changes it. The app never writes a label to GitHub.

The intended users are the scikit-learn maintainers who do the first pass on new issues.

## Results

The model was trained on the oldest 677 eligible issues, up to 17 February 2026, and tested on the newest 170, from 18 February 2026. The test set has 119 bugs and 51 feature requests. These numbers come from a fresh run on 3 December 2026.

| On the same 170 issues | Always suggest Bug | TF-IDF + logistic regression |
| --- | ---: | ---: |
| Correct suggestions | 119 | 150 |
| Accuracy | 0.7000 | 0.8824 |
| Macro F1 | 0.4118 | 0.8702 |
| Feature requests found | 0 of 51 | 49 of 51 |
| Bugs kept as Bug | 119 of 119 | 101 of 119 |

"Always suggest Bug" is the majority class of the training labels, fitted with scikit-learn's `DummyClassifier`.

The model found 49 feature requests that the baseline missed. It also sent 18 real bugs to the feature-request queue, so the net gain is 31 correct first suggestions. Because both systems were judged on the same issues, I used a paired test: the exact McNemar test gives p = 0.0002, and a paired bootstrap puts the accuracy gain between 9.4 and 27.6 points (95% interval). Both figures describe this one test period. Next year's issues could behave differently.

When the model suggested Bug it was right 101 times out of 103. When it suggested Feature Request it was right 49 times out of 67, so those suggestions need a person to check them.

Other checks, all in the notebook:

- Using only the title (same split and settings) gives macro F1 0.8177, and feature requests sent to the bug queue go up from 2 to 10.
- After cleaning, no label words are left in the text, and no issue in the test set is an exact or near copy of a training issue (the highest similarity is 0.69).
- Model selection: seven models were compared with 5-fold time-based cross-validation on the training data only. Every class-balanced linear model scored within one standard deviation of the others (0.87 to 0.90 macro F1), so the logistic regression chosen in advance was kept; it also gives the probabilities the app shows. Class weighting is the one setting with a clear effect (without it, 0.56 on the earliest fold). The test set was never used to choose anything.

### What the model reads

Each word or two-word phrase gets a logistic regression coefficient. Pasted code and error output push toward Bug (import, np, print, error, site-packages). Request wording pushes toward Feature Request (add, would, would be, currently). Each word is a small push: in a typical issue, "add" raises the odds of Feature Request by about 10% and "import" lowers them by about 6%. A report with a pasted traceback contains dozens of code words and lands firmly on Bug.

This explains the errors. None of the 18 bugs sent to the feature queue contained a traceback, against 33 of the 101 bugs the model got right. The bugs it misses are wrong results described in words, such as two solvers that disagree or a statistic that comes out as NaN. For a maintainer, the suggestions to read carefully are Feature Request suggestions on reports with no traceback.

I did not measure reviewer time or cost, so I make no claim about savings.

## Data

I collected every public scikit-learn issue created in each month from January 2024 to October 2026, using `is:issue` so that pull requests are left out. For each month I checked that the number of issues fetched matched GitHub's own count. The labels are as they stood on 31 October 2026. Email addresses in issue text were redacted.

Labels follow the repository's [label guide](https://github.com/scikit-learn/scikit-learn/wiki/labels). Bug becomes Bug, and Enhancement or New Feature becomes Feature Request.

| Step | Issues |
| --- | ---: |
| Collected | 1,757 |
| Neither label (documentation, CI, triage, RFC, unlabeled and others) | 907 |
| Both labels | 3 |
| Used in the model | 847 (568 Bug, 279 Feature Request) |

### Change since the midterm

At the Week 7 midterm I had 908 closed issues, fetched as 500 per label. Each label had its own cap, so the Bug pages only went back to October 2023 while the Enhancement pages went back to 2013. When I split by date, the newest 20% had 177 bugs and 5 enhancements, which is too few to test anything, and I did not train a model on it. I ended the midterm with three next steps: recheck recent labels, require a test set with enough of each class, and then compare TF-IDF + logistic regression with the majority rule. The recheck of 96 recent issues found no Enhancement labels and nine New Feature labels, so Feature Request now covers both, as the repository's label guide does. I replaced the capped sample with the month-by-month collection above, which gives a test set with 51 feature requests, and the comparison is in the Results section. The old file is still in `data/scikit_learn_issues_bug_enhancement_sample.csv` so the notebook can show the problem.

## Limits

About half of all new issues fall outside the two classes: 907 of the 1,757 collected. The model would still give each of them a Bug or Feature Request label, so they need a manual route.

18 of the 119 bugs in the test were suggested as Feature Request. A bug in the feature queue may wait longer for a fix. I did not measure how much longer.

The percentages in the app come straight from the model and are not calibrated, so 76% does not mean the label is right 76% of the time.

Labels are a snapshot from October 2026. Some may have been added or changed after the issue was opened.

All of this is for one repository over one period. Another project would need its own test.

## Recommendation

Run a four-week pilot in which maintainers see the suggestion and still make the decision, and keep labels manual throughout. Alternate new issues between showing the suggestion and hiding it. Measure the seconds from opening an issue to the first label, how often the maintainer changes the suggestion, and how long bugs that were suggested as Feature Request wait for a first reply. Stop the pilot if reviewer time does not go down or if those bugs wait longer.

## What is in this repository

| Path | Contents |
| --- | --- |
| `issue_triage_full_pipeline_lr103.ipynb` | Executed notebook: data checks, the midterm comparison, evaluation, paired test, leakage checks, model selection by cross-validation, coefficients, error list and the live-audit switch |
| `triage.py` | Text cleaning, the date split, baseline, model and prediction. The notebook and the app both use it |
| `app.py` | The Streamlit app, the same code that is deployed |
| `train.py` | Runs the evaluation and saves `evaluation.json` |
| `collect_issues.py` | Collects the data again from GitHub (needs the GitHub CLI) |
| `test_triage.py` | Tests for cleaning, label mapping, split counts and prediction |
| `make_notebook.py`, `execute_notebook.py` | Build and run the notebook |
| `data/` | The labeled issues, the raw issues, the collection audit and the old midterm sample |
| `presentation/` | Slides, speaker notes, and the scripts that make the figures and the deck |
| `owlet/` | The OWLET evaluation, the script that counts the sessions, the week manifest, the turn coding and the counts |
| `rehearsal/` | Guide for the four-minute live audit and the Q&A |
| `requirements*.txt` | `requirements.txt` for the app, `requirements-notebook.txt` for the notebook and tests, `requirements-docs.txt` for the slides and PDF, `requirements-lock.txt` for the exact versions I used |

## How to reproduce

These steps were tested with Python 3.12 on macOS, starting from a fresh clone of this repository.

```bash
git clone https://github.com/LOHITHR29/rcel506-final-project.git
cd rcel506-final-project
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-notebook.txt
.venv/bin/python -m pytest -q          # 3 tests
.venv/bin/python train.py              # accuracy 0.8824, macro F1 0.8702
.venv/bin/python execute_notebook.py   # runs every notebook cell and saves the outputs
.venv/bin/streamlit run app.py         # runs the app locally
```

To get the exact package versions, install `requirements-lock.txt` instead. To rebuild the figures, slides and OWLET PDF, install `requirements-docs.txt` and run `python presentation/make_figures.py` and `python presentation/build_deck.py`. The OWLET script needs the private exports; `owlet/README.md` explains this.

In Colab, the first cell of the notebook downloads the CSV and the audit file from this repository if they are missing, and checks the CSV against its SHA-256 hash.

To collect the data again, run `python collect_issues.py --start 2024-01 --end 2026-10 --refresh`. Labels change over time, so the counts may differ.

## Deployment

The public app runs on Streamlit Community Cloud from my earlier repository, [github-issue-triage-assistant-rcel506](https://github.com/LOHITHR29/github-issue-triage-assistant-rcel506). The files `app.py`, `triage.py`, `requirements.txt` and the data in this repository are identical to that deployment, so this repository could be deployed as it is, with `app.py` as the main file.

On 3 December 2026 the public URL was opened in a new browser tab and three issues were tried. A sparse-matrix crash report came back as Bug (60.9%). A request for sample weights in early stopping came back as Feature Request (76.0%). A KMeans report about stale labels came back as Bug (54.7%). The notebook gives the same scores for the same text.
