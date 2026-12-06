# Live audit (4 minutes) and Q&A (3 minutes)

Lohith Regalla (lr103), RCEL 506. The expected outputs below come from a fresh run on 3 December 2026 and match the notebook in this repository.

## Five minutes before

1. Open the notebook in Colab from GitHub: https://colab.research.google.com/github/LOHITHR29/rcel506-final-project/blob/main/issue_triage_full_pipeline_lr103.ipynb
2. Choose Runtime, then Run all. The first cell downloads the CSV and checks its hash. The whole notebook takes under a minute in Colab.
   - If Colab says Run all is turned off for a shared notebook, click Copy to Drive first, or run the cells one by one with Shift+Enter.
   - If Colab warns that the notebook was not written by Google, click Run anyway. It is your notebook.
3. Open the app in a second tab and wake it up if it is asleep, which can take a minute: https://scikit-learn-issue-triage-lr103.streamlit.app/
4. Type the sparse-matrix bug report from slide 9 into the app yourself, so the number you quote on the slide is one you have seen.

The code cells are numbered 1 to 17 in the order they appear. The section names match the notebook headings.

## The four minutes

| Time | What to do | What to say | What you should see |
| --- | --- | --- | --- |
| 0:00 to 0:40 | Scroll to cell 3 in "Read and verify the data". | "This is every scikit-learn issue created from January 2024 to October 2026. I collected 1,757, and 847 have exactly one of the two labels." | `All issues collected: 1757`, `Usable binary issues: 847`, Bug 568, Feature Request 279 |
| 0:40 to 1:20 | Run a prediction. Go to the last cell (17), change `feature_title` to `"Add a verbose option to cross_validate"` and run the cell. | "This is the same function the app calls. I'll give it a new title and run it." | Two lines, `Bug report:` and `Feature request:`. With the new title the feature line shows Feature Request at about 0.78. The original text gives Bug 0.609 and Feature Request 0.76. |
| 1:20 to 2:00 | Show the confusion matrix in cell 9, then the counts in cell 8 just above it. | "101 bugs right, 18 bugs sent to the feature queue, 2 feature requests sent to the bug queue, 49 right. Always saying Bug gets 119 right; the model gets 150." | The grid 101 / 18 / 2 / 49. Cell 8 prints `baseline 119, model 150`, then 49, 18, `Net gain: 31` and the McNemar p-value `0.000194`. |
| 2:00 to 3:20 | Change one setting. In cell 15, under "Live audit and example", change `TEXT_SOURCE = "title_and_body"` to `TEXT_SOURCE = "title_only"` and run just that cell. | "Now the model reads only the title. The split, the settings and the baseline are the same. The only change is what text it sees." | `Text source: title_only`, `Accuracy: 0.8412 | macro F1: 0.8177`, matrix `[[102, 17], [10, 41]]` |
| 3:20 to 3:50 | Explain the result. | "With only the title it finds 41 of the 51 feature requests instead of 49, and feature requests sent to the bug queue go from 2 to 10. Bugs hardly change, 17 misrouted instead of 18. Most of what tells a feature request apart is in the description." | |
| 3:50 to 4:00 | Put it back. Set `TEXT_SOURCE = "title_and_body"` and run cell 15 again. | "And back to the setting I reported." | `Accuracy: 0.8824 | macro F1: 0.8702`, matrix `[[101, 18], [2, 49]]` |

If Edgar asks for feature importance, go to cell 12 ("What the model looks at"): the coefficient chart and the odds table are there, and cell 13 below it shows that none of the 18 missed bugs had a traceback.

If an edit goes wrong, Runtime, then Restart and run all, puts everything back in under a minute.

Without Colab, after the setup in the README: `.venv/bin/python execute_notebook.py` reruns the whole notebook and saves the outputs, and `.venv/bin/python train.py` prints the evaluation.

## OWLET evaluation in the Q&A (about 45 seconds)

Edgar's brief asks you to present the OWLET evaluation briefly in the Q&A stage. Put up the backup slide (slide 12, after "Check it yourself") and say:

"My AI junior assistant, OWLET, was fast and unreliable. In half of my real requests I was correcting it, 34 of 68, and that didn't improve over the term. Its worst habit was saying 'I have executed' when it had run nothing; that phrase is in 24 of its 88 replies. My main redirection was in Week 9: it typed in Bug as the majority class, then typed in Enhancement when I objected, and I made it learn the class from the training labels with DummyClassifier, which is what the final project uses. My decision is to retrain it as a drafting assistant, with a person running every number, and to let it go if it claims to have run code again. The counts come from a Python script in the owlet folder, and its README explains where an LLM helped."

## Likely questions

Each answer names something you can open on screen.

### Why only Bug and Feature Request?

"Those are the two calls a maintainer makes most often on a new issue, and the repository's label guide defines both. Everything else, like documentation and CI, stays with a person. The app says so on its front page."
Show: README "Data" section, the banner at the top of the app.

### Why only the title and the body?

"That's all a maintainer has when an issue opens. Labels, comments and close dates come later, and author fields could be used to profile people, so I left them out."
Show: `clean_text` in `triage.py`.

### Why did the label change from Enhancement to Feature Request?

"scikit-learn uses two labels for new behavior, Enhancement and New Feature. When I looked at recent issues in Week 9, none had Enhancement and nine had New Feature. The label guide treats both as new behavior, so both count as Feature Request. Three issues had both Bug and a feature label, and I left those out."
Show: `target()` in `collect_issues.py`, `label_mapping` in `data/collection_audit.json`.

### How do you know there's no leakage?

"Before training I remove words like bug and feature, the template headings and the version dumps. Then I checked: no label words are left, and no test issue is a copy or near copy of a training issue. The highest similarity is 0.69. The words the model leans on for bugs are things like import, error and file, and for feature requests would, add and allow, which is how people actually write those issues."
Show: cell 10 output.

### Why split by date instead of at random?

"When it's used for real, the model only ever sees the past. A random split would put future issues into training. Mine trains on everything up to 17 February 2026 and tests on everything after it."
Show: cell 7 output, the "Train ends" and "Test starts" lines.

### Why is always-Bug a fair baseline?

"It's what you'd do with no model at all, and its answer comes from the training labels through DummyClassifier. Nobody typed it in. It gets 70% accuracy, so accuracy on its own doesn't say much here. It never finds a feature request, and that's where the model earns its place."
Show: `fit_and_evaluate` in `triage.py`, cell 8.

### Which words matter most? (feature importance)

"Each word gets a coefficient. Pasted code pushes toward Bug: import, np, print, error. Request wording pushes toward Feature Request: add, would, currently. Each word is a small push. In a typical issue, add raises the odds of Feature Request by about 10% and import lowers them by about 6%. A report with a traceback has dozens of code words, so it lands firmly on Bug. That's why none of the 18 missed bugs had a traceback: they were wrong results described in words. For a maintainer, the reports to read carefully are bug reports with no traceback that the model calls Feature Request."
Show: cells 12 and 13, slide 7.

### Why macro F1?

"Accuracy rewards always saying Bug. Macro F1 averages the score of each class, so a rule that misses every feature request drops to 0.41. The model gets 0.87."
Show: the table in cell 7.

### Could the improvement be luck?

"Both were tested on the same 170 issues. The model was right on 49 that the baseline got wrong, and the baseline was right on 18 that the model got wrong. The exact McNemar test gives p = 0.0002, and the bootstrap range for the accuracy gain is 9 to 28 points. That covers this test period and nothing beyond it."
Show: cell 8.

### How did you choose the settings?

"I fixed them before running the test: single words and pairs of words, and logistic regression with balanced class weights. Then I compared seven models with 5-fold time-based cross-validation on the training data only. A linear SVM and a less regularized logistic regression scored slightly higher, 0.90 against 0.88, but every balanced linear model was within one standard deviation of the others, so that difference is noise. I kept logistic regression because it was chosen in advance and it gives the probabilities the app shows. The one setting with a clear effect is class weighting: without it the model drops to 0.56 on the earliest fold. I never tuned anything on the test set."
Show: the table in cell 11.

### What happens to the other issue types?

"About half of new issues are neither type, 907 of 1,757. If you gave one to the model it would still answer Bug or Feature Request, and it would be wrong. So the pilot keeps a manual route for those, and the next step would be either a gate where a maintainer marks the issue in scope first, or an option for the model to abstain."
Show: the chart in cell 4, README "Limits".

### What about the 18 bugs that went to the wrong queue?

"That's the main risk. They include scalers producing NaN statistics and a wrong best score in RidgeClassifierCV, so they're real bugs. When the model says Bug it was right 101 times out of 103. When it says Feature Request it was right 49 out of 67, so every Feature Request suggestion gets checked. Sixteen of the 18 scored between 0.51 and 0.58, so a review band might catch them, but I'd set that cutoff on training data. Six of the 18 had BUG in the title, which I strip on purpose; in real use the author's own tag would help."
Show: the error list in cell 14, the traceback check in cell 13, slide 8.

### Did you measure time saved?

"No, and I don't claim any. The pilot would measure the seconds to the first label with and without the suggestion."
Show: slide 10.

### What was the OWLET correction?

"In Week 9 OWLET typed in Bug as the majority class. When I told it the class had to come from the training data, it typed in Enhancement instead. I asked for `y_train.value_counts().idxmax()` or DummyClassifier and ran it myself in Colab: 0.0275 accuracy on the old capped test set. That was the old sample. What I took from it is that a typed-in label breaks as soon as the data changes, so the final project uses DummyClassifier on the training labels."
Show: section 3 of `owlet/OWLET_evaluation_lr103.pdf`, `triage.py`.

### Would you keep OWLET?

"I'd retrain it. I wouldn't hire it as it is, because it said it had run checks that it never ran. But its write-ups in Weeks 2 and 11 saved me real work, so I'd keep it on a fixed trial as a drafting assistant, with a person running every number. If it claims to have run code again, or puts back a hard-coded value after a correction, I'd let it go."
Show: section 5 of the OWLET PDF.

### Did Professor Edgar ask for these changes?

"No. When I checked Canvas on October 16 there were no written midterm comments, and I found the capped-sample problem myself. His feedback in Week 2 was that my first idea didn't have a clear practical problem, and that's why I'm doing issue triage."
Show: slide 3. Check Canvas before the presentation in case comments were added after October 16, and change this answer if they were.
