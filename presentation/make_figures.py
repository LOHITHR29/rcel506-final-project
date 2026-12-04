"""Slide figures, computed from the data and model in this repository."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from triage import LABELS, fit_and_evaluate, load_issues  # noqa: E402

OUT = Path(__file__).parent / "figures"
OUT.mkdir(exist_ok=True)
BLUE, ORANGE, GRAY, INK, MUTED = "#257de0", "#f47230", "#b8bcc2", "#191919", "#666666"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.edgecolor": "#cccccc",
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})

result = fit_and_evaluate(load_issues(ROOT / "data" / "scikit_learn_issues_date_cohort_labeled.csv"))
m = result.metrics


def clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


# 1. Confusion matrix
cm = np.array(m["model"]["confusion_matrix"])
fig, ax = plt.subplots(figsize=(5.6, 4.6), dpi=200)
colors = [["#cfe2f8", "#fde0d0"], ["#fde0d0", "#cfe2f8"]]
for i in range(2):
    for j in range(2):
        ax.add_patch(plt.Rectangle((j, 1 - i), 0.97, 0.97, color=colors[i][j]))
        ax.text(j + 0.485, 1 - i + 0.55, str(cm[i, j]), ha="center", va="center", fontsize=34, fontweight="bold", color=INK)
        note = ["correct", "bug sent to\nfeature queue"][j] if i == 0 else ["feature request\nsent to bug queue", "correct"][j]
        ax.text(j + 0.485, 1 - i + 0.22, note, ha="center", va="center", fontsize=10.5, color=MUTED)
ax.set_xlim(0, 2); ax.set_ylim(0, 2)
ax.set_xticks([0.485, 1.485], ["Suggested Bug", "Suggested\nFeature Request"])
ax.set_yticks([1.485, 0.485], ["Actual Bug\n(119)", "Actual Feature\nRequest (51)"])
ax.tick_params(length=0, labelsize=12, colors=INK)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("Model on the 170 newest issues", fontsize=14, color=INK, loc="left")
fig.tight_layout(); fig.savefig(OUT / "confusion_matrix.png"); plt.close(fig)

# 2. Baseline vs model correct counts
y = result.test.issue_type.to_numpy(); p = np.array(result.predictions); b = np.array(result.baseline_predictions)
fig, ax = plt.subplots(figsize=(7.2, 3.0), dpi=200)
vals = [(b == y).sum(), (p == y).sum()]
bars = ax.barh(["Always suggest Bug\n(majority of training data)", "TF-IDF + logistic\nregression"], vals,
               color=[GRAY, BLUE], height=0.55)
for bar, v in zip(bars, vals):
    ax.text(v + 2, bar.get_y() + bar.get_height() / 2, f"{v} correct", va="center", fontsize=13, color=INK)
ax.set_xlim(0, 215); ax.invert_yaxis(); ax.set_xticks([0, 50, 100, 150])
ax.tick_params(axis="y", labelsize=12, colors=INK, length=0)
clean(ax)
fig.suptitle("Correct first-pass suggestions, same 170 issues", fontsize=14, color=INK, x=0.02, ha="left")
fig.tight_layout(); fig.savefig(OUT / "baseline_vs_model.png"); plt.close(fig)

# 3. Midterm vs final test mix
old = pd.read_csv(ROOT / "data" / "scikit_learn_issues_bug_enhancement_sample.csv", parse_dates=["created_at"]).sort_values(["created_at", "issue_number"])
old_test = old.iloc[int(len(old) * 0.8):].issue_type.value_counts()
fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
rows = [("Midterm sample\n(label-capped, 182 test)", old_test.get("Bug", 0), old_test.get("Enhancement", 0)),
        ("Final cohort\n(all issues by month, 170 test)", m["test_labels"]["Bug"], m["test_labels"]["Feature Request"])]
for k, (name, bug, fr) in enumerate(rows):
    ax.barh(k, bug, color=BLUE, height=0.55)
    ax.barh(k, fr, left=bug + 1.5, color=ORANGE, height=0.55)
    ax.text(bug / 2, k, f"{bug} Bug", ha="center", va="center", color="white", fontsize=12, fontweight="bold")
    ax.text(bug + fr + 4, k, f"{fr} {'Enhancement' if k == 0 else 'Feature Request'}", va="center", fontsize=11.5, color=INK)
ax.set_yticks([0, 1], [r[0] for r in rows]); ax.invert_yaxis()
ax.set_xlim(0, 300); ax.set_xticks([])
ax.tick_params(axis="y", length=0, labelsize=11.5, colors=INK)
for s in ("top", "right", "bottom"):
    ax.spines[s].set_visible(False)
fig.suptitle("Newest 20% held out for testing", fontsize=13.5, color=INK, x=0.02, ha="left")
fig.tight_layout(); fig.savefig(OUT / "midterm_vs_final_test.png"); plt.close(fig)

# 4. Coverage of the 1,757 collected issues
import json
audit = json.loads((ROOT / "data" / "collection_audit.json").read_text())
items = [("Bug", audit["class_counts"]["Bug"], BLUE), ("Feature Request", audit["class_counts"]["Feature Request"], ORANGE),
         ("Neither label (docs, CI, triage, RFC...)", audit["excluded"]["neither_target"], GRAY),
         ("Both labels", audit["excluded"]["ambiguous"], "#7a7f86")]
fig, ax = plt.subplots(figsize=(6.6, 3.0), dpi=200)
for k, (name, v, c) in enumerate(items):
    ax.barh(k, v, color=c, height=0.6)
    ax.text(v + 12, k, f"{v:,}", va="center", fontsize=12.5, color=INK)
ax.set_yticks(range(4), [i[0] for i in items]); ax.invert_yaxis()
ax.set_xlim(0, 1100); ax.set_xticks([])
ax.tick_params(axis="y", length=0, labelsize=11.5, colors=INK)
for s in ("top", "right", "bottom"):
    ax.spines[s].set_visible(False)
fig.suptitle("1,757 issues created Jan 2024 to Oct 2026", fontsize=13.5, color=INK, x=0.02, ha="left")
fig.tight_layout(); fig.savefig(OUT / "coverage.png"); plt.close(fig)
print("figures written to", OUT)

# 5. Strongest coefficients
lr = result.model.named_steps["logistic_regression"]
terms = np.array(result.model.named_steps["tfidf"].get_feature_names_out())
coef = lr.coef_[0]
order = np.argsort(coef)
top = list(order[:8]) + list(order[-8:])
fig, ax = plt.subplots(figsize=(6.2, 5.0), dpi=200)
ax.barh(range(len(top)), coef[top], color=[BLUE if c < 0 else ORANGE for c in coef[top]], height=0.7)
ax.set_yticks(range(len(top)), terms[top])
ax.axvline(0, color=MUTED, linewidth=0.8)
ax.tick_params(axis="y", length=0, labelsize=12, colors=INK)
ax.set_xlabel("Coefficient", fontsize=11, color=MUTED)
ax.text(-1.45, 8.6, "pushes toward Bug", color=BLUE, fontsize=11, ha="left", va="center")
ax.text(2.05, len(top) - 0.3, "pushes toward\nFeature Request", color=ORANGE, fontsize=11, ha="right", va="bottom")
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
fig.suptitle("What the model reads in an issue", fontsize=13.5, color=INK, x=0.02, ha="left")
fig.tight_layout(); fig.savefig(OUT / "coefficients.png"); plt.close(fig)
print("coefficient figure written")
