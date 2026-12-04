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

**Lohith Regalla (lr103) | RCEL 506 | Final project notebook**

## Question and value

Can the title and description of a newly opened scikit-learn issue help a maintainer decide whether it is a **Bug** or a **Feature Request**? The app offers a preliminary suggestion for human review. Its possible value is less first-pass sorting work. This notebook does not measure staff time saved.

The target is based on the repository's labels at collection time. **Bug** maps to Bug. **Feature Request** maps to Enhancement or New Feature, following the repository's [label guide](https://github.com/scikit-learn/scikit-learn/wiki/labels). Issues with neither category or with both categories are outside this binary experiment.

The collection covers issues created from January 2024 through October 2026. It queries every month and checks each page count. Email addresses in issue text were redacted before saving. The saved data makes this notebook reproducible without a GitHub token. This is a repository-specific evaluation, not a promise of reliable automatic labeling.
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

The extraction used GitHub issue search with `is:issue`, so pull requests are excluded by the query. It fetched every page for each creation month and rejected any incomplete month. Labels are a snapshot at retrieval, so a later label change can affect the historical target. The raw cohort and month-level audit are bundled in the repository.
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
More than half of the collected issues have neither target label. The app is therefore a **binary suggestion tool for the defined subset**, and a maintainer must route other issue types.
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

The Week 7 midterm used a different sample: 1,000 closed issues fetched as 500 per requested label, cleaned to 908. Because each label had its own cap, Bug pages reached back only to late 2023 while Enhancement pages reached back to 2013. A time split of that file left almost no Enhancement issues in the newest 20%. The cell below reproduces that problem from the archived file. The final project replaced it with every issue created in each month from January 2024 through October 2026, so the class mix in each period is the repository's own mix, not an artifact of the caps.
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

The oldest 80% of usable issues are training data and the newest 20% are held out for testing. TF-IDF learns its vocabulary only from training text inside the pipeline. The model uses title and body after removing explicit target words, issue-template headings, the generic “No response” placeholder, and the automatic Versions section. Dates, labels, IDs, and other metadata are never model inputs.

The majority-class classifier uses training labels only. Macro F1 gives equal weight to each class.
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

Both systems see the same held-out issues, so the fair comparison is paired: on how many issues is one right and the other wrong? An exact McNemar test uses only those disagreements. A paired bootstrap (5,000 resamples of the 170 issues, fixed seed) gives a range for the gain. These describe this one holdout period. They do not prove the gain will hold for future issues.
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

Rows are the maintainer label snapshot; columns are the model's suggestion. The top-right cell counts real bugs that would be suggested as feature requests.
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

These checks look for shortcuts the model could use instead of the issue's meaning: label words left in the text, the same issue text on both sides of the split, and near-copies. The near-duplicate check fits its vocabulary on training text only. The top-weighted terms are printed so a reader can judge whether they are reasonable signals.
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
### How the model settings were chosen

The settings in `fit_and_evaluate` were declared before the final test was run: word and two-word TF-IDF terms, terms in at least two training issues, sublinear term frequency, and Logistic Regression with balanced class weights (training data is about two-thirds Bug). They were not tuned on the 170 test issues. The cell below is a training-only check: it splits the 677 training issues in time order again (oldest 80% / newest 20%) and scores a few alternatives on that inner validation block. That block has only 28 feature requests, so small differences are noise. The final settings were left unchanged.
"""),
    code("""
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

inner_cut = int(len(result.train) * 0.8)
inner_train, inner_val = result.train.iloc[:inner_cut], result.train.iloc[inner_cut:]
print("Inner training:", inner_train.issue_type.value_counts().to_dict(),
      "| inner validation:", inner_val.issue_type.value_counts().to_dict())
rows = []
for C in (0.3, 1.0, 3.0):
    for weight in ("balanced", None):
        candidate = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.95, max_features=30000, sublinear_tf=True)),
            ("logistic_regression", LogisticRegression(C=C, class_weight=weight, max_iter=1000, solver="liblinear")),
        ]).fit(inner_train.text, inner_train.issue_type)
        rows.append({"C": C, "class_weight": str(weight),
                     "validation macro F1": round(f1_score(inner_val.issue_type, candidate.predict(inner_val.text), average="macro"), 4),
                     "declared setting": C == 1.0 and weight == "balanced"})
display(pd.DataFrame(rows))
"""),
    md("""
### Errors to inspect

Every test issue the model got wrong, with a link to the original issue on GitHub.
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

**Live code change.** `TEXT_SOURCE` controls what the model reads. The final setting is `"title_and_body"`. Change it to `"title_only"` and rerun this one cell: the split, model settings, and baseline stay the same, and only the input text changes. Set it back to `"title_and_body"` and rerun to restore the reported result.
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
Change `year` below to inspect any creation year in the saved data. Rerun the cell and the count and rows will update.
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
## Interpretation and limits

On the 170 newest issues, always suggesting Bug is right 119 times. The text model is right 150 times. It recovers 49 feature requests the baseline misses and sends 18 real bugs toward the feature-request queue, a net gain of 31 correct first-pass suggestions. The exact McNemar test (p < 0.001) says this gain is unlikely to be chance within this holdout.

The text model improves on the majority-class baseline on this saved, chronological holdout. This supports a **proof of concept** for human-reviewed first-pass triage within scikit-learn. It does not prove that maintainer time is saved. It also does not cover unlabeled, documentation, CI, or other issue types.

Labels are the state observed at collection time, not label events reconstructed at creation. The repository's use of labels and issue templates can change. A future operational study should collect another recent cohort, verify label timing, measure reviewer effort, and test a manual-review or abstain route before any automatic labeling.

Live app: https://scikit-learn-issue-triage-lr103.streamlit.app/
Final handover repository: https://github.com/LOHITHR29/rcel506-final-project
App source used by the deployment: https://github.com/LOHITHR29/github-issue-triage-assistant-rcel506
"""),
]

notebook = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {
    "display_name": "Python 3", "language": "python", "name": "python3"}})
nbf.validate(notebook)
nbf.write(notebook, OUT)
print(OUT)
