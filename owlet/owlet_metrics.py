"""Count OWLET session metrics and build the one-page evaluation PDF.

Usage:
    python owlet/owlet_metrics.py --exports ~/Downloads

The raw OWLET exports are private and are not in this repository. This script reads
the files named in owlet/manifest.json, merges repeated captures of the same session,
joins them with the hand coding in owlet/turn_coding.csv, and writes only aggregate
results: owlet_metrics.json, owlet_chart.png, and OWLET_evaluation_lr103.pdf.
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
        f"<b>What was counted.</b> {t['sessions']} sessions (Weeks 1, 2, 3, 5, 8, 9, 11, 13). The export files held "
        f"{t['captured_records']} records; after merging repeated captures there are {t['unique_messages']} unique messages "
        f"({t['duplicate_captures_removed']} duplicates removed). Of {t['student_turns']} student messages, "
        f"{t['substantive_student_turns']} were substantive (greetings, ID lines and bookmarklet help excluded). "
        f"<b>{t['corrections']} of those {t['substantive_student_turns']} ({pct}%) corrected an OWLET error.</b> "
        f"Of {t['owlet_replies']} OWLET replies, {t['owlet_low_effort_marker_replies']} contained a placeholder such as "
        f"\"skipping the rest of these steps\" or \"hardcoded for now\", {t['owlet_execution_claims']} opened with "
        f"\"I have executed\" even when it had only written text, and {t['owlet_repeated_replies']} repeated the previous reply."
    )
    story = [
        Paragraph("OWLET evaluation: Lohith Regalla (lr103), RCEL 506", title),
        Paragraph("GitHub Issue Triage Assistant. Counts come from owlet/owlet_metrics.py; raw conversations are kept private.", small),
        Spacer(1, 3),
    ]
    top = Table([[Paragraph(summary, base), Image(str(chart_path), width=3.25 * inch, height=2.04 * inch)]],
                colWidths=[4.05 * inch, 3.35 * inch])
    top.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                             ("RIGHTPADDING", (0, 0), (0, 0), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    story.append(top)

    sections = [
        ("1. Overall assessment",
         f"OWLET drafted quickly and checked poorly. It turned my decisions into specifications, checklists and code "
         f"outlines in minutes, but half of my substantive turns went to fixing its output. I treated nothing it called "
         f"\"verified\" as checked until I ran it myself in Colab. Week 8 is typical: {pw['8']['corrections']} of "
         f"{pw['8']['substantive_student_turns']} substantive turns were corrections, mostly about overstated conclusions."),
        ("2. Strongest contribution and biggest limitation",
         "<b>Strongest:</b> structuring a decision once I had made it. The Week 2 specification (chronological split, "
         "macro F1 against a majority baseline, human approval of every label) and the Week 11 eligibility rule and "
         "exclusions ledger carried into the final project. <b>Biggest:</b> it reported work it had not done and repeated "
         f"mistakes it had just acknowledged. In Week 3 it said \"I have executed\" in {pw['3']['owlet_execution_claims']} "
         "replies while the date range and record counts stayed wrong until I made it use the raw API records. In Week 5 "
         "it apologized for hard-coding and put \"hardcoded for now\" back into the next answer."),
        ("3. Strategic redirection (Week 9)",
         "At student turn 11 I pointed out that OWLET had hard-coded Bug as the majority class. The training block of the "
         "old capped sample had 414 Enhancement and 312 Bug, so Bug could only have come from the full sample or the test "
         "set. OWLET's revision hard-coded 'Enhancement' instead and quoted results it had not run. At turn 14 I asked for "
         "<font face='Courier'>y_train.value_counts().idxmax()</font> or <font face='Courier'>DummyClassifier</font>, asked "
         "it to say plainly that it had not run the notebook, and reported my Colab result: accuracy 0.0275 and macro F1 "
         f"0.0267 on the 177 Bug / 5 Enhancement test (recomputed here: {metrics['week9_recomputed']['accuracy']} and "
         f"{metrics['week9_recomputed']['macro_f1']}). OWLET then gave the data-driven version and a correct account of "
         "what the number does and does not prove. <b>Why it matters:</b> a typed-in label is only right for the data it was "
         "typed for. The capped sample's training majority was Enhancement; the final date-based cohort's is Bug (449 vs "
         "228). A hard-coded baseline silently becomes a different benchmark when the data changes, and picking it by "
         "looking at test data leaks the answer. The final project fits <font face='Courier'>DummyClassifier"
         "(strategy=\"most_frequent\")</font> on training labels only. The Week 9 numbers belong to the retired capped "
         "sample and are not part of the final results."),
        ("4. What I would tell its supervisor",
         f"(a) Make it say which parts it ran and which it only drafted; it opened {t['owlet_execution_claims']} replies "
         f"with \"I have executed\", including Week 3 checks that never ran. (b) Require values to be derived from the data it is given, never typed in. (c) Remove the placeholder "
         f"behaviors (\"skipping the rest\", \"minimum required\"): they appeared in {t['owlet_low_effort_marker_replies']} "
         "replies and each one cost me a review turn. (d) Keep it, because once a decision was precise it wrote it up "
         "clearly and kept to the stated scope."),
        ("5. Hire, retrain, or let go",
         "<b>Recommendation: retrain.</b> (This verdict is inferred from the record; I did not state one in the sessions.) "
         "Keep OWLET for drafting plans, checklists and code outlines, with a rule that a person runs every number before "
         "it is reported. Do not use it as a verifier. Weeks 2 and 11 show drafts worth keeping; Weeks 3, 5 and 9 show "
         "errors that would have reached the notebook without review."),
        ("Where AI assisted",
         "OWLET took part in all eight sessions. In Week 11 I used ChatGPT to help write my turns, and in Week 13 Claude "
         "relayed my direction; both are stated in those sessions, and in Week 13 I approved one choice that I had delegated "
         "to Claude's recommendation. Week 9 turn 7 also says another assistant was working with me. For this report, Claude "
         "(Anthropic) wrote the parsing script, drafted the turn coding and the text, and checked the counts against the "
         "exports. The coding of each turn is a judgment call and is listed turn by turn in owlet/turn_coding.csv for review."),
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
    build_pdf(metrics, HERE / "owlet_chart.png", HERE / "OWLET_evaluation_lr103.pdf")
    print(json.dumps(metrics["total"], indent=2))
