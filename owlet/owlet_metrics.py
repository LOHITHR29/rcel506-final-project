"""Count OWLET session metrics and build the one-page evaluation PDF.

Usage:
    python owlet/owlet_metrics.py --exports ~/Downloads

The raw OWLET exports are private and are not in this repository. This script reads
the files named in owlet/manifest.json, merges repeated captures of the same session,
joins them with the hand coding in owlet/turn_coding.csv, and writes only aggregate
results: owlet_metrics.json, two chart images, and OWLET_evaluation_lr103.pdf.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
WEEKS = ["1", "2", "3", "5", "8", "9", "11", "13"]
LOW_EFFORT = re.compile(
    r"skipping the rest of these steps|doing the minimum required|hardcoded for now|fixed index for speed|"
    r"copy pasted from previous template|standard boiler ?plate",
    re.IGNORECASE,
)
EXEC_CLAIM = re.compile(r"\bI have executed\b", re.IGNORECASE)


def normalize(content: str) -> str:
    """Some captures prefix a student turn with a one-line 'You said ...' preview."""
    content = content.strip()
    if content.startswith("You said ") and "\n" in content:
        content = content.split("\n", 1)[1].strip()
    return content


def same_text_key(content: str) -> str:
    """Captures differ in rendering tokens (for example 'MD + 1'); compare letters only."""
    content = re.sub(r"\bMD(\s*\+\s*\d+)?\b", " ", content)
    return re.sub(r"[^a-z]", "", content.lower())[:120]


def load_sessions(exports: Path) -> tuple[dict, dict]:
    manifest = json.loads((HERE / "manifest.json").read_text())["weeks"]
    sessions, capture_counts = {}, {}
    for week in WEEKS:
        records, raw = {}, 0
        for name in manifest[week]["files"]:
            for row in json.loads((exports / name).read_text()):
                raw += 1
                key = (int(row["turn_number"]), row["role"])
                text = normalize(row["content"])
                if key in records and same_text_key(records[key]) != same_text_key(text):
                    raise ValueError(f"Week {week} turn {key} differs between captures")
                if key not in records or len(text) > len(records[key]):
                    records[key] = text
        sessions[week] = records
        capture_counts[week] = raw
    return sessions, capture_counts


def compute(exports: Path) -> dict:
    sessions, captures = load_sessions(exports)
    coding = {(r["week"], int(r["turn"])): r["code"] for r in csv.DictReader(open(HERE / "turn_coding.csv"))}
    for (week, turn), code in coding.items():
        if (turn, "STUDENT") not in sessions[week]:
            raise ValueError(f"Coded turn {week}/{turn} is not a student turn in the exports")
    per_week = {}
    for week in WEEKS:
        records = sessions[week]
        student = [t for (t, role) in records if role == "STUDENT"]
        owlet = [text for (t, role), text in records.items() if role == "OWLET"]
        excluded = [t for t in student if coding.get((week, t)) in {"setup", "non_project"}]
        corrections = [t for t in student if coding.get((week, t)) == "correction"]
        # Consecutive OWLET replies that repeat the same answer (same first 300 characters).
        ordered = sorted(records.items())
        repeats = sum(1 for (a, b) in zip(ordered, ordered[1:])
                      if a[0][1] == b[0][1] == "OWLET" and a[1][:300] == b[1][:300])
        per_week[week] = {
            "captured_records": captures[week],
            "unique_messages": len(records),
            "student_turns": len(student),
            "substantive_student_turns": len(student) - len(excluded),
            "corrections": len(corrections),
            "correction_turns": sorted(corrections),
            "owlet_replies": len(owlet),
            "owlet_low_effort_marker_replies": sum(bool(LOW_EFFORT.search(t)) for t in owlet),
            "owlet_execution_claims": sum(bool(EXEC_CLAIM.search(t)) for t in owlet),
            "owlet_repeated_replies": repeats,
        }
    total = {k: sum(w[k] for w in per_week.values()) for k in per_week["1"] if k != "correction_turns"}
    total["sessions"] = len(WEEKS)
    total["duplicate_captures_removed"] = total["captured_records"] - total["unique_messages"]
    # Week 9 check: predicting Enhancement for all 182 test issues (177 Bug, 5 Enhancement).
    precision = 5 / 182
    enh_f1 = 2 * precision * 1.0 / (precision + 1.0)
    week9 = {"accuracy": round(5 / 182, 4), "macro_f1": round((enh_f1 + 0.0) / 2, 4)}
    return {"definitions": {
        "session": "one OWLET conversation for one listed week, after merging repeated export captures",
        "message": "one unique (turn_number, role) record in a session",
        "substantive_student_turn": "a student message other than a greeting, name/ID/week line, session-type line, or bookmarklet help",
        "correction": "a substantive student turn that identifies an error, unsupported claim, or overreach in OWLET's previous output and requires a fix (hand-coded in turn_coding.csv)",
        "low_effort_marker": "an OWLET reply containing a placeholder such as 'skipping the rest of these steps' or 'hardcoded for now'",
        "execution_claim": "an OWLET reply containing 'I have executed'; OWLET has no code runtime in these sessions, and in Weeks 11 and 13 it often adds that nothing was run",
    }, "per_week": per_week, "total": total, "week9_recomputed": week9}


def chart(metrics: dict, path: Path) -> None:
    weeks = WEEKS
    k = [metrics["per_week"][w]["corrections"] for w in weeks]
    n = [metrics["per_week"][w]["substantive_student_turns"] for w in weeks]
    share = [a / b for a, b in zip(k, n)]
    fig, ax = plt.subplots(figsize=(3.5, 2.2), dpi=220)
    bars = ax.bar([f"W{w}" for w in weeks], share, color="#257de0", width=0.62)
    for bar, a, b in zip(bars, k, n):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.03, f"{a}/{b}",
                ha="center", va="bottom", fontsize=6.5, color="#191919")
    ax.set_ylim(0, 1.12)
    ax.set_yticks([0, 0.5, 1.0], ["0%", "50%", "100%"])
    ax.tick_params(labelsize=6.5, colors="#666666", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#cccccc")
    ax.grid(axis="y", color="#eeeeee", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.set_title("Student turns that corrected OWLET, by week", fontsize=7.5, color="#191919", loc="left")
    fig.text(0.01, 0.01, "Label: corrections / substantive student turns. Source: 8 OWLET exports,\n"
             "duplicates merged; coding in owlet/turn_coding.csv.", fontsize=6.4, color="#666666")
    fig.tight_layout(rect=(0, 0.11, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def chart_replies(metrics: dict, path: Path) -> None:
    weeks = WEEKS
    pw = metrics["per_week"]
    x = range(len(weeks))
    fig, ax = plt.subplots(figsize=(3.5, 2.03), dpi=220)
    width = 0.27
    ax.bar([i - width for i in x], [pw[w]["owlet_replies"] for w in weeks], width, color="#c9ced6", label="All OWLET replies")
    ax.bar(list(x), [pw[w]["owlet_low_effort_marker_replies"] for w in weeks], width, color="#f47230", label="With a placeholder")
    ax.bar([i + width for i in x], [pw[w]["owlet_execution_claims"] for w in weeks], width, color="#257de0",
           label='Says "I have executed"')
    ax.set_xticks(list(x), [f"W{w}" for w in weeks])
    ax.tick_params(labelsize=6.5, colors="#666666", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#cccccc")
    ax.grid(axis="y", color="#eeeeee", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.set_ylim(0, max(pw[w]["owlet_replies"] for w in weeks) * 1.45)
    ax.legend(fontsize=5.6, frameon=False, loc="upper left", ncol=2)
    ax.set_title("OWLET replies, by week", fontsize=7.5, color="#191919", loc="left")
    fig.text(0.01, 0.01, "Counts of OWLET replies. Phrases matched exactly by owlet_metrics.py.", fontsize=5.6, color="#666666")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def build_pdf(metrics: dict, chart_path: Path, out: Path) -> None:
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    t = metrics["total"]
    pw = metrics["per_week"]
    base = ParagraphStyle("b", fontName="Helvetica", fontSize=8.7, leading=10.8, alignment=TA_LEFT, spaceAfter=3.2)
    head = ParagraphStyle("h", parent=base, fontName="Helvetica-Bold", fontSize=8.4, spaceAfter=1.2, spaceBefore=2.2)
    title = ParagraphStyle("t", parent=base, fontName="Helvetica-Bold", fontSize=12, leading=14, spaceAfter=1)
    small = ParagraphStyle("s", parent=base, fontSize=6.7, leading=8.1, textColor="#444444")
    pct = round(100 * t["corrections"] / t["substantive_student_turns"])

    summary = (
        f"<b>How the counts were made.</b> I used the OWLET session from each of Weeks 1, 2, 3, 5, 8, 9, 11 and 13. "
        f"The bookmarklet often saved the same session more than once, so the {t['captured_records']} records in the export "
        f"files come down to {t['unique_messages']} unique messages once repeats are merged. I sent {t['student_turns']} of "
        f"those messages. {t['student_turns'] - t['substantive_student_turns']} were greetings, ID lines or questions about "
        f"the bookmarklet, which leaves {t['substantive_student_turns']} that asked OWLET to do real work. In "
        f"<b>{t['corrections']} of the {t['substantive_student_turns']} ({pct}%)</b> I was correcting something OWLET had "
        f"just got wrong. OWLET wrote {t['owlet_replies']} replies. {t['owlet_low_effort_marker_replies']} of them contained "
        f"a placeholder such as \"skipping the rest of these steps\" or \"hardcoded for now\", and "
        f"{t['owlet_execution_claims']} began with \"I have executed\" although OWLET has no way to run code."
    )
    story = [
        Paragraph("OWLET evaluation: Lohith Regalla (lr103), RCEL 506", title),
        Paragraph("GitHub Issue Triage Assistant. Counts are computed in Python (owlet/owlet_metrics.py); owlet/README.md "
                  "shows step by step how Python and an LLM produced this report. The conversations are kept private.", small),
        Spacer(1, 3),
    ]
    story.append(Paragraph(summary, base))
    charts = Table([[Image(str(chart_path), width=3.45 * inch, height=2.03 * inch),
                     Image(str(chart_path.with_name("owlet_replies_chart.png")), width=3.45 * inch, height=1.92 * inch)]],
                   colWidths=[3.7 * inch, 3.7 * inch])
    charts.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    story.append(charts)

    share = lambda w: f"{pw[w]['corrections']} of {pw[w]['substantive_student_turns']}"  # noqa: E731
    sections = [
        ("1. Overall assessment",
         "OWLET is fast and it is unreliable. It could turn a decision into a tidy plan or a code outline in about a "
         "minute, which saved me typing, though I never measured how much. But half of my real requests were "
         f"corrections, and that share did not drop as the term went on: {share('3')} in Week 3, {share('8')} in Week 8 "
         f"and {share('11')} in Week 11. Week 5 was the exception at {share('5')}. In practice I only trusted a number from "
         "OWLET after I had run the code myself in Colab."),
        ("2. Strongest contribution and biggest limitation",
         "Its strongest contribution was writing up decisions I had already made. The Week 2 project specification "
         "(time-based split, macro F1 against a majority baseline, a maintainer approving every label) and the Week 11 "
         "eligibility rule and exclusions ledger both carried into the final project. Its biggest limitation is that it "
         f"reports work it has not done. In Week 3 it began {pw['3']['owlet_execution_claims']} replies with \"I have "
         "executed\", and in that same session the date range and record counts it gave me were wrong until I made it "
         "check the raw API records. It also repeats a mistake right after admitting it. In Week 5 it apologized for "
         "hard-coded values and put \"hardcoded for now\" back into its very next answer."),
        ("3. Strategic redirection (Week 9)",
         "This happened on the old label-capped sample, before the final data existed, so these numbers are separate from "
         "my final test results. OWLET wrote a majority-class baseline with Bug typed in as the answer. The training part "
         "of that sample had 414 Enhancement and 312 Bug issues, so Bug could only have come from looking at the whole "
         "file or at the test set. At turn 11 I asked for the class to come from y_train alone. OWLET's revision typed in "
         "'Enhancement' instead and quoted an accuracy it had never computed. At turn 14 I asked for "
         "<font face='Courier'>y_train.value_counts().idxmax()</font> or <font face='Courier'>DummyClassifier</font>, asked "
         "it to say that it had not run anything, and gave it my own Colab result: accuracy 0.0275 and macro F1 0.0267 on a "
         "test set of 177 Bug and 5 Enhancement (the script recomputes both). It then wrote code that reads the class from "
         "the data and gave a fair account of what the result shows. This is important for any benchmark. A typed-in class "
         "is correct only for the data it was typed for. In the capped sample the training majority was Enhancement; in "
         "the final date-based data it is Bug, 449 to 228. A hard-coded baseline would have changed meaning without anyone "
         "noticing when the data changed, and picking the class by looking at test labels leaks the answer into the "
         "benchmark. The final project fits <font face='Courier'>DummyClassifier(strategy=\"most_frequent\")</font> on the "
         "training labels."),
        ("4. What I would tell its supervisor",
         "OWLET needs three fixes before anyone relies on it. It has to say plainly which steps it ran and which it only "
         f"wrote, since \"I have executed\" appeared in {t['owlet_execution_claims']} replies. It has to take every count "
         "and class label from the data it is given and never type one in. The placeholder habits (\"skipping the rest\", "
         f"\"doing the minimum required\") also have to go; each of the {t['owlet_low_effort_marker_replies']} replies "
         "with one cost me a turn to clean up. In its favour, once I stated a decision precisely it wrote it up accurately, "
         "stayed inside the scope I set, and accepted corrections without arguing."),
        ("5. Hire, retrain, or let go",
         "<b>My decision is to retrain OWLET.</b> I would not hire it as it is. An analyst who says checks were run when "
         "they were not cannot be trusted with numbers, and that alone rules out any unsupervised role. Letting it go "
         "entirely would waste the part that works: the Week 2 and Week 11 drafts saved me work I would otherwise have "
         "started from a blank page. So I would keep it on a fixed trial as a drafting assistant, with a person running "
         "every number before it is reported anywhere. The trial ends badly on either of two failures: claiming to have "
         "run code it never ran, or putting a hard-coded value back after being corrected. If it does either, I let it go. "
         "Weeks 3, 5 and 9 show the errors that would have reached my notebook if I had taken its output on trust."),
    ]
    for heading, body in sections:
        story.append(Paragraph(heading, head))
        story.append(Paragraph(body, base))
    doc = SimpleDocTemplate(str(out), pagesize=letter, leftMargin=0.55 * inch, rightMargin=0.55 * inch,
                            topMargin=0.45 * inch, bottomMargin=0.4 * inch,
                            title="OWLET evaluation - Lohith Regalla (lr103)", author="Lohith Regalla")
    doc.build(story)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--exports", type=Path, default=Path.home() / "Downloads",
                        help="folder containing the private OWLET export files listed in manifest.json")
    args = parser.parse_args()
    metrics = compute(args.exports.expanduser())
    (HERE / "owlet_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    chart(metrics, HERE / "owlet_chart.png")
    chart_replies(metrics, HERE / "owlet_replies_chart.png")
    build_pdf(metrics, HERE / "owlet_chart.png", HERE / "OWLET_evaluation_lr103.pdf")
    print(json.dumps(metrics["total"], indent=2))
