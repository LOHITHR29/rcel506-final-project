"""Build the self-contained, executable project notebook."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import nbformat as nbf


ROOT = Path(__file__).parent
DATA = ROOT / "data" / "scikit_learn_issues_date_cohort_labeled.csv"
SOURCE = ROOT / "triage.py"
OUT = ROOT / "issue_triage_full_pipeline_lr103.ipynb"
SHA256 = hashlib.sha256(DATA.read_bytes()).hexdigest()
BASE = "https://raw.githubusercontent.com/LOHITHR29/rcel506-final-project/main/data"


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text: str):
    return nbf.v4.new_code_cell(text.strip())


cells = [
    md("""
# GitHub Issue Triage Assistant

Lohith Regalla (lr103), RCEL 506 final project notebook

## The question

Can the title and description of a new scikit-learn issue help a maintainer decide whether it is a Bug or a Feature Request? The app makes a first suggestion and a maintainer reviews it. If it works, the maintainer spends less effort on the first sort. This notebook does not measure how much time that saves.

The target comes from the repository's labels at the time the data was collected. Bug is Bug. Enhancement and New Feature both count as Feature Request, as in the repository's [label guide](https://github.com/scikit-learn/scikit-learn/wiki/labels). Issues with neither label, or with both, are left out of this two-class experiment.

The data covers issues created from January 2024 to October 2026. Every month was queried separately and the page counts were checked. Email addresses in issue text were redacted before saving. Because the data is saved in the repository, the notebook runs without a GitHub token. The results apply to scikit-learn and to this period; they say nothing yet about automatic labeling in other projects.
"""),
    code(f"""
from pathlib import Path
from urllib.request import urlopen
import hashlib
import json
import matplotlib.pyplot as plt
import pandas as pd

DATA_NAME = "scikit_learn_issues_date_cohort_labeled.csv"
DATA_PATH = Path("data") / DATA_NAME
if not DATA_PATH.exists():
    DATA_PATH = Path(DATA_NAME)
    DATA_PATH.write_bytes(urlopen("{BASE}/" + DATA_NAME).read())

EXPECTED_SHA256 = "{SHA256}"
actual_hash = hashlib.sha256(DATA_PATH.read_bytes()).hexdigest()
assert actual_hash == EXPECTED_SHA256, "The CSV does not match the audited project data"

AUDIT_PATH = Path("data/collection_audit.json")
if AUDIT_PATH.exists():
    audit = json.loads(AUDIT_PATH.read_text())
else:
    audit = json.loads(urlopen("{BASE}/collection_audit.json").read())
print("Data file:", DATA_PATH)
print("SHA-256:", actual_hash)
print("Collected at:", audit["retrieved_at"])
"""),
    md("""
## 1. Read and verify the data

The data was collected with GitHub's issue search using `is:issue`, which leaves out pull requests. Every page was fetched for each month, and a month was rejected if any page was missing. Labels are as they stood on the collection date, so a label changed later would change the target. The raw issues and the month-by-month audit are both in the repository.
"""),
    code(SOURCE.read_text()),
    code("""
issues = load_issues(DATA_PATH)
print("All issues collected:", audit["raw_count"])
print("Excluded, neither target:", audit["excluded"]["neither_target"])
print("Excluded, both categories:", audit["excluded"]["ambiguous"])
print("Usable binary issues:", len(issues))
print("Unique issue numbers:", issues.issue_number.nunique())
print("Date range:", issues.created_at.min(), "to", issues.created_at.max())
print("Class counts:\\n", issues.issue_type.value_counts())
print("Missing values:\\n", issues[["title", "body", "created_at", "issue_type"]].isna().sum())
assert len(issues) == audit["labeled_count"]
assert len(issues) + sum(audit["excluded"].values()) == audit["raw_count"]
display(issues[["issue_number", "created_at", "title", "issue_type"]].head())
"""),
    code("""
coverage = pd.Series({
    "Bug": audit["class_counts"]["Bug"],
    "Feature Request": audit["class_counts"]["Feature Request"],
    "Neither category": audit["excluded"]["neither_target"],
    "Both categories": audit["excluded"]["ambiguous"],
})
fig, ax = plt.subplots(figsize=(9, 4.5))
colors = ["#2d6a8a", "#e5a23b", "#a9afb4", "#b76565"]
bars = ax.barh(coverage.index[::-1], coverage.values[::-1], color=colors[::-1])
ax.bar_label(bars, padding=5)
ax.set_xlim(0, coverage.max() * 1.15)
ax.set_xlabel("Issues created Jan 2024 to Oct 2026")
ax.set_title("Which collected issues fit the binary target?")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
"""),
    md("""
More than half of the collected issues have neither label. The app can only suggest Bug or Feature Request, so a maintainer still has to route every other kind of issue.
"""),
    code("""
by_quarter = (issues.assign(quarter=issues.created_at.dt.tz_localize(None).dt.to_period("Q").astype(str))
             .groupby(["quarter", "issue_type"]).size().unstack(fill_value=0)
             .reindex(columns=LABELS, fill_value=0))
ax = by_quarter.plot(kind="bar", stacked=True, figsize=(11, 4.5),
                     color=["#2d6a8a", "#e5a23b"], width=0.78)
ax.set_title("Target-labeled issues by creation quarter")
ax.set_xlabel("")
ax.set_ylabel("Issues")
ax.legend(title="Label", frameon=False)
ax.spines[["top", "right"]].set_visible(False)
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()
display(by_quarter)
"""),
    md("""
### What changed after the midterm

The Week 7 midterm used a different sample: 1,000 closed issues fetched as 500 per label and cleaned down to 908. Each label had its own cap, so the Bug pages reached back only to late 2023 while the Enhancement pages went back to 2013. Split by date, that file left almost no Enhancement issues in the newest 20%. The cell below shows the problem using the old file. The final project replaced it with every issue created in each month from January 2024 to October 2026, so the mix of classes in each period is the one the repository actually had.
"""),
    code("""
old_name = "scikit_learn_issues_bug_enhancement_sample.csv"
old_path = Path("data") / old_name
if not old_path.exists():
    old_path = Path(old_name)
    old_path.write_bytes(urlopen("{BASE}/" + old_name).read())
old = pd.read_csv(old_path, parse_dates=["created_at"]).sort_values(["created_at", "issue_number"])
old_cut = int(len(old) * 0.8)
print("Midterm sample:", len(old), "issues,", old.created_at.min().date(), "to", old.created_at.max().date())
print("Midterm oldest 80%:", old.iloc[:old_cut].issue_type.value_counts().to_dict())
print("Midterm newest 20%:", old.iloc[old_cut:].issue_type.value_counts().to_dict())
print("Final cohort:", len(issues), "issues,", issues.created_at.min().date(), "to", issues.created_at.max().date())
""".replace("{BASE}", BASE)),
    md("""
## 2. Train and test in time order

The oldest 80% of the usable issues are used for training and the newest 20% are held back for testing. TF-IDF learns its vocabulary from the training text only, inside the pipeline. The model reads the title and body after explicit label words, issue-template headings, the "No response" placeholder and the automatic Versions section have been removed. Dates, labels, issue numbers and other metadata are never given to the model.

The majority-class baseline is fitted on the training labels only. Macro F1 gives each class equal weight.
"""),
    code("""
result = fit_and_evaluate(issues)
print("Training:", result.metrics["train_count"], result.metrics["train_labels"])
print("Test:", result.metrics["test_count"], result.metrics["test_labels"])
print("Train ends:", result.metrics["train_end"])
print("Test starts:", result.metrics["test_start"])
scores = pd.DataFrame({
    "Majority baseline": result.metrics["baseline"],
    "TF-IDF + Logistic Regression": result.metrics["model"],
}).loc[["accuracy", "macro_f1"]]
display(scores)
display(pd.DataFrame(result.metrics["model"]["per_class"]).T)
"""),
    md("""
### Same 170 issues, side by side

Both systems are tested on the same issues, so the comparison is paired: on how many issues is one right and the other wrong? The exact McNemar test uses only those disagreements. A paired bootstrap (5,000 resamples of the 170 issues, fixed seed) gives a range for the gain. Both describe this one test period. Future issues could give a different result.
"""),
    code("""
import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import f1_score

y_test = result.test.issue_type.to_numpy()
model_pred = np.array(result.predictions)
base_pred = np.array(result.baseline_predictions)
model_right = model_pred == y_test
base_right = base_pred == y_test
only_model = int((model_right & ~base_right).sum())
only_base = int((~model_right & base_right).sum())
print("Majority label learned from training data:", result.baseline_predictions[0])
print(f"Correct first-pass suggestions: baseline {base_right.sum()}, model {model_right.sum()} of {len(y_test)}")
print("Model right, baseline wrong (feature requests recovered):", only_model)
print("Baseline right, model wrong (bugs sent to the feature-request queue):", only_base)
print("Net gain:", only_model - only_base)
print("Exact McNemar p-value:", round(binomtest(only_base, only_model + only_base, 0.5).pvalue, 6))

rng = np.random.default_rng(506)
gain_acc, gain_f1 = [], []
for _ in range(5000):
    i = rng.integers(0, len(y_test), len(y_test))
    gain_acc.append(model_right[i].mean() - base_right[i].mean())
    gain_f1.append(f1_score(y_test[i], model_pred[i], labels=LABELS, average="macro", zero_division=0)
                   - f1_score(y_test[i], base_pred[i], labels=LABELS, average="macro", zero_division=0))
print("Paired bootstrap 95% interval, accuracy gain:", np.percentile(gain_acc, [2.5, 97.5]).round(3))
print("Paired bootstrap 95% interval, macro F1 gain:", np.percentile(gain_f1, [2.5, 97.5]).round(3))
"""),
    md("""
### Confusion matrix

Rows are the maintainer labels and columns are the model's suggestions. The top-right cell is the number of real bugs that would be suggested as feature requests.
"""),
    code("""
matrix = pd.DataFrame(result.metrics["model"]["confusion_matrix"], index=LABELS, columns=LABELS)
fig, ax = plt.subplots(figsize=(6, 5))
image = ax.imshow(matrix.values, cmap="Blues")
for row in range(2):
    for col in range(2):
        ax.text(col, row, str(matrix.iloc[row, col]), ha="center", va="center",
                color="white" if matrix.iloc[row, col] > matrix.values.max() / 2 else "#1d2a35",
                fontsize=16, fontweight="bold")
ax.set_xticks(range(2), LABELS)
ax.set_yticks(range(2), LABELS)
ax.set_xlabel("Suggested")
ax.set_ylabel("Maintainer label snapshot")
ax.set_title("Chronological holdout: 170 issues")
plt.tight_layout()
plt.show()
"""),
    md("""
### Leakage and duplicate checks

These checks look for shortcuts the model could take: label words left in the text, the same issue text on both sides of the split, and near copies. The near-duplicate check learns its vocabulary from training text only. The terms with the largest weights are printed so a reader can judge whether they make sense.
"""),
    code("""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

label_words = re.compile(r"\\b(?:bug|bugs|feature|features|enhancement|enhancements|enh)\\b")
print("Cleaned texts still containing a label word:", int(issues.text.str.contains(label_words).sum()))
print("Exact cleaned-text matches across the split:", len(set(result.train.text) & set(result.test.text)))
train_titles = set(result.train.title.str.lower().str.strip())
print("Identical titles across the split:", int(result.test.title.str.lower().str.strip().isin(train_titles).sum()))
vectorizer = TfidfVectorizer().fit(result.train.text)
similarity = cosine_similarity(vectorizer.transform(result.test.text), vectorizer.transform(result.train.text)).max(axis=1)
print("Test issues with a training issue at cosine >= 0.9:", int((similarity >= 0.9).sum()),
      "| highest similarity:", round(float(similarity.max()), 3))
print("Latest training issue:", result.metrics["train_end"], "| earliest test issue:", result.metrics["test_start"])

terms = np.array(result.model.named_steps["tfidf"].get_feature_names_out())
order = np.argsort(result.model.named_steps["logistic_regression"].coef_[0])
print("Terms pushing toward Bug:", ", ".join(terms[order[:15]]))
print("Terms pushing toward Feature Request:", ", ".join(terms[order[-15:]]))
"""),
    md("""
### Model selection and tuning

The settings in `fit_and_evaluate` were fixed before the final test was run: single words and two-word phrases, terms that appear in at least two training issues, sublinear term frequency, and logistic regression with balanced class weights (about two-thirds of the training issues are bugs). The cell below checks that choice against six alternatives with 5-fold time-series cross-validation on the 677 training issues only. Each fold trains on older issues and scores the next block of newer ones, the same direction as the real test. The 170 test issues are not touched.

The linear SVM (0.899) and logistic regression with C=3 (0.897) score slightly above the final setting (0.883), but every class-balanced linear model is within one standard deviation of the others (about 0.035), so the differences are within fold-to-fold noise. I kept the declared logistic regression because it was fixed in advance and it gives the probabilities the app displays. Class weighting is the setting with a clear effect: without it, logistic regression falls to 0.56 macro F1 on the earliest fold, where it has few feature requests to learn from.
"""),
    code("""
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

def tfidf():
    return TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.95, max_features=30000, sublinear_tf=True)

candidates = {
    "Logistic regression, C=1, balanced (final)": LogisticRegression(C=1, class_weight="balanced", max_iter=1000, solver="liblinear"),
    "Logistic regression, C=1, unweighted": LogisticRegression(C=1, max_iter=1000, solver="liblinear"),
    "Logistic regression, C=0.3, balanced": LogisticRegression(C=0.3, class_weight="balanced", max_iter=1000, solver="liblinear"),
    "Logistic regression, C=3, balanced": LogisticRegression(C=3, class_weight="balanced", max_iter=1000, solver="liblinear"),
    "Logistic regression, C=10, balanced": LogisticRegression(C=10, class_weight="balanced", max_iter=1000, solver="liblinear"),
    "Linear SVM, balanced": LinearSVC(class_weight="balanced"),
    "Complement naive Bayes": ComplementNB(),
}
folds = TimeSeriesSplit(n_splits=5)
rows = []
for name, classifier in candidates.items():
    scores = cross_val_score(Pipeline([("tfidf", tfidf()), ("model", classifier)]),
                             result.train.text, result.train.issue_type, cv=folds, scoring="f1_macro")
    rows.append({"model": name, "mean macro F1": round(scores.mean(), 3), "standard deviation": round(scores.std(), 3),
                 "lowest fold": round(scores.min(), 3)})
display(pd.DataFrame(rows).sort_values("mean macro F1", ascending=False).reset_index(drop=True))
"""),
    md("""
### What the model looks at

Logistic regression gives every word or phrase a coefficient. A negative coefficient pushes an issue toward Bug and a positive one toward Feature Request. The chart shows the 12 strongest in each direction. The table turns a coefficient into an effect on one issue: for a typical training issue that uses the word, it shows how much the word alone multiplies the odds of Feature Request (a value below 1 means toward Bug).
"""),
    code("""
lr = result.model.named_steps["logistic_regression"]
vectorizer_fit = result.model.named_steps["tfidf"]
terms = np.array(vectorizer_fit.get_feature_names_out())
coefficients = lr.coef_[0]
order = np.argsort(coefficients)
top = np.r_[order[:12], order[-12:]]
fig, ax = plt.subplots(figsize=(8, 6.5))
ax.barh(terms[top], coefficients[top], color=["#2d6a8a" if c < 0 else "#e5a23b" for c in coefficients[top]])
ax.axvline(0, color="#666666", linewidth=0.8)
ax.set_xlabel("Coefficient (left: toward Bug, right: toward Feature Request)")
ax.set_title("Strongest words and phrases in the final model")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()

train_matrix = vectorizer_fit.transform(result.train.text)
effect_rows = []
for term in ["import", "error", "print", "site packages", "currently", "would be", "would", "add"]:
    column = vectorizer_fit.vocabulary_[term]
    values = train_matrix[:, column].toarray().ravel()
    used = values[values > 0]
    effect_rows.append({"word or phrase": term, "coefficient": round(coefficients[column], 2),
                        "training issues using it": len(used),
                        "odds multiplier in a typical issue": round(float(np.exp(coefficients[column] * np.median(used))), 2)})
display(pd.DataFrame(effect_rows))
"""),
    md("""
No single word decides the label. In a typical issue that uses it, "add" raises the odds of Feature Request by about 10% and "import" lowers them by about 6%. A bug report with a pasted traceback contains dozens of code words, and those small pushes add up to a confident Bug. A bug described only in words has few of them, and phrases like "should" or "would be" can tip it toward Feature Request. The cell below checks this against the test errors.
"""),
    code("""
y_actual = result.test.issue_type.to_numpy()
y_suggested = np.array(result.predictions)
has_traceback = result.test.body.fillna("").str.contains("Traceback", regex=False).to_numpy()
for label, mask in [("Bugs the model got right", (y_actual == "Bug") & (y_suggested == "Bug")),
                    ("Bugs sent to the feature queue", (y_actual == "Bug") & (y_suggested == "Feature Request"))]:
    print(f"{label}: {int(mask.sum())}, of which {int((mask & has_traceback).sum())} contain a traceback")
"""),
    md("""
### Errors to inspect

Every test issue the model got wrong, with a link to the issue on GitHub.
"""),
    code("""
errors = result.test.loc[[actual != predicted for actual, predicted in
                          zip(result.test.issue_type, result.predictions)],
                         ["issue_number", "created_at", "title", "issue_type", "source_url"]].copy()
errors["suggested"] = [prediction for actual, prediction in
                       zip(result.test.issue_type, result.predictions) if actual != prediction]
print("Errors:", len(errors))
display(errors.head(10))
"""),
    md("""
## 3. Live audit and example

`TEXT_SOURCE` sets what the model reads, and the reported setting is `"title_and_body"`. For the live code change, set it to `"title_only"` and rerun this one cell. The split, the settings and the baseline stay the same; only the input text changes. Set it back to `"title_and_body"` and rerun to get the reported result again.
"""),
    code("""
TEXT_SOURCE = "title_and_body"   # live audit: change to "title_only", rerun, then change back

audit_issues = issues.copy()
if TEXT_SOURCE == "title_only":
    audit_issues["text"] = [clean_text(title, "") for title in audit_issues.title]
audit_result = fit_and_evaluate(audit_issues)
print("Text source:", TEXT_SOURCE)
print("Accuracy:", audit_result.metrics["model"]["accuracy"], "| macro F1:", audit_result.metrics["model"]["macro_f1"])
print("Confusion matrix [[Bug->Bug, Bug->FR], [FR->Bug, FR->FR]]:", audit_result.metrics["model"]["confusion_matrix"])
"""),
    md("""
Change `year` below to look at any creation year in the saved data. Rerun the cell and the count and rows update.
"""),
    code("""
year = 2026
year_view = issues.loc[issues.created_at.dt.year == year]
print(f"{year}: {len(year_view)} target-labeled issues")
print(year_view.issue_type.value_counts())
display(year_view[["issue_number", "created_at", "title", "issue_type"]].head(10))
"""),
    code("""
# The same two inputs were typed into the deployed Streamlit app on 3 December 2026.
# The app showed Bug 60.9% / Feature Request 39.1% and Bug 24.0% / Feature Request 76.0%.
bug_title = "StandardScaler.inverse_transform raises ValueError on sparse CSR input after partial_fit"
bug_body = ("When I call partial_fit on a StandardScaler(with_mean=False) with a scipy CSR matrix and then call "
            "inverse_transform on the transformed output, it raises ValueError: setting an array element with a sequence. "
            "The same code works with a dense numpy array. Expected inverse_transform to return the original sparse matrix. "
            "Traceback points to sklearn/preprocessing/_data.py. Steps to reproduce: X = scipy.sparse.random(100, 5, format='csr'); "
            "sc = StandardScaler(with_mean=False); sc.partial_fit(X); sc.inverse_transform(sc.transform(X)).")
feature_title = "Add sample_weight support to HistGradientBoostingRegressor early stopping validation score"
feature_body = ("It would be useful if the validation score used for early stopping could take the sample weights of the "
                "held-out fraction into account. Right now the scorer ignores them, so users with weighted data cannot rely "
                "on early stopping. I propose adding an option so that the internal validation split passes sample_weight to "
                "the scorer. This would make the API consistent with fit(sample_weight=...). Happy to open a PR with tests and "
                "a changelog entry.")
print("Bug report:", predict_issue(result, bug_title, bug_body))
print("Feature request:", predict_issue(result, feature_title, feature_body))
"""),
    md("""
## What the results show

On the 170 newest issues, always suggesting Bug is right 119 times and the text model is right 150 times. The model finds 49 feature requests that the baseline misses and sends 18 real bugs toward the feature-request queue, a net gain of 31 correct first suggestions. The exact McNemar test (p < 0.001) makes chance an unlikely explanation for the gain within this test period.

This is a proof of concept for first-pass triage with a person reviewing every suggestion, inside scikit-learn. It does not show that maintainers save time, and it does not cover unlabeled issues, documentation, CI or any other type.

Labels were read on the collection date. They were not reconstructed as they stood when each issue was opened, and the repository's labels and templates can change. Before any automatic labeling, a follow-up study should collect a new recent set of issues, check when labels were added, measure reviewer effort, and test a manual route or an abstain option for issues outside the two classes.

Live app: https://scikit-learn-issue-triage-lr103.streamlit.app/
Repository: https://github.com/LOHITHR29/rcel506-final-project
Source of the deployed app: https://github.com/LOHITHR29/github-issue-triage-assistant-rcel506
"""),
]

notebook = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {
    "display_name": "Python 3", "language": "python", "name": "python3"}})
nbf.validate(notebook)
nbf.write(notebook, OUT)
print(OUT)
