"""Build the eight-minute final presentation (PowerPoint) and its speaker-notes file."""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).parent
FIG = HERE / "figures"
INK, MUTED, BLUE, ORANGE, PANEL = (RGBColor(0x19, 0x19, 0x19), RGBColor(0x5f, 0x63, 0x68),
                                   RGBColor(0x25, 0x7d, 0xe0), RGBColor(0xc8, 0x4f, 0x12), RGBColor(0xf3, 0xf5, 0xf8))
APP = "https://scikit-learn-issue-triage-lr103.streamlit.app/"
REPO = "https://github.com/LOHITHR29/rcel506-final-project"
FONT = "Arial"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
OPS = {}  # slide id -> drawing operations, replayed by render_pdf() so the PDF matches the PowerPoint layout


def record(slide, *op):
    OPS.setdefault(slide.slide_id, []).append(op)


def text(slide, x, y, w, h, lines, size=20, color=INK, bold=False, align=PP_ALIGN.LEFT, gap=6):
    record(slide, "text", x, y, w, h, lines, size, color, bold, align, gap)
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines if isinstance(lines, list) else [lines]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        runs = line if isinstance(line, list) else [(line, {})]
        for part, style in runs:
            r = p.add_run()
            r.text = part
            r.font.name = FONT
            r.font.size = Pt(style.get("size", size))
            r.font.bold = style.get("bold", bold)
            r.font.color.rgb = style.get("color", color)
        p.alignment = align
        p.space_after = Pt(gap)
    return box


def panel(slide, x, y, w, h, fill=PANEL):
    record(slide, "panel", x, y, w, h, fill)
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def pic(slide, name, x, y, w=None, h=None):
    from PIL import Image
    iw, ih = Image.open(FIG / name).size
    w = w if w is not None else h * iw / ih
    h = h if h is not None else w * ih / iw
    record(slide, "image", x, y, w, h, FIG / name)
    slide.shapes.add_picture(str(FIG / name), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def slide(title, timing, notes, kicker=None):
    s = prs.slides.add_slide(BLANK)
    if kicker:
        text(s, 0.6, 0.35, 12, 0.4, kicker, size=14, color=BLUE, bold=True)
    text(s, 0.6, 0.65, 12.1, 1.0, title, size=32, bold=True)
    text(s, 11.2, 7.0, 1.9, 0.35, timing, size=11, color=MUTED, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = f"[{timing}]\n{notes}"
    return s


def bullets(s, x, y, w, items, size=19, h=4.8):
    return text(s, x, y, w, h, [[("•  ", {"color": BLUE, "bold": True, "size": size}), (i, {"size": size})] if isinstance(i, str)
                                 else [("•  ", {"color": BLUE, "bold": True, "size": size})] + i for i in items], gap=10)


SLIDES = []

# 1. The issue a maintainer has to route
n1 = ("Here is a real issue from scikit-learn's tracker this year. The title says StandardScaler partial_fit replaces an "
      "existing variance with NaN when a new batch has an all-NaN feature. Someone on the maintainer team has to read "
      "that and decide: is something broken, or is someone asking for new behavior? It's broken. It's a bug, and it "
      "belongs with the people who fix bugs. My project suggests that first label so the maintainer starts from a guess "
      "instead of a blank. Keep this issue in mind, because my model got it wrong, and I'll come back to it.")
s = slide("Bug or feature request?", "0:00 to 0:40", n1, kicker="GitHub Issue Triage Assistant  |  Lohith Regalla (lr103)  |  RCEL 506")
panel(s, 0.6, 1.9, 12.1, 2.9)
text(s, 0.9, 2.1, 11.6, 0.5, "scikit-learn issue #35070, opened 2026", size=14, color=MUTED)
text(s, 0.9, 2.55, 11.6, 1.0, "StandardScaler.partial_fit replaces an existing variance with NaN when a new dense batch has an all-NaN feature",
     size=24, bold=True)
text(s, 0.9, 3.75, 11.6, 0.9, "A maintainer has to pick a queue: Bug (something is broken) or Feature Request (new behavior). "
     "The app suggests one. The maintainer decides.", size=18, color=MUTED)
text(s, 0.6, 5.3, 12, 1.2, [[("Intended user: ", {"bold": True}), ("the scikit-learn maintainers who do first-pass triage on new issues.", {})]], size=20)
SLIDES.append(("Bug or feature request?", "0:00 to 0:40", n1))

# 2. The decision the app supports
n2 = ("So the decision is narrow. The app reads only the title and description, the same text a maintainer sees when the "
      "issue opens. It suggests Bug or Feature Request, and a person accepts or changes it. It never writes a label to "
      "GitHub. And it only covers those two types. About half of all scikit-learn issues are something else, like "
      "documentation, CI, or questions, and those still need a manual route.")
s = slide("What the app decides, and what it doesn't", "0:40 to 1:10", n2)
bullets(s, 0.6, 1.8, 12, [
    "Input: the title and description of a new issue, nothing else",
    "Output: Bug or Feature Request, shown to a maintainer for review",
    "The maintainer accepts or changes it. Nothing is written back to GitHub",
    "Out of scope: documentation, CI, questions and other types, about half of all issues. They still go to a person",
], size=23)
SLIDES.append(("What the app decides, and what it doesn't", "0:40 to 1:10", n2))

# 3. Midterm problem
n3 = ("At the midterm I had a problem I hadn't solved. My data was 1,000 closed issues, 500 requested per label. Because "
      "each label had its own cap, the Bug pages only reached back to late 2023, while Enhancement went back to 2013. "
      "When I split by time, the newest 20 percent had 177 bugs and 5 enhancements. You can't test a two-class model on "
      "five examples of one class, so I didn't train one. I found this myself, in my Week 7 provenance note and my Week 8 "
      "log. On feedback: Professor Edgar's early feedback was that my first project idea didn't have a clear practical "
      "problem, which is why I switched to issue triage. For the midterm itself, Canvas had no written comments when I "
      "checked on October 16, so I'm not presenting any of these fixes as a response to midterm feedback.")
s = slide("At the midterm, the test set was broken", "1:10 to 2:10", n3, kicker="What changed since Week 7")
bullets(s, 0.6, 1.75, 6.6, [
    "908 closed issues, fetched as 500 per label",
    "Bug pages reached back to Oct 2023; Enhancement pages to 2013",
    "Newest 20%: 177 Bug, 5 Enhancement. No fair test, so no model was trained",
], size=18)
panel(s, 7.5, 1.8, 5.2, 3.9)
text(s, 7.75, 1.95, 4.8, 3.7, [
    [("Who raised what", {"bold": True, "size": 17})],
    [("Found by me: ", {"bold": True, "size": 15}), ("the capped sample and the 177-to-5 split (Week 7 provenance note, Week 8 log)", {"size": 15})],
    [("Edgar, Week 2: ", {"bold": True, "size": 15}), ("my first idea lacked a clear practical problem, so I switched to issue triage (my Week 2 log)", {"size": 15})],
    [("Edgar, midterm: ", {"bold": True, "size": 15}), ("no written comments in Canvas when checked on 16 Oct. No class-wide comments found", {"size": 15})],
], gap=9)
SLIDES.append(("At the midterm, the test set was broken", "1:10 to 2:10", n3))

# 4. The dataset correction
n4 = ("Here's the fix. Instead of asking for a fixed number per label, I collected every issue created in each month "
      "from January 2024 to October 2026, and checked that the number fetched matched GitHub's count for every month. "
      "That's 1,757 issues. I followed the repository's own label guide: Bug maps to Bug, and Enhancement or New Feature "
      "map to Feature Request. 907 issues had neither label and 3 had both, so they're excluded. That leaves 847. Now the "
      "newest 20 percent has 119 bugs and 51 feature requests, which is the repository's real mix. You can check every "
      "count in the collection audit file and in the notebook section called What changed after the midterm.")
s = slide("The fix: every issue, month by month", "2:10 to 3:20", n4)
pic(s, "coverage.png", 0.5, 1.65, w=6.3)
pic(s, "midterm_vs_final_test.png", 6.9, 1.65, w=6.0)
text(s, 0.6, 4.75, 6.2, 2.2, [
    "Every issue created Jan 2024 to Oct 2026; fetched count checked against GitHub's count for each month",
    "Bug = Bug. Enhancement or New Feature = Feature Request (repository label guide)",
    "847 eligible: 568 Bug, 279 Feature Request",
], size=15, gap=6)
text(s, 6.9, 5.0, 6.0, 1.5, [[("Verify: ", {"bold": True}), ("data/collection_audit.json and the notebook section \"What changed after the midterm\"", {})]], size=15)
SLIDES.append(("The fix: every issue, month by month", "2:10 to 3:20", n4))

# 5. Test design
n5 = ("The test is in time order. The model trains on the oldest 677 issues, up to February 17th, and is tested on the "
      "newest 170. The vocabulary is learned from training text only. Before training I strip words like bug and "
      "feature, the issue-template headings, and the version dumps, so the model has to use what the person actually "
      "wrote. I checked: no label words are left, and there are no copies or near-copies across the split. The settings "
      "were fixed before I looked at the test set.")
s = slide("A fair test: oldest 677 train, newest 170 test", "3:20 to 3:55", n5)
bullets(s, 0.6, 1.8, 12, [
    "Train: oldest 677 issues (to 17 Feb 2026). Test: newest 170 (from 18 Feb 2026)",
    "Text cleaned first: label words, template headings and version blocks removed. Only title and body used",
    "TF-IDF vocabulary fit on training text only",
    "Checks: 0 label words left; 0 exact or near-duplicate issues across the split (highest similarity 0.69)",
    "Settings declared before the test. A training-only check was run; the test set was not used for tuning",
], size=21)
SLIDES.append(("A fair test: oldest 677 train, newest 170 test", "3:20 to 3:55", n5))

# 6. Baseline vs model
n6 = ("The comparison is against the simplest rule there is: always say Bug, because Bug is the majority in the "
      "training data. That rule gets 119 of the 170 right. The model gets 150. It finds 49 feature requests the rule "
      "misses, and it sends 18 real bugs to the feature-request queue, so the net gain is 31. Accuracy goes from 70 to "
      "88 percent. Macro F1, which weights both classes equally, goes from 0.41 to 0.87. The rule scores 0.41 because it "
      "never finds a single feature request. Both are judged on the same issues, so I used a paired test. It says a gain "
      "this size is very unlikely to be luck in this test period. It doesn't promise the same gain next year.")
s = slide("Against the simplest rule: 150 right vs 119", "3:55 to 5:05", n6)
pic(s, "baseline_vs_model.png", 0.5, 1.65, w=7.0)
rows = [("", "Always Bug", "Model"), ("Accuracy", "0.700", "0.882"), ("Macro F1", "0.412", "0.870"),
        ("Feature requests found", "0 of 51", "49 of 51"), ("Bugs kept as Bug", "119 of 119", "101 of 119")]
record(s, "table", 7.8, 1.8, 5.0, 2.4, rows)
tbl = s.shapes.add_table(len(rows), 3, Inches(7.8), Inches(1.8), Inches(5.0), Inches(2.4)).table
tbl.columns[0].width, tbl.columns[1].width, tbl.columns[2].width = Inches(2.5), Inches(1.25), Inches(1.25)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        para = cell.text_frame.paragraphs[0]
        cell.fill.solid()
        cell.fill.fore_color.rgb = PANEL if r % 2 == 0 else RGBColor(0xff, 0xff, 0xff)
        if not val:
            continue
        para.runs[0].font.size = Pt(15)
        para.runs[0].font.name = FONT
        para.runs[0].font.bold = r == 0 or c == 0
        para.runs[0].font.color.rgb = INK
        cell.fill.solid()
        cell.fill.fore_color.rgb = PANEL if r % 2 == 0 else RGBColor(0xff, 0xff, 0xff)
text(s, 0.6, 4.75, 12.2, 2.2, [
    [("Net gain: ", {"bold": True}), ("+49 feature requests found, -18 bugs sent to the wrong queue = 31 more correct first suggestions", {})],
    [("Paired test on the same 170 issues: ", {"bold": True}), ("exact McNemar p = 0.0002; 95% bootstrap range for the accuracy gain: 9 to 28 points", {})],
    [("Fair baseline: ", {"bold": True}), ("majority label learned from training labels (DummyClassifier), not typed in", {})],
], size=16, gap=8)
SLIDES.append(("Against the simplest rule: 150 right vs 119", "3:55 to 5:05", n6))

# 7. The cost of a misrouted bug
n7 = ("Now the cost. The model sent 18 bugs to the feature-request queue, and the StandardScaler issue from my first "
      "slide is one of them. These aren't cosmetic. They include scalers producing NaN statistics, a wrong best score in "
      "RidgeClassifierCV, and thread-based Parallel corrupting warning filters. A bug sitting in the feature queue "
      "waits on a slower, discussion-based process, so the user who reported a wrong number waits longer. I didn't "
      "measure that delay. Here's the practical rule: when the model says Bug, it was right 101 of 103 times. When it "
      "says Feature Request, it was right 49 of 67 times. So a maintainer should double-check every Feature Request "
      "suggestion. Sixteen of the 18 mistakes had scores between 0.51 and 0.58, barely past a coin flip. A review band "
      "could catch most of them, but that cutoff has to be set on training data first. I won't pick it from the test set.")
s = slide("The cost: 18 real bugs sent to the feature queue", "5:05 to 6:15", n7)
pic(s, "confusion_matrix.png", 0.5, 1.55, h=5.0)
bullets(s, 6.9, 1.7, 6.0, [
    "Includes #35070 from slide 1, NaN statistics in scalers, wrong best_score_ in RidgeClassifierCV, corrupted warning filters",
    "A misrouted bug waits on the feature process. Delay was not measured",
    [("When it says Bug: ", {"bold": True, "size": 17}), ("right 101 of 103", {"size": 17})],
    [("When it says Feature Request: ", {"bold": True, "size": 17}), ("right 49 of 67, so a person checks every one", {"size": 17})],
    "16 of the 18 scored 0.51 to 0.58. A review band could catch them; its cutoff must come from training data",
], size=17, h=5.2)
SLIDES.append(("The cost: 18 real bugs sent to the feature queue", "5:05 to 6:15", n7))

# 8. Working app
n8 = ("The app is live. It has three tabs: try an issue, the evaluation, and the data. This morning I typed in a sparse "
      "matrix bug report and got Bug, at 61 percent. A request to add sample weights to early stopping got Feature "
      "Request, at 76 percent. Those scores are model outputs, not calibrated confidence. The same inputs give the same "
      "numbers in the notebook.")
s = slide("Try it", "6:15 to 6:50", n8)
panel(s, 0.6, 1.8, 12.1, 1.2)
text(s, 0.9, 2.05, 11.6, 0.8, APP, size=26, bold=True, color=BLUE)
bullets(s, 0.6, 3.3, 12, [
    "Sparse-matrix StandardScaler crash report → Bug (Bug 60.9%, Feature Request 39.1%)",
    "Request for sample_weight in early-stopping scores → Feature Request (76.0%)",
    "Tested on the public URL on 3 Dec 2026; the notebook gives the same scores for the same text",
    "Scores are model outputs, not calibrated confidence",
], size=21)
SLIDES.append(("Try it", "6:15 to 6:50", n8))

# 9. Recommendation
n9 = ("My recommendation: don't turn on automatic labels. Run a four-week pilot where maintainers see the suggestion "
      "and still decide. Alternate new issues between with-suggestion and without, and measure three things: seconds "
      "from opening an issue to the first label, how often the maintainer changes the suggestion, and how long bugs "
      "the model called Feature Request wait for a first response. Keep the manual route for everything outside the "
      "two classes. If the suggestion doesn't save reviewer time, or misrouted bugs wait longer, stop. I haven't measured "
      "any time saved yet, so I'm not claiming any.")
s = slide("Recommendation: a reviewed pilot, not auto-labeling", "6:50 to 7:35", n9)
bullets(s, 0.6, 1.8, 12, [
    "4-week pilot. Maintainers see the suggestion and still decide",
    "Alternate new issues: with suggestion / without suggestion",
    "Measure: seconds to first label; how often the suggestion is changed; wait time for bugs suggested as Feature Request",
    "Keep the manual route for documentation, CI and other types",
    "Stop if reviewer time doesn't fall or misrouted bugs wait longer. No time savings are claimed today",
], size=21)
SLIDES.append(("Recommendation: a reviewed pilot, not auto-labeling", "6:50 to 7:35", n9))

# 10. Verify
n10 = ("Everything I've shown is in one repository: the notebook, the data, the app code, and the reproduction "
       "commands. Thank you. I'm happy to take questions.")
s = slide("Check it yourself", "7:35 to 7:50", n10)
text(s, 0.6, 1.9, 12, 3.8, [
    [("Repository: ", {"bold": True}), (REPO, {"color": BLUE})],
    [("Notebook: ", {"bold": True}), ("issue_triage_full_pipeline_lr103.ipynb (runs in Colab)", {})],
    [("Data and audit: ", {"bold": True}), ("data/collection_audit.json", {})],
    [("App: ", {"bold": True}), (APP, {"color": BLUE})],
], size=20, gap=14)
SLIDES.append(("Check it yourself", "7:35 to 7:50", n10))

prs.save(HERE / "final_presentation_lr103.pptx")


def render_pdf(path):
    """Replay the recorded layout with reportlab (same coordinates, Helvetica in place of Arial)."""
    from xml.sax.saxutils import escape

    from reportlab.lib.colors import HexColor
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfgen import canvas
    from reportlab.platypus import Frame, Paragraph

    W, H = 13.333 * 72, 7.5 * 72
    c = canvas.Canvas(str(path), pagesize=(W, H))
    c.setTitle("Final presentation - Lohith Regalla (lr103)")
    c.setAuthor("Lohith Regalla")
    overflow = []
    hexof = lambda rgb: "#" + str(rgb)  # noqa: E731
    for n, sl in enumerate(prs.slides, 1):
        for op in OPS[sl.slide_id]:
            kind, x, y, w, h = op[:5]
            X, Y, Wd, Ht = x * 72, H - (y + h) * 72, w * 72, h * 72
            if kind == "panel":
                c.setFillColor(HexColor(hexof(op[5])))
                c.rect(X, Y, Wd, Ht, stroke=0, fill=1)
            elif kind == "image":
                c.drawImage(str(op[5]), X, Y, Wd, Ht)
            elif kind == "table":
                rows = op[5]
                rh = Ht / len(rows)
                cw = [Wd * 0.5, Wd * 0.25, Wd * 0.25]
                for r, row in enumerate(rows):
                    c.setFillColor(HexColor("#f3f5f8" if r % 2 == 0 else "#ffffff"))
                    c.rect(X, Y + Ht - (r + 1) * rh, Wd, rh, stroke=0, fill=1)
                    cx = X
                    for k, val in enumerate(row):
                        c.setFillColor(HexColor("#191919"))
                        c.setFont("Helvetica-Bold" if r == 0 or k == 0 else "Helvetica", 15)
                        c.drawString(cx + 7, Y + Ht - (r + 1) * rh + rh / 2 - 5, val)
                        cx += cw[k]
            elif kind == "text":
                lines, size, color, bold, align, gap = op[5:]
                paras = []
                for line in (lines if isinstance(lines, list) else [lines]):
                    runs = line if isinstance(line, list) else [(line, {})]
                    first = max(st.get("size", size) for _, st in runs)
                    html = "".join(
                        f'<font name="{"Helvetica-Bold" if st.get("bold", bold) else "Helvetica"}" '
                        f'size="{st.get("size", size)}" color="{hexof(st.get("color", color))}">{escape(part)}</font>'
                        for part, st in runs)
                    style = ParagraphStyle("p", fontName="Helvetica", fontSize=first, leading=first * 1.2, spaceAfter=gap,
                                           alignment={PP_ALIGN.RIGHT: 2, PP_ALIGN.CENTER: 1}.get(align, 0))
                    paras.append(Paragraph(html, style))
                frame = Frame(X, Y, Wd, Ht, leftPadding=7.2, rightPadding=7.2, topPadding=3.6, bottomPadding=0)
                frame.addFromList(paras, c)
                if paras:
                    overflow.append((n, str(lines)[:70]))
        c.showPage()
    c.save()
    return overflow


problems = render_pdf(HERE / "final_presentation_lr103.pdf")
print("text boxes that overflow their area:", problems or "none")


# Speaker notes file with a word-count timing check at a conversational 140 words per minute.
lines = ["# Final presentation: timed speaker notes", "",
         "Lohith Regalla (lr103), RCEL 506. Slot: 8 minutes. Timing check: words / 140 words per minute.", ""]
total = 0
for title, timing, note in SLIDES:
    words = len(note.split())
    total += words
    lines += [f"## {title}  ({timing})", "", note, "", f"*{words} words, about {words / 140 * 60:.0f} seconds*", ""]
lines += [f"**Total: {total} words, about {total / 140:.1f} minutes at 140 words per minute.**", ""]
(HERE / "speaker_notes.md").write_text("\n".join(lines))
print("words", total, "minutes", round(total / 140, 2))
for title, timing, note in SLIDES:
    print(f"{timing:14s} {len(note.split()):4d} words  {title}")
