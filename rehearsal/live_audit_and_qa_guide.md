# Live audit (4 minutes) and Q&A (3 minutes): rehearsal guide

Lohith Regalla (lr103), RCEL 506. All outputs below were produced by a fresh run on 3 December 2026 and match the committed notebook.

## Before the session (5 minutes ahead)

1. Open the notebook in Colab from GitHub: `https://colab.research.google.com/github/LOHITHR29/rcel506-final-project/blob/main/issue_triage_full_pipeline_lr103.ipynb`
2. **Runtime → Run all.** The first cell downloads the CSV and checks its SHA-256. A full run takes under a minute in Colab (about 6 seconds locally).
   - If Colab says "Run all" is disabled for a shared notebook, click **Copy to Drive** first, or run cells one at a time with Shift+Enter.
   - If Colab warns "This notebook was not authored by Google", click **Run anyway**. It is your notebook.
3. Open the app in a second tab and wake it if it is asleep (it can take a minute): `https://scikit-learn-issue-triage-lr103.streamlit.app/`

Code cells are numbered below in the order they appear (1 to 15). The headings match the notebook.

## The 4-minute audit

| Time | Do this | Say this | You should see |
| --- | --- | --- | --- |
| 0:00 to 0:40 | Scroll to **Data** cell 3 (`issues = load_issues(...)`). | "The data is every scikit-learn issue created from January 2024 to October 2026. 1,757 collected, 847 have exactly one of the two labels." | `All issues collected: 1757`, `Usable binary issues: 847`, Bug 568, Feature Request 279 |
| 0:40 to 1:20 | **Run a prediction.** Go to the last cell (15). Change `feature_title` to something new, for example `"Add a verbose option to cross_validate"`, and run the cell. | "This is the same function the app calls. I'll change the input and run it." | Two lines starting `Bug report:` and `Feature request:`. With the original text: Bug 0.609 / FR 0.391 and Bug 0.24 / FR 0.76. A new title gives new numbers. |
| 1:20 to 2:00 | **Show the confusion matrix.** Scroll to **Confusion matrix** (cell 9). Point at the top-right cell, then cell 8 above it. | "101 bugs correct, 18 bugs sent to the feature queue, 2 feature requests sent to the bug queue, 49 correct. Against always-Bug: 150 right versus 119, net 31." | Heat map 101 / 18 / 2 / 49. Cell 8 prints `baseline 119, model 150`, `49`, `18`, `Net gain: 31`, McNemar p `0.000194` |
| 2:00 to 3:20 | **Change one meaningful setting.** Go to **3. Live audit** (cell 13). Change `TEXT_SOURCE = "title_and_body"` to `TEXT_SOURCE = "title_only"`. Run only this cell. | "Now the model reads only the title. The split, the settings and the baseline stay the same; only the input changes." | `Text source: title_only`, `Accuracy: 0.8412 | macro F1: 0.8177`, matrix `[[102, 17], [10, 41]]` |
| 3:20 to 3:50 | Explain the change. | "Without the description it finds 41 of 51 feature requests instead of 49. Feature requests sent to the bug queue go from 2 to 10. Bugs barely change: 17 misrouted instead of 18. The description carries most of the signal for spotting feature requests." | |
| 3:50 to 4:00 | **Restore.** Set `TEXT_SOURCE = "title_and_body"`, run cell 13 again. | "And back to the reported setting." | `Accuracy: 0.8824 | macro F1: 0.8702`, matrix `[[101, 18], [2, 49]]` |

Backup if the edit goes wrong: **Runtime → Restart and run all** restores everything from the saved code in under a minute.

Local alternative (no Colab), after the setup in the README: `.venv/bin/python execute_notebook.py` reruns the whole notebook and saves its outputs, and `.venv/bin/python train.py` prints the evaluation numbers.

## Q&A: short answers you can say aloud

Each answer points to something you can open.

**Why only Bug vs Feature Request? (scope)**
"Those are the two decisions a maintainer makes most often on a new issue, and the repository's label guide defines them clearly. Everything else, like docs and CI, stays with a person. The app says that on its front page." *Point to:* README "Scope", app info banner.

**Why only title and body? (variable selection)**
"That's all a maintainer has when the issue opens. Labels, comments, close dates and author fields come later or could profile people, so they're excluded." *Point to:* `triage.py` `clean_text`, notebook section 2 text.

**Why did the labels change from Enhancement to Feature Request?**
"scikit-learn uses two labels for new behavior, Enhancement and New Feature. In my Week 9 audit of recent issues, zero had Enhancement and nine had New Feature. Following the label guide, both count as Feature Request. Issues with both Bug and a feature label, 3 of them, are excluded as ambiguous." *Point to:* `collect_issues.py` `target()`, `data/collection_audit.json` `label_mapping`.

**How do you know there's no leakage?**
"I remove label words like bug and feature, template headings and version dumps before training. Then I checked: zero label words left, zero exact or near-duplicate issues across the split, highest similarity 0.69. The top words are things like 'import', 'error' and 'file' for bugs, and 'would', 'add', 'allow' for features, which is what people actually write." *Point to:* cell 10 output.

**Why a time-based split instead of random?**
"In real use the model only sees the past. A random split mixes future issues into training. Mine trains on everything up to 17 February 2026 and tests on everything after." *Point to:* cell 7 output, `Train ends` / `Test starts`.

**Why is always-Bug a fair baseline?**
"It's the rule you'd use with no model at all, and it's learned from training labels with DummyClassifier, not typed in. It scores 70% accuracy, so beating it on accuracy alone is not impressive. It never finds a feature request, and that's where the model earns its keep." *Point to:* `triage.py` `fit_and_evaluate`, cell 8.

**Why macro F1?**
"Accuracy rewards always saying Bug. Macro F1 averages the score for each class, so missing every feature request drags it down to 0.41. The model gets 0.87." *Point to:* cell 7 table.

**Is the gain real or luck?**
"Both systems saw the same 170 issues. The model was right on 49 the baseline missed, the baseline was right on 18 the model missed. An exact McNemar test gives p = 0.0002. The bootstrap range for the accuracy gain is 9 to 28 points. That covers this test period only." *Point to:* cell 8.

**How did you choose the model settings?**
"I declared them before the test: one and two-word TF-IDF terms and logistic regression with balanced class weights. I ran a training-only check that splits the 677 training issues by time again. The declared setting scored 0.90 macro F1 there; some unweighted settings scored higher, but that validation block has only 28 feature requests, so I didn't switch. I never tuned on the test set." *Point to:* cell 11 table.

**What happens to other issue types?**
"About half of new issues are neither type: 907 of 1,757. The model will still give them a Bug or Feature Request label if you ask, which would be wrong. So the pilot keeps a manual route for them, and the next step is to test either a maintainer gate or an abstain option." *Point to:* cell 4 chart, README "Limits".

**What about the 18 bugs sent to the wrong queue?**
"That's the main risk. They include NaN statistics in scalers and a wrong best score in RidgeClassifierCV, real bugs. When the model says Bug it was right 101 of 103 times; when it says Feature Request, 49 of 67. So every Feature Request suggestion gets a human check. 16 of the 18 had scores between 0.51 and 0.58, so a review band might catch them, but I'd set that cutoff on training data, not the test set. Six of the 18 had 'BUG' in the title, which I strip on purpose. In real use the author's own tag would already help." *Point to:* cell 12 error list, slide 7.

**Did you measure time saved?**
"No. I don't claim any time saved. The pilot would measure seconds to first label with and without the suggestion." *Point to:* slide 9.

**What was the OWLET correction?**
"In Week 9 OWLET hard-coded Bug as the majority class. When I said it had to come from the training data, it hard-coded Enhancement instead. I asked for `y_train.value_counts().idxmax()` or DummyClassifier, and I ran it myself in Colab: 0.0275 accuracy on the old capped test set. That was the old sample. The point is that a typed-in label breaks when the data changes. The final project uses DummyClassifier on training labels." *Point to:* `owlet/OWLET_evaluation_lr103.pdf` section 3, `triage.py`.

**Did Professor Edgar ask for these changes?**
"No. When I checked Canvas on October 16 there were no written midterm comments. I found the capped-sample problem myself. His earlier feedback, in Week 2, was that my first project idea didn't have a clear practical problem, which is why I'm doing issue triage." *Point to:* slide 3. **Check Canvas before presenting** in case comments were posted after October 16, and update this answer if so.
